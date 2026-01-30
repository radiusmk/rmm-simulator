"""
Utilitários de Sistema - Informações e operações do sistema operacional
"""

import os
import sys
import platform
import time
import logging
from typing import Dict, Any
from pathlib import Path


class SystemInfo:
    """Coleta informações do sistema."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def get_system_info(self) -> Dict[str, Any]:
        """
        Coleta informações gerais do sistema.
        
        Returns:
            dict: Dicionário com informações do sistema
        """
        try:
            return {
                'platform': platform.system(),
                'release': platform.release(),
                'version': platform.version(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'hostname': platform.node(),
                'username': os.getenv('USERNAME', 'Unknown'),
                'python_version': platform.python_version(),
                'python_impl': platform.python_implementation()
            }
        except Exception as e:
            self.logger.error(f"Erro ao obter info do sistema: {str(e)}")
            return {}

    def get_disk_info(self) -> Dict[str, Any]:
        """
        Coleta informações de disco.
        
        Returns:
            dict: Informações de espaço em disco
        """
        try:
            import shutil
            total, used, free = shutil.disk_usage("\\")
            return {
                'total_bytes': total,
                'used_bytes': used,
                'free_bytes': free,
                'total_gb': total / (1024**3),
                'used_gb': used / (1024**3),
                'free_gb': free / (1024**3),
                'percent_used': (used / total) * 100 if total > 0 else 0
            }
        except Exception as e:
            self.logger.error(f"Erro ao obter info de disco: {str(e)}")
            return {}

    def get_memory_info(self) -> Dict[str, Any]:
        """
        Coleta informações de memória.
        
        Returns:
            dict: Informações de RAM
        """
        try:
            import psutil
            memory = psutil.virtual_memory()
            return {
                'total_bytes': memory.total,
                'used_bytes': memory.used,
                'available_bytes': memory.available,
                'percent_used': memory.percent,
                'total_gb': memory.total / (1024**3),
                'used_gb': memory.used / (1024**3),
                'available_gb': memory.available / (1024**3)
            }
        except Exception as e:
            self.logger.error(f"Erro ao obter info de memória: {str(e)}")
            return {}

    def is_admin(self) -> bool:
        """
        Verifica se o script está rodando com privilégios de administrador.
        
        Returns:
            bool: True se admin, False caso contrário
        """
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False

    def get_environment_variables(self) -> Dict[str, str]:
        """
        Retorna variáveis de ambiente.
        
        Returns:
            dict: Dicionário de variáveis de ambiente
        """
        return dict(os.environ)

    def get_temp_directory(self) -> str:
        """
        Retorna diretório de temporários.
        
        Returns:
            str: Caminho do diretório temp
        """
        return os.path.expandvars(r'%TEMP%')

    def get_appdata_directory(self) -> str:
        """
        Retorna diretório AppData.
        
        Returns:
            str: Caminho do AppData
        """
        return os.path.expandvars(r'%APPDATA%')

    def get_localappdata_directory(self) -> str:
        """
        Retorna diretório LocalAppData.
        
        Returns:
            str: Caminho do LocalAppData
        """
        return os.path.expandvars(r'%LOCALAPPDATA%')

    def get_windows_directory(self) -> str:
        """
        Retorna diretório do Windows.
        
        Returns:
            str: Caminho do Windows
        """
        return os.path.expandvars(r'%WINDIR%')

    def create_directory(self, path: str, track_cleanup: bool = True) -> bool:
        """
        Cria um diretório.
        
        Args:
            path: Caminho do diretório
            track_cleanup: Se True, rastreia para cleanup posterior
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            self.logger.debug(f"[*] Criando diretório: {path}")
            Path(path).mkdir(parents=True, exist_ok=True)
            
            # Rastrear para cleanup (se for novo)
            if track_cleanup and os.path.isdir(path):
                from utils.cleanup import get_cleanup_manager
                get_cleanup_manager().track_directory_created(path)
            
            self.logger.info(f"[+] Diretório criado/existe: {path}")
            return True
        except Exception as e:
            self.logger.error(f"[X] Falha ao criar diretório {path}: {str(e)}")
            return False

    def file_exists(self, path: str) -> bool:
        """
        Verifica se um arquivo existe.
        
        Args:
            path: Caminho do arquivo
            
        Returns:
            bool: True se existe
        """
        return Path(path).exists()

    def delete_file(self, path: str) -> bool:
        """
        Deleta um arquivo.
        
        Args:
            path: Caminho do arquivo
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            Path(path).unlink()
            self.logger.info(f"Arquivo deletado: {path}")
            return True
        except Exception as e:
            self.logger.error(f"Falha ao deletar arquivo: {str(e)}")
            return False

    def write_file(self, path: str, content: str, append: bool = False, track_cleanup: bool = True) -> bool:
        """
        Escreve em um arquivo.
        
        Args:
            path: Caminho do arquivo
            content: Conteúdo a escrever
            append: Se True, append; se False, sobrescreve
            track_cleanup: Se True, rastreia para cleanup posterior
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            mode = 'a' if append else 'w'
            self.logger.debug(f"[*] Escrevendo arquivo: {path}")
            with open(path, mode) as f:
                f.write(content)
            
            # Rastrear para cleanup
            if track_cleanup and not append:
                from utils.cleanup import get_cleanup_manager
                get_cleanup_manager().track_file_created(path)
            
            self.logger.info(f"[+] Arquivo escrito: {path}")
            return True
        except Exception as e:
            self.logger.error(f"[X] Falha ao escrever arquivo: {str(e)}")
            return False

    def copy_file(self, src: str, dst: str) -> bool:
        """
        Copia um arquivo.
        
        Args:
            src: Arquivo fonte
            dst: Arquivo destino
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            import shutil
            shutil.copy2(src, dst)
            self.logger.info(f"Arquivo copiado: {src} -> {dst}")
            return True
        except Exception as e:
            self.logger.error(f"Falha ao copiar arquivo: {str(e)}")
            return False

    def sleep(self, seconds: float):
        """
        Pausa a execução.
        
        Args:
            seconds: Tempo em segundos
        """
        time.sleep(seconds)
