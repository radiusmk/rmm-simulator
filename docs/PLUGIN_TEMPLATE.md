# Guia para Criar Novos Plugins

Este documento descreve como criar um novo plugin para o RMM/RAT Blueteam Simulation Toolkit.

## Estrutura Básica

Todo plugin deve herdar da classe `PluginBase` e implementar os métodos abstratos obrigatórios.

### Template Mínimo

```python
"""
Plugin [NomeDaTool] - Simula comportamento de [NomeDaTool]
"""

from typing import Dict, Any
from core.plugin_base import PluginBase
from utils.network import NetworkSimulator
from utils.process import ProcessSimulator
from utils.registry import RegistrySimulator
from utils.system import SystemInfo
import time


class NometoolPlugin(PluginBase):
    """Simula comportamentos de [NomeDaTool] ([rmm/rat])."""

    def __init__(self):
        super().__init__()
        self.network = NetworkSimulator()
        self.process = ProcessSimulator()
        self.registry = RegistrySimulator()
        self.system = SystemInfo()
        self.config = {}

    def get_metadata(self) -> Dict[str, Any]:
        """Retorna metadados do plugin."""
        return {
            'name': 'Nome da Tool',
            'version': '1.0.0',
            'description': 'Descrição da simulação',
            'type': 'rmm',  # ou 'rat'
            'author': 'Seu Nome',
            'behaviors': [
                'Comportamento 1',
                'Comportamento 2',
                'Comportamento 3'
            ]
        }

    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """Inicializa o plugin."""
        try:
            self.config = config or {}
            self.log_info("Plugin inicializado")
            return True
        except Exception as e:
            self.log_error(f"Erro na inicialização: {str(e)}")
            return False

    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        """Executa a simulação."""
        try:
            self.log_info(f"Iniciando simulação por {duration}s")
            
            # Sua lógica de simulação aqui
            
            self.log_info("Simulação concluída")
            return True
        except Exception as e:
            self.log_error(f"Erro na execução: {str(e)}")
            return False

    def cleanup(self) -> bool:
        """Limpa recursos."""
        try:
            self.network.stop()
            self.network.close_all_connections()
            self.process.cleanup_spawned_processes()
            self.log_info("Limpeza concluída")
            return True
        except Exception as e:
            self.log_error(f"Erro na limpeza: {str(e)}")
            return False
```

## Métodos Obrigatórios

### 1. `get_metadata()` → Dict[str, Any]

Retorna dicionário com informações do plugin:

```python
{
    'name': 'Nome exibido da ferramenta',
    'version': 'Versão da ferramenta simulada',
    'description': 'Descrição do que o plugin simula',
    'type': 'rmm' ou 'rat',
    'author': 'Seu nome/equipe',
    'behaviors': ['lista', 'de', 'comportamentos']
}
```

**Exemplo:**
```python
def get_metadata(self) -> Dict[str, Any]:
    return {
        'name': 'MyRemoteApp',
        'version': '5.2.1',
        'description': 'Simula RMM comercial com acesso remoto',
        'type': 'rmm',
        'author': 'Blueteam',
        'behaviors': [
            'Conexões TCP para cloud',
            'Enumeração de processos',
            'Modificação de registro',
            'Captura de tela'
        ]
    }
```

### 2. `initialize(config)` → bool

Inicializa o plugin. Retorna `True` se bem-sucedido.

```python
def initialize(self, config: Dict[str, Any] = None) -> bool:
    try:
        self.config = config or {}
        
        # Setup inicial
        self.hosts = self.config.get('hosts', ['example.com'])
        self.port = self.config.get('port', 443)
        
        self.log_info("Plugin inicializado com sucesso")
        return True
    except Exception as e:
        self.log_error(f"Erro ao inicializar: {str(e)}")
        return False
```

### 3. `execute(duration, *args, **kwargs)` → bool

Executa a simulação do comportamento. Retorna `True` se bem-sucedido.

**Parâmetros:**
- `duration` (int): Duração da simulação em segundos
- `*args, **kwargs`: Argumentos adicionais opcionais

**Dicas:**
- Use `self.log_info()`, `self.log_debug()`, `self.log_error()` para logging
- Respeite o parâmetro `duration`
- Simulate comportamentos reais da ferramenta

### 4. `cleanup()` → bool

Limpa recursos utilizados. Retorna `True` se bem-sucedido.

```python
def cleanup(self) -> bool:
    try:
        # Fechar conexões de rede
        self.network.stop()
        self.network.close_all_connections()
        
        # Encerrar processos criados
        self.process.cleanup_spawned_processes()
        
        # Opcional: limpar registry (CUIDADO: destrutivo)
        # self.registry.cleanup_registry()
        
        self.log_info("Limpeza concluída")
        return True
    except Exception as e:
        self.log_error(f"Erro na limpeza: {str(e)}")
        return False
```

