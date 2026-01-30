"""
RMM/RAT Simulation Framework - Core Engine
Responsável por carregar plugins, gerenciar lifecycle e coordenar simulações
"""

import os
import sys
import importlib.util
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from core.plugin_base import PluginBase
from utils.cleanup import get_cleanup_manager


class FrameworkConfig:
    """Configuração do framework."""
    
    def __init__(self, verbose: bool = False, debug: bool = False):
        self.verbose = verbose
        self.debug = debug
        self.plugins_dir = Path(__file__).parent.parent / "plugins"


class SimulationFramework:
    """
    Engine central que carrega e gerencia plugins de RMM/RAT.
    Responsável por descobrir, carregar, inicializar e executar plugins.
    """

    def __init__(self, config: FrameworkConfig = None):
        """
        Inicializa o framework.
        
        Args:
            config: Configuração do framework (FrameworkConfig)
        """
        self.config = config or FrameworkConfig()
        self.plugins: Dict[str, PluginBase] = {}
        self.plugin_metadata: Dict[str, Dict[str, Any]] = {}
        self._setup_logging()

    def _setup_logging(self):
        """Configura o sistema de logging."""
        log_level = logging.DEBUG if self.config.debug else (
            logging.INFO if self.config.verbose else logging.WARNING
        )
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('rmm_blueteam.log'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger('SimulationFramework')
        self.logger.info(f"Framework inicializado - Nível de log: {logging.getLevelName(log_level)}")

    def discover_plugins(self) -> List[str]:
        """
        Descobre todos os plugins disponíveis no diretório de plugins.
        
        Returns:
            list: Lista com nomes dos plugins encontrados
        """
        self.logger.info(f"Descobrindo plugins em: {self.config.plugins_dir}")
        
        if not self.config.plugins_dir.exists():
            self.logger.error(f"Diretório de plugins não encontrado: {self.config.plugins_dir}")
            return []

        plugin_files = list(self.config.plugins_dir.glob("*.py"))
        plugin_names = [
            f.stem for f in plugin_files 
            if f.stem not in ["__init__", "plugin_base"]
        ]
        
        self.logger.info(f"Encontrados {len(plugin_names)} plugins: {plugin_names}")
        return plugin_names

    def load_plugin(self, plugin_name: str) -> bool:
        """
        Carrega um plugin dinamicamente usando importlib.
        
        Args:
            plugin_name: Nome do plugin (sem extensão .py)
            
        Returns:
            bool: True se carregado com sucesso, False caso contrário
        """
        try:
            plugin_path = self.config.plugins_dir / f"{plugin_name}.py"
            
            if not plugin_path.exists():
                self.logger.error(f"Arquivo do plugin não encontrado: {plugin_path}")
                return False

            spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Procura a classe do plugin (convenção: PascalCase do nome do arquivo + 'Plugin')
            # Tenta primeira a convenção padrão (ex: anydesk -> AnydeskPlugin ou AnyDeskPlugin)
            possible_class_names = [
                ''.join(word.capitalize() for word in plugin_name.split('_')) + 'Plugin',  # anydesk -> AnydeskPlugin
            ]
            
            # Para nomes com iniciais maiúsculas (ex: anydesk), tenta também a variação com iniciais preservadas
            # Palavras comuns em RMM/RAT que devem ter iniciais maiúsculas
            words = plugin_name.split('_')
            if len(words) == 1 and len(plugin_name) > 2:
                # Para nomes single-word, tenta preservar pattern camelCase comum
                # anydesk, netsupport, getscreen, etc.
                first_word = plugin_name[0].upper() + plugin_name[1:]
                possible_class_names.append(first_word + 'Plugin')
                
                # Específicos conhecidos
                specific_names = {
                    'anydesk': 'AnyDeskPlugin',
                    'teamviewer': 'TeamviewerPlugin',
                    'splashtop': 'SplashtopPlugin',
                    'netsupport': 'NetsupportPlugin',
                    'getscreen': 'GetscreenPlugin',
                    'poison_ivy': 'PoisonIvyPlugin',
                    'njrat': 'NjratPlugin',
                }
                if plugin_name in specific_names:
                    possible_class_names.insert(0, specific_names[plugin_name])
            
            plugin_class_name = None
            for class_name in possible_class_names:
                if hasattr(module, class_name):
                    plugin_class_name = class_name
                    break
            
            if plugin_class_name is None:
                available_classes = [name for name in dir(module) if not name.startswith('_')]
                self.logger.error(f"Nenhuma classe compatível encontrada em {plugin_name}. Tentadas: {possible_class_names}. Disponíveis: {available_classes}")
                return False

            plugin_class = getattr(module, plugin_class_name)
            
            # Verifica se herda de PluginBase
            if not issubclass(plugin_class, PluginBase):
                self.logger.error(f"{plugin_class_name} não herda de PluginBase")
                return False

            # Instancia o plugin
            plugin_instance = plugin_class()
            self.plugins[plugin_name] = plugin_instance
            self.plugin_metadata[plugin_name] = plugin_instance.get_metadata()

            self.logger.info(f"Plugin carregado com sucesso: {plugin_name}")
            return True

        except Exception as e:
            self.logger.error(f"Erro ao carregar plugin {plugin_name}: {str(e)}")
            return False

    def load_all_plugins(self) -> int:
        """
        Carrega todos os plugins disponíveis.
        
        Returns:
            int: Número de plugins carregados com sucesso
        """
        plugin_names = self.discover_plugins()
        loaded_count = 0

        for plugin_name in plugin_names:
            if self.load_plugin(plugin_name):
                loaded_count += 1

        self.logger.info(f"Total de plugins carregados: {loaded_count}/{len(plugin_names)}")
        return loaded_count

    def get_available_plugins(self) -> Dict[str, Dict[str, Any]]:
        """
        Retorna informações sobre todos os plugins carregados.
        
        Returns:
            dict: Dicionário com metadados de cada plugin
        """
        return self.plugin_metadata.copy()

    def execute_plugin(
        self,
        plugin_name: str,
        duration: int = 60,
        config: Dict[str, Any] = None,
        auto_cleanup: bool = False,
        **kwargs
    ) -> bool:
        """
        Executa um plugin específico.
        
        Args:
            plugin_name: Nome do plugin a executar
            duration: Duração da simulação em segundos
            config: Configuração opcional do plugin
            auto_cleanup: Se True, limpa artifacts automaticamente após execução
            **kwargs: Argumentos adicionais para o plugin
            
        Returns:
            bool: True se execução bem-sucedida, False caso contrário
        """
        if plugin_name not in self.plugins:
            self.logger.error(f"Plugin não carregado: {plugin_name}")
            return False

        plugin = self.plugins[plugin_name]
        metadata = self.plugin_metadata[plugin_name]
        cleanup_manager = get_cleanup_manager()

        try:
            self.logger.info(f"Inicializando plugin: {metadata['name']} v{metadata['version']}")
            
            if not plugin.initialize(config):
                self.logger.error(f"Falha ao inicializar plugin: {plugin_name}")
                return False

            self.logger.info(f"Executando {metadata['name']} por {duration}s...")
            plugin.start_time = datetime.now()
            plugin.is_running = True
            
            if not plugin.execute(duration=duration, **kwargs):
                self.logger.error(f"Falha na execução do plugin: {plugin_name}")
                return False

            if not plugin.cleanup():
                self.logger.warning(f"Problema ao fazer cleanup do plugin: {plugin_name}")

            plugin.is_running = False
            runtime = plugin.get_runtime()
            self.logger.info(f"Plugin {plugin_name} concluído em {runtime:.2f}s")
            
            # Auto-cleanup se solicitado
            if auto_cleanup:
                self.logger.info("Executando cleanup automático de artifacts...")
                cleanup_manager.clean_all(dry_run=False, ask_confirmation=False)
            
            return True

        except Exception as e:
            self.logger.error(f"Exceção durante execução de {plugin_name}: {str(e)}")
            return False

    def execute_plugin_sequence(
        self,
        plugin_names: List[str],
        duration: int = 60,
        parallel: bool = False
    ) -> Dict[str, bool]:
        """
        Executa uma sequência de plugins.
        
        Args:
            plugin_names: Lista de nomes de plugins a executar
            duration: Duração de cada simulação em segundos
            parallel: Se True, executa plugins em paralelo (usa threading)
            
        Returns:
            dict: Dicionário com resultado de cada execução {plugin_name: bool}
        """
        results = {}

        if parallel:
            import threading
            threads = []

            for plugin_name in plugin_names:
                thread = threading.Thread(
                    target=lambda pn: results.update({pn: self.execute_plugin(pn, duration)})
                )
                threads.append(thread)
                thread.start()

            for thread in threads:
                thread.join()
        else:
            for plugin_name in plugin_names:
                results[plugin_name] = self.execute_plugin(plugin_name, duration)

        return results

    def print_plugins_info(self):
        """Imprime informações sobre todos os plugins carregados."""
        if not self.plugin_metadata:
            print("Nenhum plugin carregado.")
            return

        print("\n" + "="*80)
        print("PLUGINS DISPONÍVEIS")
        print("="*80)

        for plugin_name, metadata in self.plugin_metadata.items():
            print(f"\n[{plugin_name}]")
            print(f"  Nome: {metadata.get('name', 'N/A')}")
            print(f"  Versão: {metadata.get('version', 'N/A')}")
            print(f"  Tipo: {metadata.get('type', 'N/A')}")
            print(f"  Descrição: {metadata.get('description', 'N/A')}")
            print(f"  Comportamentos: {', '.join(metadata.get('behaviors', []))}")

        print("\n" + "="*80 + "\n")
