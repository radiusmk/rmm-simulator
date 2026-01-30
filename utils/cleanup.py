"""
Cleanup Manager - Rastreia e limpa artifacts criados durante simulações
"""

import os
import logging
import winreg
from typing import List, Tuple, Dict, Set
from pathlib import Path


class CleanupManager:
    """
    Gerencia rastreamento e limpeza de artifacts (arquivos e registry) criados.
    Centraliza todas as operações de cleanup de forma segura.
    """

    def __init__(self):
        """Inicializa o gerenciador de cleanup."""
        self.logger = logging.getLogger(__name__)
        self.created_files: Set[str] = set()
        self.created_registry_keys: List[Tuple[int, str]] = []
        self.created_directories: Set[str] = set()
        self.dry_run = False
        self.verbose = False

    def track_file_created(self, file_path: str) -> None:
        """
        Registra um arquivo criado para limpeza posterior.
        
        Args:
            file_path: Caminho completo do arquivo
        """
        if not file_path:
            return
        
        abs_path = os.path.abspath(file_path)
        self.created_files.add(abs_path)
        self.logger.debug(f"Arquivo rastreado para cleanup: {abs_path}")

    def track_directory_created(self, dir_path: str) -> None:
        """
        Registra um diretório criado para limpeza posterior.
        
        Args:
            dir_path: Caminho completo do diretório
        """
        if not dir_path:
            return
        
        abs_path = os.path.abspath(dir_path)
        self.created_directories.add(abs_path)
        self.logger.debug(f"Diretório rastreado para cleanup: {abs_path}")

    def track_registry_key_created(self, hive: int, path: str) -> None:
        """
        Registra uma chave de registro criada para limpeza posterior.
        
        Args:
            hive: Hive do registro (ex: winreg.HKEY_CURRENT_USER)
            path: Caminho da chave
        """
        if not path:
            return
        
        self.created_registry_keys.append((hive, path))
        hive_name = self._get_hive_name(hive)
        self.logger.debug(f"Chave de registro rastreada: {hive_name}\\{path}")

    def clean_files(self, dry_run: bool = False, ask_confirmation: bool = True) -> Dict[str, int]:
        """
        Limpa arquivos rastreados.
        
        Args:
            dry_run: Se True, simula limpeza sem deletar
            ask_confirmation: Se True, pede confirmação antes de deletar
            
        Returns:
            dict: Estatísticas de limpeza {deleted: int, failed: int, skipped: int}
        """
        if not self.created_files:
            self.logger.info("Nenhum arquivo para limpar")
            return {'deleted': 0, 'failed': 0, 'skipped': 0}

        stats = {'deleted': 0, 'failed': 0, 'skipped': 0}

        if ask_confirmation and not dry_run:
            self._print_files_to_delete()
            response = input(f"\nDeseja deletar {len(self.created_files)} arquivo(s)? [s/N]: ").lower()
            if response != 's':
                self.logger.info("Limpeza de arquivos cancelada pelo usuário")
                stats['skipped'] = len(self.created_files)
                return stats

        self.logger.info(f"Iniciando limpeza de {len(self.created_files)} arquivo(s)...")

        for file_path in self.created_files:
            try:
                if dry_run:
                    self.logger.info(f"[DRY-RUN] Seria deletado: {file_path}")
                    stats['skipped'] += 1
                else:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                        if self.verbose:
                            self.logger.info(f"✓ Deletado: {file_path}")
                        stats['deleted'] += 1
                    else:
                        self.logger.debug(f"Arquivo não existe: {file_path}")
                        stats['skipped'] += 1

            except PermissionError:
                self.logger.warning(f"✗ Permissão negada ao deletar: {file_path}")
                stats['failed'] += 1
            except Exception as e:
                self.logger.error(f"✗ Erro ao deletar {file_path}: {str(e)}")
                stats['failed'] += 1

        self.created_files.clear()
        return stats

    def clean_directories(self, dry_run: bool = False, ask_confirmation: bool = True) -> Dict[str, int]:
        """
        Limpa diretórios rastreados (vazios).
        
        Args:
            dry_run: Se True, simula limpeza
            ask_confirmation: Se True, pede confirmação
            
        Returns:
            dict: Estatísticas {deleted: int, failed: int, skipped: int}
        """
        if not self.created_directories:
            self.logger.info("Nenhum diretório para limpar")
            return {'deleted': 0, 'failed': 0, 'skipped': 0}

        stats = {'deleted': 0, 'failed': 0, 'skipped': 0}

        # Ordenar em reverso para deletar diretórios aninhados primeiro
        sorted_dirs = sorted(self.created_directories, reverse=True, key=len)

        if ask_confirmation and not dry_run:
            self._print_dirs_to_delete(sorted_dirs)
            response = input(f"\nDeseja deletar {len(sorted_dirs)} diretório(s)? [s/N]: ").lower()
            if response != 's':
                self.logger.info("Limpeza de diretórios cancelada")
                stats['skipped'] = len(sorted_dirs)
                return stats

        self.logger.info(f"Iniciando limpeza de {len(sorted_dirs)} diretório(s)...")

        for dir_path in sorted_dirs:
            try:
                if dry_run:
                    self.logger.info(f"[DRY-RUN] Seria deletado: {dir_path}")
                    stats['skipped'] += 1
                else:
                    if os.path.exists(dir_path) and os.path.isdir(dir_path):
                        # Só deleta se vazio
                        if not os.listdir(dir_path):
                            os.rmdir(dir_path)
                            if self.verbose:
                                self.logger.info(f"✓ Deletado: {dir_path}")
                            stats['deleted'] += 1
                        else:
                            self.logger.warning(f"Diretório não vazio: {dir_path}")
                            stats['failed'] += 1
                    else:
                        self.logger.debug(f"Diretório não existe: {dir_path}")
                        stats['skipped'] += 1

            except PermissionError:
                self.logger.warning(f"✗ Permissão negada ao deletar: {dir_path}")
                stats['failed'] += 1
            except Exception as e:
                self.logger.error(f"✗ Erro ao deletar {dir_path}: {str(e)}")
                stats['failed'] += 1

        self.created_directories.clear()
        return stats

    def clean_registry(self, dry_run: bool = False, ask_confirmation: bool = True) -> Dict[str, int]:
        """
        Limpa chaves de registro rastreadas.
        
        Args:
            dry_run: Se True, simula limpeza
            ask_confirmation: Se True, pede confirmação
            
        Returns:
            dict: Estatísticas {deleted: int, failed: int, skipped: int}
        """
        if not self.created_registry_keys:
            self.logger.info("Nenhuma chave de registro para limpar")
            return {'deleted': 0, 'failed': 0, 'skipped': 0}

        stats = {'deleted': 0, 'failed': 0, 'skipped': 0}

        if ask_confirmation and not dry_run:
            self._print_registry_to_delete()
            response = input(f"\nDeseja deletar {len(self.created_registry_keys)} chave(s) de registro? [s/N]: ").lower()
            if response != 's':
                self.logger.info("Limpeza de registro cancelada")
                stats['skipped'] = len(self.created_registry_keys)
                return stats

        self.logger.info(f"Iniciando limpeza de {len(self.created_registry_keys)} chave(s) de registro...")

        # Reverter para deletar em ordem (chaves filhas primeiro)
        for hive, path in reversed(self.created_registry_keys):
            try:
                hive_name = self._get_hive_name(hive)
                
                if dry_run:
                    self.logger.info(f"[DRY-RUN] Seria deletada: {hive_name}\\{path}")
                    stats['skipped'] += 1
                else:
                    try:
                        winreg.DeleteKey(hive, path)
                        if self.verbose:
                            self.logger.info(f"✓ Deletada: {hive_name}\\{path}")
                        stats['deleted'] += 1
                    except FileNotFoundError:
                        self.logger.debug(f"Chave não existe: {hive_name}\\{path}")
                        stats['skipped'] += 1

            except PermissionError:
                self.logger.warning(f"✗ Permissão negada ao deletar: {hive_name}\\{path}")
                stats['failed'] += 1
            except Exception as e:
                self.logger.error(f"✗ Erro ao deletar {hive_name}\\{path}: {str(e)}")
                stats['failed'] += 1

        self.created_registry_keys.clear()
        return stats

    def clean_all(self, dry_run: bool = False, ask_confirmation: bool = True) -> Dict[str, Dict[str, int]]:
        """
        Limpa todos os artifacts (arquivos, diretórios e registry).
        
        Args:
            dry_run: Se True, simula limpeza
            ask_confirmation: Se True, pede confirmação
            
        Returns:
            dict: Estatísticas por tipo {files: {...}, directories: {...}, registry: {...}}
        """
        self.logger.info("Iniciando cleanup completo de artifacts...")
        
        results = {
            'files': self.clean_files(dry_run, ask_confirmation),
            'directories': self.clean_directories(dry_run, ask_confirmation),
            'registry': self.clean_registry(dry_run, ask_confirmation)
        }

        self._print_cleanup_summary(results, dry_run)
        return results

    def reset(self) -> None:
        """Limpa rastreamento sem deletar nada (reset)."""
        self.created_files.clear()
        self.created_directories.clear()
        self.created_registry_keys.clear()
        self.logger.info("Rastreamento de cleanup foi resetado")

    def get_stats(self) -> Dict[str, int]:
        """
        Retorna estatísticas de artifacts rastreados.
        
        Returns:
            dict: {files: int, directories: int, registry_keys: int}
        """
        return {
            'files': len(self.created_files),
            'directories': len(self.created_directories),
            'registry_keys': len(self.created_registry_keys)
        }

    def print_tracked_artifacts(self) -> None:
        """Exibe artifacts rastreados."""
        print("\n" + "="*80)
        print("ARTIFACTS RASTREADOS PARA CLEANUP")
        print("="*80)

        if self.created_files:
            print(f"\n[F] ARQUIVOS ({len(self.created_files)}):")
            for f in sorted(self.created_files):
                print(f"  {f}")
        else:
            print("\n[F] ARQUIVOS: Nenhum")

        if self.created_directories:
            print(f"\n[D] DIRETORIOS ({len(self.created_directories)}):")
            for d in sorted(self.created_directories):
                print(f"  {d}")
        else:
            print("\n[D] DIRETORIOS: Nenhum")

        if self.created_registry_keys:
            print(f"\n[R] CHAVES DE REGISTRO ({len(self.created_registry_keys)}):")
            for hive, path in self.created_registry_keys:
                hive_name = self._get_hive_name(hive)
                print(f"  {hive_name}\\{path}")
        else:
            print("\n[R] CHAVES DE REGISTRO: Nenhuma")

        print("\n" + "="*80 + "\n")

    # Métodos privados

    def _get_hive_name(self, hive: int) -> str:
        """Converte código de hive para nome legível."""
        hives = {
            winreg.HKEY_CLASSES_ROOT: "HKEY_CLASSES_ROOT",
            winreg.HKEY_CURRENT_USER: "HKEY_CURRENT_USER",
            winreg.HKEY_LOCAL_MACHINE: "HKEY_LOCAL_MACHINE",
            winreg.HKEY_USERS: "HKEY_USERS",
            winreg.HKEY_CURRENT_CONFIG: "HKEY_CURRENT_CONFIG",
        }
        return hives.get(hive, f"HIVE_{hive}")

    def _print_files_to_delete(self) -> None:
        """Exibe arquivos que serão deletados."""
        print(f"\n📄 Arquivos a serem deletados ({len(self.created_files)}):")
        for f in sorted(self.created_files)[:10]:
            print(f"  • {f}")
        if len(self.created_files) > 10:
            print(f"  ... e {len(self.created_files) - 10} arquivo(s) mais")

    def _print_dirs_to_delete(self, dirs: List[str]) -> None:
        """Exibe diretórios que serão deletados."""
        print(f"\n📁 Diretórios a serem deletados ({len(dirs)}):")
        for d in dirs[:10]:
            print(f"  • {d}")
        if len(dirs) > 10:
            print(f"  ... e {len(dirs) - 10} diretório(s) mais")

    def _print_registry_to_delete(self) -> None:
        """Exibe chaves de registro que serão deletadas."""
        print(f"\n🔑 Chaves de registro a serem deletadas ({len(self.created_registry_keys)}):")
        for hive, path in self.created_registry_keys[:10]:
            hive_name = self._get_hive_name(hive)
            print(f"  • {hive_name}\\{path}")
        if len(self.created_registry_keys) > 10:
            print(f"  ... e {len(self.created_registry_keys) - 10} chave(s) mais")

    def _print_cleanup_summary(self, results: Dict, dry_run: bool) -> None:
        """Exibe sumário da limpeza."""
        print("\n" + "="*80)
        print("SUMÁRIO DE CLEANUP")
        print("="*80)

        if dry_run:
            print("[DRY-RUN MODE] - Nenhum arquivo foi realmente deletado\n")

        total_deleted = sum(r['deleted'] for r in results.values())
        total_failed = sum(r['failed'] for r in results.values())
        total_skipped = sum(r['skipped'] for r in results.values())

        print(f"[F] Arquivos:        {results['files']['deleted']} deletados, "
              f"{results['files']['failed']} erros, {results['files']['skipped']} pulados")
        print(f"[D] Diretorios:      {results['directories']['deleted']} deletados, "
              f"{results['directories']['failed']} erros, {results['directories']['skipped']} pulados")
        print(f"[R] Registry:        {results['registry']['deleted']} deletados, "
              f"{results['registry']['failed']} erros, {results['registry']['skipped']} pulados")

        print(f"\nTotal: {total_deleted} deletados, {total_failed} erros, {total_skipped} pulados")
        print("="*80 + "\n")


# Instância global para uso compartilhado
_cleanup_manager: CleanupManager = None


def get_cleanup_manager() -> CleanupManager:
    """Retorna instância singleton do CleanupManager."""
    global _cleanup_manager
    if _cleanup_manager is None:
        _cleanup_manager = CleanupManager()
    return _cleanup_manager