## Métodos de Logging Disponíveis

```python
self.log_info(message)      # Informação
self.log_debug(message)     # Debug (apenas em -g)
self.log_warning(message)   # Aviso
self.log_error(message)     # Erro
```

## Utilitários Disponíveis

### NetworkSimulator (utils/network.py)

```python
# Conexões TCP
self.network.create_tcp_connection(host, port, timeout=5)

# Conexões UDP
self.network.create_udp_connection(host, port, data=b"")

# DNS lookup
self.network.simulate_dns_lookup(domain)

# HTTP/HTTPS
self.network.simulate_http_request(url, timeout=5)
self.network.simulate_https_request(url, timeout=5)

# Tráfego periódico
self.network.simulate_periodic_connections(
    hosts=[(host1, port1), (host2, port2)],
    interval=30,
    duration=60,
    connection_type="tcp"
)

# Parar simulação
self.network.stop()
self.network.close_all_connections()
```

### ProcessSimulator (utils/process.py)

```python
# Criar processo
pid = self.process.create_process(
    command="cmd.exe",
    args=["/c", "whoami"],
    show_window=False,
    priority="normal"
)

# Processo oculto
pid = self.process.create_hidden_process("powershell.exe", ["-NoProfile"])

# Injetar em processo
self.process.inject_thread(pid, dll_path=r"C:\path\to\dll.dll")

# Árvore de processos
pids = self.process.create_process_tree(
    root_command="cmd.exe",
    child_commands=["powershell -NoProfile"]
)

# Enumerar processos
processes = self.process.enumerate_processes(filter_name="svchost")
# Retorna: [(pid1, name1), (pid2, name2), ...]

# Informações do processo
info = self.process.get_process_info(pid)

# Terminar processo
self.process.kill_process(pid)

# Cleanup
self.process.cleanup_spawned_processes()
```

### RegistrySimulator (utils/registry.py)

```python
import winreg

# Criar chave
self.registry.create_registry_key(
    hive=winreg.HKEY_CURRENT_USER,
    path=r"Software\MyApp"
)

# Definir valor
self.registry.set_registry_value(
    hive=winreg.HKEY_CURRENT_USER,
    path=r"Software\MyApp",
    value_name="Setting",
    value_data="value",
    value_type=winreg.REG_SZ
)

# Ler valor
value = self.registry.get_registry_value(
    hive=winreg.HKEY_CURRENT_USER,
    path=r"Software\MyApp",
    value_name="Setting"
)

# Adicionar à inicialização automática
self.registry.add_to_startup("MyApp", "C:\\Program Files\\MyApp.exe")

# Adicionar ao RunOnce
self.registry.add_to_runonce("Update", "C:\\Temp\\update.exe")

# Criar shell extension
self.registry.create_shell_extension("MyExt")

# Modificar associação de arquivo
self.registry.modify_file_association(".txt", "notepad.exe")

# Enumerar chaves
subkeys = self.registry.enumerate_registry_key(
    hive=winreg.HKEY_CURRENT_USER,
    path=r"Software"
)

# Cleanup (CUIDADO: Destrutivo!)
self.registry.cleanup_registry()
```

### SystemInfo (utils/system.py)

```python
# Informações gerais
info = self.system.get_system_info()
# {'platform': 'Windows', 'hostname': '...', ...}

# Disco
disk = self.system.get_disk_info()
# {'total_gb': 500, 'used_gb': 250, 'free_gb': 250, ...}

# Memória
memory = self.system.get_memory_info()
# {'total_gb': 16, 'used_gb': 8, 'percent_used': 50, ...}

# Check admin
is_admin = self.system.is_admin()

# Variáveis de ambiente
env_vars = self.system.get_environment_variables()

# Diretórios
temp_dir = self.system.get_temp_directory()
appdata = self.system.get_appdata_directory()
localapp = self.system.get_localappdata_directory()
windir = self.system.get_windows_directory()

# Operações de arquivo
self.system.create_directory(r"C:\Temp\MyApp")
exists = self.system.file_exists(r"C:\file.txt")
self.system.delete_file(r"C:\file.txt")
self.system.write_file(r"C:\file.txt", "conteúdo")
self.system.copy_file(r"C:\source.txt", r"C:\dest.txt")

# Sleep
self.system.sleep(5)
```

## Convenção de Naming

O arquivo do plugin deve ter seu nome convertido em PascalCase para a classe:

| Arquivo | Classe | 
|---------|--------|
| `myapp.py` | `MyappPlugin` |
| `my_remote_tool.py` | `MyRemoteToolPlugin` |
| `x_tool_2000.py` | `XTool2000Plugin` |

