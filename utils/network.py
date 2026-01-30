"""
Utilitários de Rede - Simulação de conexões e tráfego de rede
"""

import socket
import struct
import random
import threading
import time
import logging
from typing import List, Tuple, Optional
from urllib.parse import urlparse


class NetworkSimulator:
    """Simula padrões de tráfego de rede típicos de RMM/RAT."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        self.connections: List[socket.socket] = []

    def create_tcp_connection(self, host: str, port: int, timeout: int = 5) -> bool:
        """
        Cria uma conexão TCP (sem enviar dados).
        
        Args:
            host: Host/IP de destino
            port: Porta de destino
            timeout: Timeout em segundos
            
        Returns:
            bool: True se conexão bem-sucedida
        """
        try:
            self.logger.debug(f"[*] Tentando conexão TCP para {host}:{port}")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((host, port))
            self.connections.append(sock)
            self.logger.info(f"[+] Conexão TCP estabelecida: {host}:{port}")
            return True
        except Exception as e:
            self.logger.debug(f"[X] Conexão TCP falhou {host}:{port}: {str(e)}")
            return False
        finally:
            try:
                sock.close()
            except:
                pass

    def create_udp_connection(self, host: str, port: int, data: bytes = b"") -> bool:
        """
        Cria/envia dados em conexão UDP.
        
        Args:
            host: Host/IP de destino
            port: Porta de destino
            data: Dados a enviar (opcional)
            
        Returns:
            bool: True se bem-sucedido
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(2)
            if not data:
                data = b"\x00" * random.randint(10, 100)
            sock.sendto(data, (host, port))
            self.logger.info(f"Pacote UDP enviado para {host}:{port}")
            sock.close()
            return True
        except Exception as e:
            self.logger.debug(f"UDP falhou {host}:{port}: {str(e)}")
            return False

    def simulate_dns_lookup(self, domain: str) -> bool:
        """
        Simula resolver DNS (lookup de domínio).
        
        Args:
            domain: Domínio a resolver
            
        Returns:
            bool: True se resolução bem-sucedida
        """
        try:
            ip = socket.gethostbyname(domain)
            self.logger.info(f"DNS resolvido: {domain} -> {ip}")
            return True
        except Exception as e:
            self.logger.debug(f"DNS lookup falhou para {domain}: {str(e)}")
            return False

    def simulate_http_request(self, url: str, timeout: int = 5) -> bool:
        """
        Simula uma requisição HTTP GET.
        
        Args:
            url: URL de destino
            timeout: Timeout em segundos
            
        Returns:
            bool: True se requisição bem-sucedida
        """
        try:
            import requests
            response = requests.get(url, timeout=timeout, allow_redirects=False)
            self.logger.info(f"HTTP GET: {url} - Status: {response.status_code}")
            return True
        except Exception as e:
            self.logger.debug(f"HTTP request falhou: {url} - {str(e)}")
            return False

    def simulate_https_request(self, url: str, timeout: int = 5) -> bool:
        """
        Simula uma requisição HTTPS GET.
        
        Args:
            url: URL HTTPS de destino
            timeout: Timeout em segundos
            
        Returns:
            bool: True se requisição bem-sucedida
        """
        try:
            import requests
            response = requests.get(url, timeout=timeout, verify=False, allow_redirects=False)
            self.logger.info(f"HTTPS GET: {url} - Status: {response.status_code}")
            return True
        except Exception as e:
            self.logger.debug(f"HTTPS request falhou: {url} - {str(e)}")
            return False

    def simulate_periodic_connections(
        self,
        hosts: List[Tuple[str, int]],
        interval: int = 30,
        duration: int = 60,
        connection_type: str = "tcp"
    ) -> int:
        """
        Simula conexões periódicas a uma lista de hosts.
        
        Args:
            hosts: Lista de tuplas (host, port)
            interval: Intervalo entre conexões em segundos
            duration: Duração total da simulação em segundos
            connection_type: 'tcp' ou 'udp'
            
        Returns:
            int: Número de conexões bem-sucedidas
        """
        import time
        self.is_running = True
        successful = 0
        start_time = time.time()

        self.logger.info(f"Iniciando conexões periódicas ({connection_type.upper()}) - "
                        f"{len(hosts)} hosts, intervalo {interval}s, duração {duration}s")

        while self.is_running:
            elapsed = time.time() - start_time
            if elapsed >= duration:
                break
                
            for host, port in hosts:
                elapsed = time.time() - start_time
                if not self.is_running or elapsed >= duration:
                    break

                if connection_type.lower() == "tcp":
                    if self.create_tcp_connection(host, port):
                        successful += 1
                elif connection_type.lower() == "udp":
                    if self.create_udp_connection(host, port):
                        successful += 1

            # Aguarda até o próximo intervalo
            elapsed = time.time() - start_time
            time_to_sleep = interval - (elapsed % interval)
            if time_to_sleep > 0 and elapsed < duration:
                time.sleep(min(time_to_sleep, 1))  # Sleep máximo 1s por vez para responsividade

        self.is_running = False
        self.logger.info(f"Conexões periódicas concluídas: {successful} bem-sucedidas")
        return successful

    def close_all_connections(self):
        """Fecha todas as conexões abertas."""
        for sock in self.connections:
            try:
                sock.close()
            except:
                pass
        self.connections.clear()
        self.logger.debug("Todas as conexões fechadas")

    def stop(self):
        """Para a simulação em andamento."""
        self.is_running = False
        self.close_all_connections()
