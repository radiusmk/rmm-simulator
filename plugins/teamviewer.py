"""
Plugin TeamViewer - Simula comportamento do TeamViewer
"""

import time
import winreg
from typing import Dict, Any
from pathlib import Path
from core.plugin_base import PluginBase
from utils.network import NetworkSimulator
from utils.process import ProcessSimulator
from utils.registry import RegistrySimulator
from utils.system import SystemInfo


class TeamviewerPlugin(PluginBase):
    """Simula comportamentos do TeamViewer (RMM legítimo)."""

    def __init__(self):
        super().__init__()
        self.network = NetworkSimulator()
        self.process = ProcessSimulator()
        self.registry = RegistrySimulator()
        self.system = SystemInfo()
        self.config = {}

    def get_metadata(self) -> Dict[str, Any]:
        return {
            'name': 'TeamViewer',
            'version': '15.x',
            'description': 'Simula comportamento de TeamViewer - RMM legítimo',
            'type': 'rmm',
            'author': 'Blueteam',
            'behaviors': [
                'Conexões TCP para servidores de roteamento',
                'Modificações no registro Windows',
                'Criação de processos auxiliares',
                'Comunicação periódica com C2',
                'DNS lookups'
            ]
        }

    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """Inicializa o plugin TeamViewer."""
        try:
            self.config = config or {}
            self.log_info("TeamViewer plugin inicializado")
            return True
        except Exception as e:
            self.log_error(f"Erro ao inicializar: {str(e)}")
            return False

    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        """Executa simulação do TeamViewer."""
        try:
            self.log_info(f"Iniciando simulação TeamViewer por {duration}s")
            
            # Servidores típicos do TeamViewer
            teamviewer_hosts = [
                ("secure.teamviewer.com", 443),
                ("webcache.teamviewer.com", 443),
                ("router.teamviewer.com", 443),
            ]

            # Simula criação de arquivo de log
            self.log_info("Criando arquivos de log")
            log_dir = Path.home() / "AppData" / "Local" / "Temp" / "TeamViewer"
            self.system.create_directory(str(log_dir), track_cleanup=True)
            self.system.write_file(
                str(log_dir / "teamviewer.log"),
                "TeamViewer session log\nConnection established\n",
                track_cleanup=True
            )

            # Simula criação de processo auxiliar
            self.log_info("Criando processos do TeamViewer")
            self.process.create_simulated_process("TeamViewer.exe", [])

            # Simula modificações no registro
            self.log_info("Registrando no Windows Registry")
            self.registry.add_to_startup("TeamViewer", "C:\\Program Files\\TeamViewer\\TeamViewer.exe")
            
            # Simula conexões de rede
            self.log_info("Simulando tráfego de rede TeamViewer")
            for host, port in teamviewer_hosts:
                self.network.simulate_https_request(f"https://{host}/api/status")
                time.sleep(min(2, duration / len(teamviewer_hosts)))

            # Simula DNS lookups
            self.log_info("Realizando DNS lookups")
            for host, _ in teamviewer_hosts:
                self.network.simulate_dns_lookup(host)
                time.sleep(1)

            # Simula tráfego periódico
            self.log_info("Simulando comunicação periódica")
            self.network.simulate_periodic_connections(
                teamviewer_hosts,
                interval=10,
                duration=min(30, duration),
                connection_type="tcp"
            )

            self.log_info("Simulação TeamViewer concluída")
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
            # Nota: registry cleanup é destrutivo, desabilitado por segurança
            self.log_info("Limpeza concluída")
            return True
        except Exception as e:
            self.log_error(f"Erro na limpeza: {str(e)}")
            return False