## Exemplo Completo: Plugin Customizado

```python
"""
Plugin CustomTool - Simula ferramenta customizada
"""

import time
import random
from typing import Dict, Any
from core.plugin_base import PluginBase
from utils.network import NetworkSimulator
from utils.process import ProcessSimulator
from utils.registry import RegistrySimulator
import winreg


class CustomtoolPlugin(PluginBase):
    """Simula comportamento de CustomTool (RMM)."""

    def __init__(self):
        super().__init__()
        self.network = NetworkSimulator()
        self.process = ProcessSimulator()
        self.registry = RegistrySimulator()
        self.config = {}

    def get_metadata(self) -> Dict[str, Any]:
        return {
            'name': 'CustomTool Pro',
            'version': '2.1.0',
            'description': 'Simula ferramenta customizada de RMM',
            'type': 'rmm',
            'author': 'Seu Nome',
            'behaviors': [
                'Conexões HTTPS para servidor',
                'Criar processos auxiliares',
                'Modificar registro',
                'Enumerar arquivos'
            ]
        }

    def initialize(self, config: Dict[str, Any] = None) -> bool:
        try:
            self.config = config or {}
            self.c2_servers = self.config.get('servers', ['c2.example.com'])
            self.c2_port = self.config.get('port', 443)
            self.log_info(f"Inicializado com {len(self.c2_servers)} servidores C2")
            return True
        except Exception as e:
            self.log_error(f"Erro: {str(e)}")
            return False

    def execute(self, duration: int = 60, *args, **kwargs) -> bool:
        try:
            self.log_info(f"Iniciando CustomTool por {duration}s")
            
            # 1. Criar processo
            self.log_info("Criando processo auxiliar")
            self.process.create_hidden_process("svchost.exe", [])
            
            # 2. Modificar registro
            self.log_info("Adicionando à inicialização")
            self.registry.add_to_startup(
                "CustomTool",
                "C:\\Program Files\\CustomTool\\tool.exe"
            )
            
            # 3. DNS lookups
            self.log_info("Resolvendo nomes de domínio")
            for server in self.c2_servers:
                self.network.simulate_dns_lookup(server)
                time.sleep(1)
            
            # 4. Conexões HTTPS
            self.log_info("Conectando ao servidor")
            for server in self.c2_servers:
                self.network.simulate_https_request(
                    f"https://{server}/api/checkin",
                    timeout=5
                )
                time.sleep(2)
            
            # 5. Tráfego periódico
            self.log_info("Simulando tráfego periódico")
            hosts = [(s, self.c2_port) for s in self.c2_servers]
            self.network.simulate_periodic_connections(
                hosts=hosts,
                interval=15,
                duration=min(30, duration),
                connection_type="tcp"
            )
            
            self.log_info("Simulação concluída com sucesso")
            return True
            
        except Exception as e:
            self.log_error(f"Erro na execução: {str(e)}")
            return False

    def cleanup(self) -> bool:
        try:
            self.network.stop()
            self.network.close_all_connections()
            self.process.cleanup_spawned_processes()
            self.log_info("Limpeza concluída")
            return True
        except Exception as e:
            self.log_error(f"Erro na limpeza: {str(e)}")
            return False
```

## Instalação do Novo Plugin

1. Salvar arquivo em `plugins/seu_plugin.py`
2. Executar: `python main.py list` para verificar carregamento
3. Testar: `python main.py run -p seu_plugin -d 30`

## Checklist para Novo Plugin

- [ ] Classe herda de `PluginBase`
- [ ] Nome do arquivo em snake_case
- [ ] Nome da classe em PascalCase + "Plugin"
- [ ] Implementa todos os 4 métodos abstratos
- [ ] `get_metadata()` retorna dicionário válido
- [ ] `initialize()` retorna bool
- [ ] `execute()` respeita parâmetro `duration`
- [ ] `cleanup()` limpa recursos criados
- [ ] Usa `self.log_*()` para logging
- [ ] Imports estão corretos
- [ ] Testado localmente

## Dúvidas Frequentes

**P: Preciso suportar múltiplos sistemas operacionais?**  
R: Não. O framework é Windows-only, use livremente `winreg` e Windows APIs.

**P: Posso usar bibliotecas externas?**  
R: Sim! Adicione ao `requirements.txt` e documente no plugin.

**P: Como simular tráfego criptografado?**  
R: Crie conexões TCP/HTTPS normais. O tráfego real será criptografado automaticamente.

**P: Posso romper o sistema com um plugin?**  
R: Sim, especialmente com operações de registry. Teste em LAB e inclua confirmações.

**P: Como debugar?**  
R: Execute com `-g`: `python main.py run -p seu_plugin -d 30 -g`
