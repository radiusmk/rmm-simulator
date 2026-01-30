# Modo Verbose - RMM/RAT Blueteam Simulation Toolkit

## Visão Geral

O modo **verbose** ativa logs detalhados durante a execução dos plugins, mostrando cada ação que está sendo realizada. Isso é útil para:

- **Debugging**: Entender exatamente o que está acontecendo
- **Validação**: Verificar se os comportamentos simulados estão corretos
- **Auditoria**: Registrar todas as ações realizadas

## Como Usar

### Ativar Modo Verbose

Use a flag `-v` ou `--verbose` **antes** do subcomando:

```bash
python main.py -v run -p teamviewer -d 60
```

### Comparação: Normal vs Verbose

**Modo Normal** (sem flags):
```
Executando plugin: teamviewer
Duração: 5 segundos
[OK] Plugin teamviewer executado com sucesso
```

**Modo Verbose** (`-v`):
```
[SimulationFramework] Inicializando plugin: TeamViewer v15.x
[TeamviewerPlugin] Iniciando simulação TeamViewer por 5s
[+] Diretório criado/existe: C:\Users\...\TeamViewer
[+] Arquivo escrito: C:\Users\...\teamviewer.log
[+] Processo criado: cmd.exe (PID: 8388)
[+] Chave do registro criada: Software\Microsoft\...
[TeamviewerPlugin] Simulando tráfego de rede TeamViewer
[+] Conexão TCP estabelecida: router.teamviewer.com:443
[TeamviewerPlugin] Realizando DNS lookups
[+] DNS resolvido: router.teamviewer.com -> 34.141.162.59
```

## Símbolos de Log

Cada ação é marcada com um símbolo que indica o tipo:

| Símbolo | Significado | Exemplo |
|---------|-------------|---------|
| `[*]`   | Ação em andamento | `[*] Tentando conexão TCP para host.com:443` |
| `[+]`   | Ação bem-sucedida | `[+] Conexão TCP estabelecida: host.com:443` |
| `[!]`   | Aviso | `[!] Conexão foi lenta: 3.5s` |
| `[X]`   | Erro | `[X] Falha ao criar chave: Acesso negado` |

## Exemplos de Uso

### 1. Executar Plugin com Verbose

```bash
python main.py -v run -p teamviewer -d 10
```

Saída esperada:
- Mensagens de cada conexão realizada
- Criação de arquivos
- Criação de chaves de registro
- Enumeração de processos
- Etc.

### 2. Modo Debug (Extra Detalhado)

Para logs ainda mais detalhados, use `-g` ou `--debug`:

```bash
python main.py -g run -p anydesk -d 10
```

Inclui:
- Tentativas falhadas
- Detalhes de timeout
- Stack traces de erros
- Informações de depuração do Python

### 3. Combinar com Cleanup

```bash
python main.py -v cleanup show
python main.py -v cleanup run --dry-run
```

## Ações Monitoradas

Com verbose ativado, você verá logs para:

### Rede
- Conexões TCP/UDP tentadas e estabelecidas
- DNS lookups
- Requisições HTTP/HTTPS
- Timeouts

### Processos
- Criação de novos processos
- Definição de prioridade
- Enumeração de processos
- Injeção de threads

### Registro Windows
- Criação de chaves
- Definição de valores
- Leitura de valores
- Adição a startup/runonce

### Sistema de Arquivos
- Criação de diretórios
- Escrita de arquivos
- Exclusão de arquivos
- Permissões

### Cleanup
- Rastreamento de artifacts
- Confirmações do usuário
- Limpeza real vs simulada

## Logs Persistentes

Todos os logs (mesmo em modo normal) são salvos em:
```
C:\Users\[username]\RMM Blueteam\rmm_blueteam.log
```

Para ver histórico completo:
```bash
type rmm_blueteam.log | more
```

Ou em PowerShell:
```powershell
Get-Content rmm_blueteam.log -Tail 50
```

## Filtrando Output

Se o output for muito longo, você pode filtrar palavras-chave:

```bash
# Apenas erros
python main.py -v run -p teamviewer -d 10 2>&1 | findstr "\[X\]"

# Apenas sucessos
python main.py -v run -p teamviewer -d 10 2>&1 | findstr "\[+\]"

# Apenas ações de rede
python main.py -v run -p teamviewer -d 10 2>&1 | findstr "TCP\|UDP\|HTTP\|DNS"
```

## Troubleshooting

### Output Ilegível no PowerShell

Se os acentos/caracteres especiais não aparecerem corretamente:

```powershell
# Salvar output em arquivo UTF-8
python main.py -v run -p teamviewer -d 10 | Out-File -Encoding UTF8 output.log
```

### Muito Output

Use dry-run com verbose para teste rápido:

```bash
python main.py -v cleanup run --dry-run
```

## Performance

O modo verbose pode impactar levemente a performance devido ao logging extra. Para testes sensíveis a timing, considere:

1. Usar modo normal (sem `-v`)
2. Verificar logs posteriormentemente em `rmm_blueteam.log`

## Saída em Arquivo

Combine com redirecionamento de shell:

```bash
# PowerShell
python main.py -v run -p teamviewer -d 10 2>&1 | Out-File log.txt

# CMD
python main.py -v run -p teamviewer -d 10 > log.txt 2>&1
```

## Próximos Passos

- Use verbose para entender exatamente como cada plugin funciona
- Customize plugins adicionando mais `log_info()` e `log_debug()` calls
- Exporte logs para análise em ferramentas de SIEM/EDR
