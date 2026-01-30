"""
Plugin Base Class - Interface padrão para todos os plugins RMM/RAT
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from datetime import datetime
import logging


class PluginBase(ABC):
    """
    Classe base abstrata que define a interface para plugins de RMM/RAT.
    Todos os plugins devem herdar desta classe e implementar os métodos abstratos.
    """

    def __init__(self):
        """Inicializa o plugin com configurações padrão."""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.is_running = False
        self.start_time = None

    @abstractmethod
    def get_metadata(self) -> Dict[str, Any]:
        """
        Retorna metadados do plugin (nome, versão, descrição, tipo).

        Returns:
            dict: Dicionário com informações do plugin
                {
                    'name': str,
                    'version': str,
                    'description': str,
                    'type': str ('rmm' ou 'rat'),
                    'author': str,
                    'behaviors': list of str
                }
        """
        pass

    @abstractmethod
    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """
        Inicializa o plugin com as configurações fornecidas.
        
        Args:
            config: Dicionário de configuração opcional
            
        Returns:
            bool: True se inicialização bem-sucedida, False caso contrário
        """
        pass

    @abstractmethod
    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        """
        Executa a simulação do comportamento RMM/RAT.
        
        Args:
            duration: Duração da simulação em segundos (padrão: 60)
            *args: Argumentos posicionais adicionais
            **kwargs: Argumentos nomeados adicionais
            
        Returns:
            bool: True se execução bem-sucedida, False caso contrário
        """
        pass

    @abstractmethod
    def cleanup(self) -> bool:
        """
        Limpa recursos utilizados pelo plugin.
        
        Returns:
            bool: True se limpeza bem-sucedida, False caso contrário
        """
        pass

    def get_runtime(self) -> float:
        """
        Retorna o tempo de execução do plugin em segundos.
        
        Returns:
            float: Tempo em segundos desde início da execução
        """
        if self.start_time is None:
            return 0
        return (datetime.now() - self.start_time).total_seconds()

    def log_info(self, message: str):
        """Log de informação."""
        self.logger.info(message)

    def log_error(self, message: str):
        """Log de erro."""
        self.logger.error(message)

    def log_debug(self, message: str):
        """Log de debug."""
        self.logger.debug(message)

    def log_warning(self, message: str):
        """Log de aviso."""
        self.logger.warning(message)
