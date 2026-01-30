# RMM/RAT Blueteam Simulation Toolkit

Framework em Python para simular comportamentos e eventos de ferramentas RMM legítimas (TeamViewer, AnyDesk, Splashtop, Netsupport, GetScreen) e RAT maliciosos (Poison Ivy, njRAT) para teste de sistemas de detecção e bloqueio em ambientes Windows.

## Objetivo

Permitir que equipes de blueteam gerem eventos e tráfego de rede semelhante ao produzido por ferramentas de gerenciamento remoto legítimas e maliciosas, viabilizando testes realistas de:

- Sistemas de detecção e prevenção (IDS/IPS)
- Firewalls e proxy
- EDR (Endpoint Detection and Response)
- SIEM (Security Information and Event Management)
- Alertas customizados

## Características

✓ **Arquitetura Baseada em Plugins** - Facilita adição de novos RMM/RAT  
✓ **7 Plugins Iniciais** - 5 RMM legítimos + 2 RAT populares  
✓ **Simulação de Comportamentos Reais** - Tráfego de rede, processos, registro Windows  
✓ **CLI Intuitiva** - Comandos simples e poderosos  
✓ **Logging Detalhado** - Rastreamento completo de ações  
✓ **Cleanup Automático** - Rastreia e limpa artifacts criados  
✓ **Modular e Extensível** - Fácil criar novos plugins  

## Plugins Disponíveis

### RMM Legítimos
- **TeamViewer** - Conexões TCP para routers, DNS lookups, HTTP/HTTPS requests
- **AnyDesk** - Conexões UDP/TCP em porta 7070, enumeração de processos
- **Splashtop** - HTTPS em 443, árvore de processos, heartbeat
- **Netsupport** - Conexões TCP porta 9000/9001, criação de serviço
- **GetScreen** - HTTPS cloud, captura de tela simulada, compression

### RAT Maliciosos
- **Poison Ivy** - Injeção de DLL, processsos ofuscados, C2 em porta alternativa
- **njRAT** - Injeção em svchost, modificação startup, dormência variável

## Requisitos

- Python 3.8+
- Windows 7/8/10/11 (algumas funcionalidades requerem privilégios administrativos)
- Dependências: `psutil`, `requests`, `pyyaml`, `pywin32`, `colorama`

## Instalação

```bash
# 1. Clonar/copiar o repositório
cd "RMM Blueteam"

# 2. Criar ambiente virtual (recomendado)
python -m venv venv
venv\Scripts\activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Verificar instalação
python main.py list
```

## Uso

### Listar Plugins Disponíveis
```bash
python main.py list
```

### Executar Plugin Específico
```bash
# Executar TeamViewer por 60 segundos
python main.py run -p teamviewer -d 60

# Executar com configuração customizada
python main.py run -p anydesk -d 30 -c config.yaml
```

### Executar Todos os Plugins RMM
```bash
python main.py run-rmm -d 45
```

### Executar Todos os Plugins RAT
```bash
python main.py run-rat -d 60
```

### Executar Todos os Plugins
```bash
python main.py run-all -d 60
```

### Modo Verbose/Debug

Para ver cada ação sendo executada em detalhes:

```bash
# Modo verbose - mostra cada ação
python main.py -v run -p teamviewer -d 60

# Modo debug - logs muito detalhados
python main.py -g run -p teamviewer -d 60
```

Veja [VERBOSE.md](VERBOSE.md) para documentação completa.

### Cleanup de Artifacts
```bash
# Ver artifacts rastreados
python main.py cleanup show

# Limpar com confirmação
python main.py cleanup run

# Limpar automaticamente
python main.py cleanup run -y

# Simular limpeza (dry-run)
python main.py cleanup run --dry-run

# Resetar rastreamento
python main.py cleanup reset
```

## Estrutura do Projeto

