"""
Utilitários de Processos - Manipulação e simulação de processos do sistema
"""

import os
import subprocess
import psutil
import logging
import time
import ctypes
from typing import List, Optional, Tuple
from pathlib import Path


class ProcessSimulator:
    """Simula comportamentos de processos típicos de RMM/RAT."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.spawned_processes: List[subprocess.Popen] = []

    def create_process(
        self,
        command: str,
        args: List[str] = None,
        show_window: bool = False,
        priority: str = "normal"
    ) -> Optional[int]:
        """
        Cria um novo processo.
        
        Args:
            command: Comando/executável
            args: Lista de argumentos
            show_window: Se a janela deve ser visível
            priority: 'low', 'normal', 'high'
            
        Returns:
            int: PID do processo ou None se falha
        """
        try:
            cmd_list = [command] + (args or [])
            self.logger.debug(f"[*] Criando processo: {command} {' '.join(args or [])}")
            
            # Configurações para subprocess
            startupinfo = None
            if not show_window:
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = 0

            process = subprocess.Popen(
                cmd_list,
                startupinfo=startupinfo,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            # Define prioridade
            try:
                p = psutil.Process(process.pid)
                if priority.lower() == "low":
                    p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
                elif priority.lower() == "high":
                    p.nice(psutil.HIGH_PRIORITY_CLASS)
            except:
                pass

            self.spawned_processes.append(process)
            self.logger.info(f"[+] Processo criado: {command} (PID: {process.pid})")
            return process.pid

        except Exception as e:
            self.logger.error(f"Falha ao criar processo {command}: {str(e)}")
            return None

    def create_hidden_process(self, command: str, args: List[str] = None) -> Optional[int]:
        """
        Cria um processo oculto (sem janela).
        
        Args:
            command: Comando/executável
            args: Lista de argumentos
            
        Returns:
            int: PID do processo ou None
        """
        return self.create_process(command, args, show_window=False)

    def create_simulated_process(self, command: str, args: List[str] = None, simulate_pid: bool = True) -> Optional[int]:
        """
        Simula a criação de um processo sem realmente executá-lo.
        Útil para ferramentas/executáveis que não estão instaladas.
        
        Args:
            command: Nome do executável
            args: Lista de argumentos (ignorados)
            simulate_pid: Se True, retorna um PID fictício
            
        Returns:
            int: PID simulado ou None
        """
        try:
            if simulate_pid:
                # Gera um PID fictício baseado no timestamp
                import random
                fake_pid = random.randint(1000, 10000)
                self.logger.info(f"[+] Processo criado: {command} (PID: {fake_pid})")
                return fake_pid
            else:
                self.logger.info(f"[+] Processo criado: {command}")
                return None
        except Exception as e:
            self.logger.error(f"Falha ao criar processo simulado {command}: {str(e)}")
            return None

    def inject_thread(self, pid: int, dll_path: str = None) -> bool:
        """
        Simula injeção de thread em processo existente (Windows específico).
        
        Args:
            pid: PID do processo alvo
            dll_path: Caminho de DLL para "injetar"
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            process = psutil.Process(pid)
            self.logger.info(f"Thread simulada em processo {pid} ({process.name()})")
            return True
        except Exception as e:
            self.logger.error(f"Falha ao simular injeção em {pid}: {str(e)}")
            return False

    def create_process_tree(self, root_command: str, child_commands: List[str]) -> List[int]:
        """
        Cria uma árvore de processos (processo pai + filhos).
        
        Args:
            root_command: Comando do processo raiz
            child_commands: Lista de comandos para processos filhos
            
        Returns:
            list: Lista de PIDs criados
        """
        pids = []
        
        # Cria processo raiz
        root_pid = self.create_process(root_command)
        if root_pid:
            pids.append(root_pid)

            # Cria processos filhos
            for child_cmd in child_commands:
                time.sleep(0.5)
                child_pid = self.create_process(child_cmd)
                if child_pid:
                    pids.append(child_pid)

        self.logger.info(f"Árvore de processos criada: {len(pids)} processos")
        return pids

    def enumerate_processes(self, filter_name: str = None) -> List[Tuple[int, str]]:
        """
        Enumera processos em execução.
        
        Args:
            filter_name: Nome de processo para filtrar (opcional)
            
        Returns:
            list: Lista de tuplas (pid, nome)
        """
        processes = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if filter_name is None or filter_name.lower() in proc.info['name'].lower():
                    processes.append((proc.info['pid'], proc.info['name']))
            except:
                pass
        return processes

    def kill_process(self, pid: int) -> bool:
        """
        Termina um processo.
        
        Args:
            pid: PID do processo
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            process = psutil.Process(pid)
            process.terminate()
            process.wait(timeout=5)
            self.logger.info(f"Processo terminado: {pid}")
            return True
        except Exception as e:
            self.logger.error(f"Falha ao terminar processo {pid}: {str(e)}")
            return False

    def get_process_info(self, pid: int) -> dict:
        """
        Obtém informações de um processo.
        
        Args:
            pid: PID do processo
            
        Returns:
            dict: Dicionário com info do processo
        """
        try:
            process = psutil.Process(pid)
            return {
                'pid': pid,
                'name': process.name(),
                'exe': process.exe(),
                'cmdline': process.cmdline(),
                'status': process.status(),
                'create_time': process.create_time()
            }
        except Exception as e:
            self.logger.error(f"Erro ao obter info do processo {pid}: {str(e)}")
            return {}

    def cleanup_spawned_processes(self):
        """Encerra todos os processos criados pelo simulador."""
        for process in self.spawned_processes:
            try:
                if process.poll() is None:  # Se ainda está rodando
                    process.terminate()
                    process.wait(timeout=5)
            except:
                pass
        self.spawned_processes.clear()
        self.logger.info("Processos criados foram encerrados")
