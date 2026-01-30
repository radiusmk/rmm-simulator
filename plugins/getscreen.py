"""
Plugin GetScreen - Simula comportamento do GetScreen
"""

import time
from typing import Dict, Any
from core.plugin_base import PluginBase
from utils.network import NetworkSimulator
from utils.process import ProcessSimulator
from utils.registry import RegistrySimulator
import winreg


class GetscreenPlugin(PluginBase):
    """Simula comportamentos do GetScreen (RMM legítimo)."""

    def __init__(self):
        super().__init__()
        self.network = NetworkSimulator()
        self.process = ProcessSimulator()
        self.registry = RegistrySimulator()
        self.config = {}

    def get_metadata(self) -> Dict[str, Any]:
        return {
            'name': 'GetScreen',
            'version': '5.x',
            'description': 'Simula comportamento de GetScreen - RMM legítimo',
            'type': 'rmm',
            'author': 'Blueteam',
            'behaviors': [
                'Conexões TCP/HTTPS para cloud',
                'Registros em HKCU e HKLM',
                'Processos de captura de tela contínua',
                'Listener de entrada do usuário',
                'Comunicação com compression de dados'
            ]
        }

    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """Inicializa o plugin GetScreen."""
        try:
            self.config = config or {}
            self.log_info("GetScreen plugin inicializado")
            return True
        except Exception as e:
            self.log_error(f"Erro ao inicializar: {str(e)}")
            return False

    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        """Executa simulação do GetScreen."""
        try:
            self.log_info(f"Iniciando simulação GetScreen por {duration}s")

            # Servidores típicos de GetScreen
            getscreen_hosts = [
                ("cloud.getscreen.me", 443),
                ("relay.getscreen.com", 5800),
            ]

            # Simula processo de captura de tela
            self.log_info("Iniciando captura de tela simulada")
            self.process.create_simulated_process("getscreen.exe", [])

            # Simula processo de listener de input
            self.log_info("Iniciando listener de input")
            self.process.create_simulated_process("gs_agent.exe", [])

            # Simula enumeração de processos (típico para monitoramento)
            procs = self.process.enumerate_processes()
            self.log_debug(f"Enumerados {len(procs)} processos")

            # Simula registros no registro
            self.log_info("Criando entradas de configuração")
            self.registry.create_registry_key(
                winreg.HKEY_CURRENT_USER,
                r"Software\GetScreen"
            )
            self.registry.create_registry_key(
                winreg.HKEY_CURRENT_USER,
                r"Software\GetScreen\Config"
            )

            # Simula HTTPS para cloud
            self.log_info("Simulando comunicação com cloud")
            for host, port in getscreen_hosts:
                self.network.simulate_https_request(f"https://{host}/api/heartbeat")
                time.sleep(2)

            # DNS lookups
            self.log_info("Realizando DNS lookups")
            for host, _ in getscreen_hosts:
                self.network.simulate_dns_lookup(host)
                time.sleep(1)

            # Simula transferência de dados (com compression)
            self.log_info("Simulando transferência de dados comprimidos")
            self.network.simulate_periodic_connections(
                getscreen_hosts,
                interval=5,
                duration=min(20, duration),
                connection_type="tcp"
            )

            self.log_info("Simulação GetScreen concluída")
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
