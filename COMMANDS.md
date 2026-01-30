# 📋 REFERÊNCIA RÁPIDA DE COMANDOS

## Setup Inicial

```bash
# Entrar no diretório
cd "C:\Users\m_kil\RMM Blueteam"

# Criar ambiente virtual
python -m venv venv

# Ativar ambiente
venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

---

## Comandos Principais

### Listar Plugins
```bash
python main.py list
python main.py list -v          # Verbose (mais info)
python main.py list -g          # Debug mode
python main.py list -v -g       # Verbose + Debug
```

### Executar Plugins Individual

```bash
# Formato básico
python main.py run -p PLUGIN -d DURACAO

# Exemplos
python main.py run -p teamviewer -d 60       # TeamViewer 60s
python main.py run -p anydesk -d 30          # AnyDesk 30s
python main.py run -p poison_ivy -d 45       # Poison Ivy 45s
python main.py run -p njrat -d 60            # njRAT 60s

# Com config YAML
python main.py run -p teamviewer -d 60 -c config.yaml

# Debug mode
python main.py run -p teamviewer -d 60 -g
```

### Executar por Categoria

```bash
# Todos os RMM (legítimos)
python main.py run-rmm -d 60
python main.py run-rmm -d 30
python main.py run-rmm -d 45

# Todos os RAT (maliciosos)
python main.py run-rat -d 60
python main.py run-rat -d 30
python main.py run-rat -d 45

# TODOS os plugins
python main.py run-all -d 60
python main.py run-all -d 30
python main.py run-all -d 45
```

## Cleanup de Artifacts

```bash
# Ver artifacts rastreados
python main.py cleanup show

# Limpar com confirmação interativa
python main.py cleanup run

# Limpar sem pedir confirmação
python main.py cleanup run -y

# Testar limpeza (simulado)
python main.py cleanup run --dry-run

# Resetar rastreamento
python main.py cleanup reset
```

---

## Plugins Disponíveis

### Para Usar em `run -p PLUGIN`

**RMM Legítimos:**
- `teamviewer` - TeamViewer
- `anydesk` - AnyDesk
- `splashtop` - Splashtop
- `netsupport` - Netsupport Manager
- `getscreen` - GetScreen

**RAT Maliciosos:**
- `poison_ivy` - Poison Ivy RAT
- `njrat` - njRAT

## Cleanup

### Subcomandos

```bash
python main.py cleanup show              # Listar artifacts
python main.py cleanup run               # Limpar com confirmação
python main.py cleanup run -y            # Limpar sem confirmar
python main.py cleanup run --dry-run     # Simular limpeza
python main.py cleanup reset             # Resetar rastreamento
```

---

## Exemplos de Uso

### Teste Rápido (5 minutos)
```bash
python main.py run -p teamviewer -d 30
```

### Teste de RMM (10 minutos)
```bash
python main.py run-rmm -d 60
```

### Teste de RAT (10 minutos)
```bash
python main.py run-rat -d 60
```

### Teste Completo (30 minutos)
```bash
python main.py run-all -d 60
```

### Teste com Logs Detalhados
```bash
python main.py run -p teamviewer -d 60 -v -g
```

---

## Demo Script

```bash
# Interface gráfica tipo menu
demo.bat

# Coloca you com opções interativas:
# 1. Listar plugins
# 2. RMM (45s)
# 3. RAT (45s)
# 4. TeamViewer (60s)
# 5. Poison Ivy (60s)
# 6. Todos os 7 plugins (30s cada)
# 7. Debug mode
# 8. Sair
```

---

## Configuração (YAML)

### Criar arquivo `config.yaml`

```yaml
# Config geral
general:
  verbose: true

# Para TeamViewer
teamviewer:
  hosts:
    - "seu_servidor.com:443"
  connection_interval: 15

# Para AnyDesk
anydesk:
  hosts:
    - "seu_relayer.com:7070"
```

### Usar config
```bash
python main.py run -p teamviewer -d 60 -c config.yaml
```

---

## Solução de Problemas

### "Nenhum plugin carregado"
```bash
# Verificar diretório
dir plugins