```
RMM Blueteam/
├── core/
│   ├── plugin_base.py      # Classe base para plugins
│   ├── framework.py        # Engine principal do framework
│   └── __init__.py
├── plugins/
│   ├── teamviewer.py       # Plugin TeamViewer (RMM)
│   ├── anydesk.py          # Plugin AnyDesk (RMM)
│   ├── splashtop.py        # Plugin Splashtop (RMM)
│   ├── netsupport.py       # Plugin Netsupport (RMM)
│   ├── getscreen.py        # Plugin GetScreen (RMM)
│   ├── poison_ivy.py       # Plugin Poison Ivy (RAT)
│   ├── njrat.py            # Plugin njRAT (RAT)
│   └── __init__.py
├── utils/
│   ├── network.py          # Simulação de tráfego de rede
│   ├── process.py          # Manipulação de processos
│   ├── registry.py         # Operações no registro Windows
│   ├── system.py           # Informações do sistema
│   └── __init__.py
├── config/
│   └── plugin_template.yaml # Template de configuração
├── docs/
│   ├── README.md           # Este arquivo
│   └── PLUGIN_TEMPLATE.md  # Guia para criar novos plugins
├── main.py                 # CLI principal
├── requirements.txt        # Dependências Python
├── .gitignore
└── rmm_blueteam.log       # Arquivo de log (gerado)
```

## Criar um Novo Plugin

Veja [PLUGIN_TEMPLATE.md](docs/PLUGIN_TEMPLATE.md) para instruções detalhadas.

Resumidamente:

1. Criar novo arquivo em `plugins/my_tool.py`
2. Herdar de `PluginBase`
3. Implementar métodos abstratos:
   - `get_metadata()` - Retorna informações do plugin
   - `initialize(config)` - Inicializa recursos
   - `execute(duration)` - Executa simulação
   - `cleanup()` - Limpa recursos
4. Usar utilitários em `utils/` para simular comportamentos

## Limpeza de Artifacts

Todos os arquivos e chaves de registro criados durante simulações são automaticamente rastreados.

**Limpar artifacts criados:**
```bash
python main.py cleanup show      # Ver o que será limpo
python main.py cleanup run       # Limpar com confirmação
python main.py cleanup run -y    # Limpar automaticamente
```

Veja [CLEANUP.md](docs/CLEANUP.md) para documentação detalhada.

## Exemplos de Comportamentos Simuláveis

### Rede
- Conexões TCP/UDP
- DNS lookups
- Requisições HTTP/HTTPS
- Tráfego periódico

### Processos
- Criação de processos
- Injeção de threads
- Árvores de processos
- Enumeração de processos

### Registro Windows
- Criação de chaves
- Adição a Startup/RunOnce
- Shell extensions
- Associações de arquivo

### Sistema
- Leitura de informações de sistema
- Gerenciamento de arquivos
- Operações de disco

## Notas de Segurança

⚠️ **IMPORTANTE**: Este framework é destinado APENAS para teste em ambientes controlados e autorizados de blueteam. 

- Use em ambiente LAB isolado
- Solicite autorização antes de usar
- Desabilite internet durante testes
- Revise configurações de registry antes de executar
- Alguns plugins requerem privilégios administrativos

## Logs

Os logs de execução são salvos em `rmm_blueteam.log` com detalhes de:
- Plugins carregados
- Ações executadas
- Conexões realizadas
- Erros e avisos

## Contribuição

Para contribuir com novos plugins:

1. Crie arquivo em `plugins/seu_plugin.py`
2. Siga convenção de naming: arquivo `meuapp.py` → classe `MeuappPlugin`
3. Implemente todos os métodos abstratos
4. Adicione documentação clara
5. Teste em ambiente LAB

## Troubleshooting

### "Nenhum plugin carregado"
- Verificar diretório `plugins/`
- Verificar sintaxe dos arquivos Python
- Verificar logs em `rmm_blueteam.log`

### "Erro ao conectar em host"
- Verificar conectividade de rede
- Verificar firewall local
- Verificar nomes de domínio/IPs nos plugins

### "Acesso negado" (registry/processos)
- Executar CMD como Administrador
- Rodar `python main.py` com privilégios elevados

### ImportError de módulos
- Verificar instalação de dependências: `pip install -r requirements.txt`
- Verificar versão Python: `python --version` (mínimo 3.8)

## Licença

Projeto de código aberto para fins educacionais de segurança.

## Autor

Desenvolvido para Equipes de Blueteam - Janeiro 2026
