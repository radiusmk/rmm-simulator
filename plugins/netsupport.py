"""
Plugin Netsupport - Simula comportamento do Netsupport Manager
"""

import time
from typing import Dict, Any
from core.plugin_base import PluginBase
from utils.network import NetworkSimulator
from utils.process import ProcessSimulator
from utils.registry import RegistrySimulator
import winreg


class NetsupportPlugin(PluginBase):
    """Simula comportamentos do Netsupport Manager (RMM legítimo)."""

    def __init__(self):
        super().__init__()
        self.network = NetworkSimulator()
        self.process = ProcessSimulator()
        self.registry = RegistrySimulator()
        self.config = {}

    def get_metadata(self) -> Dict[str, Any]:
        return {
            'name': 'Netsupport',
            'version': '13.x',
            'description': 'Simula comportamento de Netsupport Manager - RMM legítimo',
            'type': 'rmm',
            'author': 'Blueteam',
            'behaviors': [
                'Conexões TCP para gateways de Netsupport',
                'Registros em HKLM para driver NSM',
                'Criação de serviço Windows',
                'Monitoramento de tela e input',
                'Comunicação criptografada em porta específica'
            ]
        }

    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """Inicializa o plugin Netsupport."""
        try:
            self.config = config or {}
            self.log_info("Netsupport plugin inicializado")
            return True
        except Exception as e:
            self.log_error(f"Erro ao inicializar: {str(e)}")
            return False

    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        """Executa simulação do Netsupport Manager."""
        try:
            self.log_info(f"Iniciando simulação Netsupport por {duration}s")

            # Servidores típicos de Netsupport
            netsupport_hosts = [
                ("gateway.netsupport.com", 9000),
                ("backup.netsupport.com", 9001),
            ]

            # Simula criação de processo de serviço
            self.log_info("Iniciando serviço Netsupport")
            self.process.create_simulated_process("netsupport.exe", [])

            # Simula múltiplos processos de monitoring
            self.log_info("Criando múltiplos processos de monitoramento")
            self.process.create_simulated_process("nsm.exe", [])

            # Simula criação de chaves no registro para serviço
            self.log_info("Configurando registro para serviço")
            self.registry.create_registry_key(
                winreg.HKEY_CURRENT_USER,
                r"Software\Netsupport"
            )
            
            # Simula driver registry (típico de Netsupport)
            self.registry.create_registry_key(
                winreg.HKEY_CURRENT_USER,
                r"Software\Netsupport\NSM"
            )

            # Simula conexões TCP na porta específica de Netsupport (9000/9001)
            self.log_info("Simulando conexões TCP na porta Netsupport")
            for host, port in netsupport_hosts:
                self.network.create_tcp_connection(host, port, timeout=3)
                time.sleep(2)

            # DNS lookups
            self.log_info("Realizando DNS lookups")
            for host, _ in netsupport_hosts:
                self.network.simulate_dns_lookup(host)
                time.sleep(1)

            # Simula comunicação periódica característical
            self.log_info("Simulando comunicação periódica")
            self.network.simulate_periodic_connections(
                netsupport_hosts,
                interval=25,
                duration=min(30, duration),
                connection_type="tcp"
            )

            self.log_info("Simulação Netsupport concluída")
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