# Ver erros detalhados
python main.py list -g
```

### Erro de importação
```bash
# Reinstalar dependências
pip install --upgrade -r requirements.txt
```

### Acesso negado
```bash
# Rodar PowerShell como Admin
# Depois executar comandos

# Ou rodar diretamente como Admin
powershell -Command "Start-Process cmd -Verb runAs"
```

### Conexão rejeitada
```bash
# Verificar firewall
# Pode estar bloqueando conexões de teste

# Verificar connectivity
ping 8.8.8.8
```

### Ver logs
```bash
# Arquivo de log
type rmm_blueteam.log

# Ou último teste
python main.py run -p teamviewer -d 30 -g
```

---

## Variáveis de Ambiente

### PATH Python
```bash
echo %PATH%
```

### Versão Python
```bash
python --version
```

### Ativar venv
```bash
venv\Scripts\activate
```

### Desativar venv
```bash
deactivate
```

---

## Atalhos

### PowerShell (Recomendado)
```powershell
cd "C:\Users\m_kil\RMM Blueteam"
.\venv\Scripts\Activate.ps1
python main.py list
```

### CMD (Windows tradicional)
```cmd
cd "C:\Users\m_kil\RMM Blueteam"
venv\Scripts\activate.bat
python main.py list
```

---

## Durações Recomendadas

| Caso de Uso | Duração | Comando |
|-----------|----------|---------|
| Quick test | 30s | `python main.py run -p teamviewer -d 30` |
| Full plugin | 60s | `python main.py run -p teamviewer -d 60` |
| Category | 45s | `python main.py run-rmm -d 45` |
| Full test | 30s/plugin | `python main.py run-all -d 30` |
| Debug | 60s | `python main.py run -p teamviewer -d 60 -g` |

---

## Flags de Comando

```
-p, --plugin      Plugin específico
-d, --duration    Duração em segundos (padrão: 60)
-c, --config      Arquivo de config YAML
-v, --verbose     Logs detalhados
-g, --debug       Modo debug (mais verbose ainda)
```

---

## Exemplos Avançados

### Teste TeamViewer com Config
```bash
python main.py run -p teamviewer -d 60 -c config.yaml -v
```

### Teste RAT em Debug
```bash
python main.py run -p poison_ivy -d 45 -g
```

### RMM com Logs Detalhados
```bash
python main.py run-rmm -d 60 -v -g
```

### Teste Rápido de Detecção
```bash
# Listar
python main.py list

# Executar TeamViewer
python main.py run -p teamviewer -d 60

# Verificar logs
type rmm_blueteam.log
```

---

## Checklist de Execução

- [ ] Ativar ambiente virtual (`venv\Scripts\activate`)
- [ ] Instalar dependências (`pip install -r requirements.txt`)
- [ ] Listar plugins (`python main.py list`)
- [ ] Iniciar monitoramento (SIEM/EDR)
- [ ] Executar plugin (`python main.py run -p ...`)
- [ ] Verificar alertas gerados
- [ ] Revisar logs (`rmm_blueteam.log`)
- [ ] Documentar resultados

---

## Saída Esperada

### Listar plugins
```
╔════════════════════════════════════════════════════════════╗
║     RMM/RAT BLUETEAM SIMULATION TOOLKIT - v0.1.0          ║
╚════════════════════════════════════════════════════════════╝

Carregando plugins...
✓ 7 plugin(s) carregado(s) com sucesso

[RMM - FERRAMENTAS LEGÍTIMAS]
  teamviewer      - TeamViewer v15.x
  anydesk         - AnyDesk v7.x
  ...

Total: 7 plugins carregados
```

### Executar plugin
```
Executando plugin: teamviewer
Duração: 60 segundos

✓ Plugin teamviewer executado com sucesso
```

---

## Help/Ajuda

```bash
# Help geral
python main.py -h
python main.py --help

# Help por comando
python main.py run -h
python main.py run-rmm -h
python main.py run-rat -h
```

---

**Last Updated**: Janeiro 30, 2026  
**Framework Version**: 0.1.0 Beta
