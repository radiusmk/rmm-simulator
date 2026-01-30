"""
Utilitários de Registro Windows - Manipulação de chaves e valores do registro
"""

import winreg
import logging
from typing import Any, Optional, List
from pathlib import Path


class RegistrySimulator:
    """Simula manipulações no registro Windows típicas de RMM/RAT."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.created_keys: List[Tuple] = []  # Lista de (hive, path) para cleanup

    def create_registry_key(self, hive: int, path: str, track_cleanup: bool = True) -> bool:
        """
        Cria uma chave no registro.
        
        Args:
            hive: Hive do registro (ex: winreg.HKEY_CURRENT_USER)
            path: Caminho da chave (ex: r"Software\MyApp")
            track_cleanup: Se True, rastreia para cleanup posterior
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            self.logger.debug(f"[*] Criando chave no registro: {path}")
            key = winreg.CreateKey(hive, path)
            winreg.CloseKey(key)
            self.created_keys.append((hive, path))
            
            # Rastrear no CleanupManager
            if track_cleanup:
                from utils.cleanup import get_cleanup_manager
                get_cleanup_manager().track_registry_key_created(hive, path)
            
            self.logger.info(f"[+] Chave do registro criada: {path}")
            return True
        except Exception as e:
            self.logger.error(f"[X] Falha ao criar chave {path}: {str(e)}")
            return False

    def set_registry_value(
        self,
        hive: int,
        path: str,
        value_name: str,
        value_data: Any,
        value_type: int = winreg.REG_SZ
    ) -> bool:
        """
        Define um valor no registro.
        
        Args:
            hive: Hive do registro
            path: Caminho da chave
            value_name: Nome do valor
            value_data: Dados do valor
            value_type: Tipo de valor (REG_SZ, REG_DWORD, REG_BINARY, etc.)
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            self.logger.debug(f"[*] Definindo valor no registro: {path}\\{value_name}")
            key = winreg.OpenKey(hive, path, 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key, value_name, 0, value_type, value_data)
            winreg.CloseKey(key)
            self.logger.info(f"[+] Valor do registro definido: {path}\\{value_name}")
            return True
        except Exception as e:
            self.logger.error(f"[X] Falha ao definir valor {value_name}: {str(e)}")
            return False

    def get_registry_value(
        self,
        hive: int,
        path: str,
        value_name: str
    ) -> Optional[Any]:
        """
        Lê um valor do registro.
        
        Args:
            hive: Hive do registro
            path: Caminho da chave
            value_name: Nome do valor
            
        Returns:
            Any: Valor lido ou None se erro
        """
        try:
            key = winreg.OpenKey(hive, path)
            value, value_type = winreg.QueryValueEx(key, value_name)
            winreg.CloseKey(key)
            self.logger.debug(f"Valor do registro lido: {path}\\{value_name}")
            return value
        except Exception as e:
            self.logger.debug(f"Falha ao ler valor {value_name}: {str(e)}")
            return None

    def add_to_startup(self, app_name: str, app_path: str) -> bool:
        """
        Adiciona aplicação à inicialização automática (Run/RunOnce).
        
        Args:
            app_name: Nome da aplicação
            app_path: Caminho do executável
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            self.create_registry_key(winreg.HKEY_CURRENT_USER, path)
            return self.set_registry_value(
                winreg.HKEY_CURRENT_USER,
                path,
                app_name,
                app_path
            )
        except Exception as e:
            self.logger.error(f"Falha ao adicionar à inicialização: {str(e)}")
            return False

    def add_to_runonce(self, app_name: str, app_path: str) -> bool:
        """
        Adiciona aplicação para executar uma vez na inicialização.
        
        Args:
            app_name: Nome da aplicação
            app_path: Caminho do executável
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            path = r"Software\Microsoft\Windows\CurrentVersion\RunOnce"
            self.create_registry_key(winreg.HKEY_CURRENT_USER, path)
            return self.set_registry_value(
                winreg.HKEY_CURRENT_USER,
                path,
                app_name,
                app_path
            )
        except Exception as e:
            self.logger.error(f"Falha ao adicionar ao RunOnce: {str(e)}")
            return False

    def create_shell_extension(self, ext_name: str) -> bool:
        """
        Cria uma entrada de extensão shell.
        
        Args:
            ext_name: Nome da extensão
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            path = rf"Software\Microsoft\Windows\CurrentVersion\Explorer\ShellExecuteHooks\{ext_name}"
            return self.create_registry_key(winreg.HKEY_CURRENT_USER, path)
        except Exception as e:
            self.logger.error(f"Falha ao criar shell extension: {str(e)}")
            return False

    def modify_file_association(self, extension: str, handler: str) -> bool:
        """
        Modifica associação de extensão de arquivo.
        
        Args:
            extension: Extensão (.txt, .exe, etc)
            handler: Handler para a extensão
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            path = extension
            return self.set_registry_value(
                winreg.HKEY_CLASSES_ROOT,
                path,
                "",
                handler
            )
        except Exception as e:
            self.logger.error(f"Falha ao modificar associação: {str(e)}")
            return False

    def enumerate_registry_key(self, hive: int, path: str) -> List[str]:
        """
        Lista subchaves de um caminho no registro.
        
        Args:
            hive: Hive do registro
            path: Caminho da chave
            
        Returns:
            list: Lista de nomes de subchaves
        """
        try:
            key = winreg.OpenKey(hive, path)
            subkeys = []
            i = 0
            while True:
                try:
                    subkey = winreg.EnumKey(key, i)
                    subkeys.append(subkey)
                    i += 1
                except OSError:
                    break
            winreg.CloseKey(key)
            return subkeys
        except Exception as e:
            self.logger.error(f"Falha ao enumerar chaves: {str(e)}")
            return []

    def cleanup_registry(self):
        """Remove chaves criadas (CUIDADO: Destrutivo)."""
        for hive, path in reversed(self.created_keys):
            try:
                winreg.DeleteKey(hive, path)
                self.logger.info(f"Chave deletada: {path}")
            except Exception as e:
                self.logger.debug(f"Falha ao deletar chave {path}: {str(e)}")
        self.created_keys.clear()
