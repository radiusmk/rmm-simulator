# INÍCIO RÁPIDO - RMM/RAT Blueteam Toolkit

## 🚀 Instalação Rápida (5 minutos)

### 1. Preparar Ambiente Python
```bash
cd "C:\Users\m_kil\RMM Blueteam"

# Criar ambiente virtual (recomendado)
python -m venv venv
venv\Scripts\activate
```

### 2. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 3. Verificar Instalação
```bash
python main.py list
```

Você deve ver:
```
╔═══════════════════════════════════════════════════════════════╗
║              RMM/RAT BLUETEAM SIMULATION TOOLKIT              ║
║                    Version 0.1.0 Beta                         ║
╚═══════════════════════════════════════════════════════════════╝

Carregando plugins...
✓ 7 plugin(s) carregado(s) com sucesso

[RMM - FERRAMENTAS LEGÍTIMAS]
  teamviewer      - TeamViewer v15.x
  anydesk         - AnyDesk v7.x
  ...
```

---

## 📋 Comandos Básicos

### Listar Plugins
```bash
python main.py list
```

### Executar 1 Plugin
```bash
# TeamViewer por 60 segundos
python main.py run -p teamviewer -d 60

# AnyDesk por 30 segundos
python main.py run -p anydesk -d 30

# Poison Ivy (RAT) por 45 segundos
python main.py run -p poison_ivy -d 45
```

### Executar Todos os RMM Legítimos
```bash
python main.py run-rmm -d 60
```

Executará: TeamViewer → AnyDesk → Splashtop → Netsupport → GetScreen

### Executar Todos os RAT
```bash
python main.py run-rat -d 60
```

Executará: Poison Ivy → njRAT

### Executar TUDO
```bash
python main.py run-all -d 60
```

Executa todos os 7 plugins com duração de 60s cada

### Modo Debug (Logs Detalhados)
```bash
# Mais informações
python main.py list -v

# Logs detalhados
python main.py run -p teamviewer -d 60 -g
```

---

## 📊 Estrutura do Projeto

```
RMM Blueteam/
├── main.py                 ← EXECUTÁVEL PRINCIPAL
├── requirements.txt        ← Dependências
├── .gitignore
│
├── core/                   ← Framework Central
│   ├── framework.py       (Engine de plugins)
│   ├── plugin_base.py     (Classe base)
│
├── plugins/               ← 7 PLUGINS PRONTOS
│   ├── teamviewer.py      (RMM - TeamViewer)
│   ├── anydesk.py         (RMM - AnyDesk)
│   ├── splashtop.py       (RMM - Splashtop)
│   ├── netsupport.py      (RMM - Netsupport)
│   ├── getscreen.py       (RMM - GetScreen)
│   ├── poison_ivy.py      (RAT - Poison Ivy)
│   └── njrat.py           (RAT - njRAT)
│
├── utils/                 ← UTILITÁRIOS
│   ├── network.py         (Simulação de rede)
│   ├── process.py         (Manipulação de processos)
│   ├── registry.py        (Registro Windows)
│   └── system.py          (Informações do sistema)
│
├── config/
│   └── plugin_template.yaml
│
└── docs/
    ├── README.md          (Documentação completa)
    └── PLUGIN_TEMPLATE.md (Guia para novos plugins)
```

---

## 🎯 Exemplos de Uso

### Teste Simples de Detecção
```bash
# 1. Iniciar monitoramento no seu EDR/SIEM
# 2. Executar um plugin
python main.py run -p teamviewer -d 60

# 3. Verificar alertas gerados no seu sistema de detecção
```

### Teste de RMM
```bash
# Simular comportamento de RMM legítimo
python main.py run-rmm -d 45
```

Vai gerar:
- Conexões TCP/UDP para servidores remotos
- Modificações no Registro Windows
- Processos auxiliares
- DNS lookups

### Teste de RAT
```bash
# Simular comportamento de RAT malicioso
python main.py run-rat -d 60
```

Vai gerar:
- Injeção de processos
- Conexões C2
- Modificações agressivas de Registry
- Dormência intermitente

### Teste Completo
```bash
# Executar tudoUma vez
python main.py run-all -d 30

# Com logs detalhados
python main.py run-all -d 30 -v
```

---

## 🔧 Configuração Avançada

Use arquivo YAML para customizar plugins:

```bash
python main.py run -p teamviewer -d 60 -c config.yaml
```

Exemplo `config.yaml`:
```yaml
teamviewer:
  hosts:
    - "secure.teamviewer.com:443"
    - "seu_servidor.com:443"
  connection_interval: 15
```

Veja [config/plugin_template.yaml](config/plugin_template.yaml) para todas as opções.

---

## ⚠️ Requisitos Importantes

- **Windows 7/8/10/11** (não funciona em Linux/Mac)
- **Python 3.8+**: `python --version`
- **Privilégios Admin** (para algumas funcionalidades de registry/processos)
- **Internet** (para conexões HTTP/HTTPS simuladas)

### Rodar com Privilégios Admin
```bash
# PowerShell como Admin
Start-Process powershell -Verb runAs
cd "c:\Users\m_kil\RMM Blueteam"
python main.py run -p teamviewer -d 60
```

---

## 📝 Criando Novo Plugin

Veja [docs/PLUGIN_TEMPLATE.md](docs/PLUGIN_TEMPLATE.md) para guia completo.

Resumo:
1. Criar `plugins/myapp.py`
2. Herdar de `PluginBase`
3. Implementar 4 métodos obrigatórios
4. Testar: `python main.py run -p myapp -d 30`

---

## 🐛 Troubleshooting

### "Nenhum plugin carregado"
```bash
# Verificar diretório plugins/
dir plugins

# Verificar erros detalhados
python main.py list -g
```

### "Erro de importação (psutil, requests, etc)"
```bash
pip install -r requirements.txt
```

### "Acesso negado"
```bash
# Rodar PowerShell como Administrator
# Depois executar python naquele contexto
```

### "Erro ao conectar em host"
```bash
# Verificar conectividade
ping 8.8.8.8

# Verificar firewall local
# Pode bloquear conexões de teste
```

### Ver logs detalhados
```bash
python main.py run -p teamviewer -d 60 -g
cat rmm_blueteam.log
```

---

## 📚 Documentação

- [README.md completo](docs/README.md) - Documentação detalhada
- [PLUGIN_TEMPLATE.md](docs/PLUGIN_TEMPLATE.md) - Criar novos plugins
- [plugin_template.yaml](config/plugin_template.yaml) - Opções de config

---

## ✅ Checklist de Primeiro Uso

- [ ] Python 3.8+ instalado
- [ ] Dependências instaladas: `pip install -r requirements.txt`
- [ ] Listar plugins: `python main.py list`
- [ ] Rodar um plugin: `python main.py run -p teamviewer -d 30`
- [ ] Verificar logs: `cat rmm_blueteam.log`
- [ ] Testar seu EDR/detecção
- [ ] Criar plugin customizado

---

## 🎓 Próximos Passos

1. **Explore plugins existentes** - Modifique e estude o código
2. **Crie novo plugin** - Customize para suas necessidades
3. **Integre com seu SIEM** - Capture eventos gerados
4. **Teste detecções** - Valide suas regras de alerta
5. **Documente resultados** - Registre comportamentos simulados

---

## 📞 Suporte

- Verificar logs: `rmm_blueteam.log`
- Debug mode: `python main.py <comando> -g`
- Revisar [docs/PLUGIN_TEMPLATE.md](docs/PLUGIN_TEMPLATE.md)

---

**Desenvolvido para equipes de Blueteam - Janeiro 2026**
