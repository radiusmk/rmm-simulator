"""
Plugin Splashtop - Simula comportamento do Splashtop
"""

import time
from typing import Dict, Any
from core.plugin_base import PluginBase
from utils.network import NetworkSimulator
from utils.process import ProcessSimulator
from utils.registry import RegistrySimulator
import winreg


class SplashtopPlugin(PluginBase):
    """Simula comportamentos do Splashtop (RMM legítimo)."""

    def __init__(self):
        super().__init__()
        self.network = NetworkSimulator()
        self.process = ProcessSimulator()
        self.registry = RegistrySimulator()
        self.config = {}

    def get_metadata(self) -> Dict[str, Any]:
        return {
            'name': 'Splashtop',
            'version': '3.x',
            'description': 'Simula comportamento de Splashtop - RMM legítimo',
            'type': 'rmm',
            'author': 'Blueteam',
            'behaviors': [
                'Conexões HTTPS para cloud servers',
                'Registros no Sistema e Usuário',
                'Processos de streaming de tela',
                'Monitoramento de entrada (mouse/teclado)',
                'Atualizações periódicas de status'
            ]
        }

    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """Inicializa o plugin Splashtop."""
        try:
            self.config = config or {}
            self.log_info("Splashtop plugin inicializado")
            return True
        except Exception as e:
            self.log_error(f"Erro ao inicializar: {str(e)}")
            return False

    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        """Executa simulação do Splashtop."""
        try:
            self.log_info(f"Iniciando simulação Splashtop por {duration}s")

            # Servidores típicos de Splashtop
            splashtop_hosts = [
                ("secure.splashtopconnect.com", 443),
                ("oit-xpc-gw.splashtop.com", 443),
            ]

            # Simula processo de streaming
            self.log_info("Iniciando processo de streaming de tela")
            self.process.create_simulated_process("splashtop.exe", [])

            # Simula árvore de processos (streaming parent + worker threads)
            self.log_info("Criando árvore de processos")
            self.process.create_process_tree(
                "splashtop_worker.exe",
                []
            )

            # Simula criação de chaves no registro para persistência
            self.log_info("Criando entradas no registro")
            self.registry.create_registry_key(
                winreg.HKEY_CURRENT_USER,
                r"Software\Splashtop"
            )
            self.registry.add_to_startup("Splashtop", "C:\\Program Files\\Splashtop\\Splashtop.exe")

            # Simula HTTPS requests (típicas do Splashtop)
            self.log_info("Simulando comunicação HTTPS")
            for host, port in splashtop_hosts:
                self.network.simulate_https_request(f"https://{host}/status")
                time.sleep(2)

            # DNS lookups
            self.log_info("Realizando DNS lookups")
            for host, _ in splashtop_hosts:
                self.network.simulate_dns_lookup(host)
                time.sleep(1)

            # Simula tráfego periódico de heartbeat
            self.log_info("Simulando heartbeat/keep-alive")
            self.network.simulate_periodic_connections(
                splashtop_hosts,
                interval=20,
                duration=min(30, duration),
                connection_type="tcp"
            )

            self.log_info("Simulação Splashtop concluída")
            return True

        except Exception as e:
            self.log_error(f"Erro na execução: {str(e)}")
            return False

    def cleanup(self) -> bool:
        """Limpa recursos do plugin."""
        try:
            self.network.stop()
            self.network.close_all_connections()
            self.process.cleanup_spawned_processes()
            self.log_info("Limpeza concluída")
            return True
        except Exception as e:
            self.log_error(f"Erro na limpeza: {str(e)}")
            return False
