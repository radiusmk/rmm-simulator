# Cleanup de Artifacts - Documentação

## Visão Geral

O RMM/RAT Blueteam Toolkit possui um sistema de **cleanup automático** que rastreia e gerencia a limpeza de artifacts (arquivos e chaves de registro) criados durante as simulações.

---

## 🎯 Como Funciona

### 1. Rastreamento Automático

Todos os artifacts criados pelos plugins são automaticamente rastreados:

- **Arquivos** criados via `system.write_file()`
- **Diretórios** criados via `system.create_directory()`
- **Chaves de Registro** criadas via `registry.create_registry_key()`

### 2. Opções de Limpeza

- **Manual**: Executar `cleanup run` quando desejar
- **Interativa**: Sistema pede confirmação antes de deletar
- **Automática**: Plugins podem disparar limpeza automática
- **Simulada**: Modo `--dry-run` para testar sem deletar

---

## 📋 Comandos Disponíveis

### Ver Artifacts Rastreados

```bash
# Listar tudo que será limpo
python main.py cleanup show

# Saída:
# ════════════════════════════════════════════════════════════════════════════════
# ARTIFACTS RASTREADOS PARA CLEANUP
# ════════════════════════════════════════════════════════════════════════════════
#
# 📄 ARQUIVOS (3):
#   C:\Temp\test1.txt
#   C:\Temp\test2.log
#   ...
#
# 📁 DIRETÓRIOS (1):
#   C:\Temp\MyApp
#
# 🔑 CHAVES DE REGISTRO (2):
#   HKEY_CURRENT_USER\Software\MyApp
#   HKEY_CURRENT_USER\Software\MyApp\Settings
```

### Limpar Interativamente

```bash
# Pede confirmação antes de deletar
python main.py cleanup run

# Saída:
# 📄 Arquivos a serem deletados (3):
#   • C:\Temp\test1.txt
#   • C:\Temp\test2.log
#   ...
#
# 🔑 Chaves de registro a serem deletadas (2):
#   • HKEY_CURRENT_USER\Software\MyApp
#   • HKEY_CURRENT_USER\Software\MyApp\Settings
#
# Deseja deletar 3 arquivo(s)? [s/N]: s
# Deseja deletar 1 diretório(s)? [s/N]: s
# Deseja deletar 2 chave(s) de registro? [s/N]: s
```

### Limpar Sem Confirmação

```bash
# Limpa automaticamente sem perguntar
python main.py cleanup run -y
```

### Testar Limpeza (Dry-Run)

```bash
# Simula limpeza sem deletar nada
python main.py cleanup run --dry-run

# Saída:
# [DRY-RUN] Seria deletado: C:\Temp\test1.txt
# [DRY-RUN] Seria deletada: HKEY_CURRENT_USER\Software\MyApp
# ...
```

### Resetar Rastreamento

```bash
# Limpa a lista de artifacts (sem deletar arquivos reais)
python main.py cleanup reset
```

---

## 🔧 Integração em Plugins

### Rastreamento Automático

Por padrão, artifacts são rastreados automaticamente:

```python
# Arquivo é automaticamente rastreado
self.system.write_file("C:\\Temp\\test.txt", "conteúdo")

# Diretório é automaticamente rastreado
self.system.create_directory("C:\\Temp\\MyApp")

# Chave de registro é automaticamente rastreada
self.registry.create_registry_key(
    winreg.HKEY_CURRENT_USER,
    r"Software\MyApp"
)
```

### Desabilitar Rastreamento

Se você não quer que um artifact seja rastreado:

```python
# Arquivo sem rastreamento
self.system.write_file("C:\\Temp\\test.txt", "conteúdo", track_cleanup=False)

# Diretório sem rastreamento
self.system.create_directory("C:\\Temp\\MyApp", track_cleanup=False)

# Chave de registro sem rastreamento
self.registry.create_registry_key(
    winreg.HKEY_CURRENT_USER,
    r"Software\MyApp",
    track_cleanup=False
)
```

### Acesso Manual ao Cleanup Manager

```python
from utils.cleanup import get_cleanup_manager

cleanup_manager = get_cleanup_manager()

# Rastrear arquivo manualmente
cleanup_manager.track_file_created("C:\\Temp\\manual.txt")

# Rastrear diretório
cleanup_manager.track_directory_created("C:\\Temp\\manual_dir")

# Rastrear chave de registro
cleanup_manager.track_registry_key_created(
    winreg.HKEY_CURRENT_USER,
    r"Software\Manual"
)

# Ver estatísticas
stats = cleanup_manager.get_stats()
print(f"Arquivos: {stats['files']}")
print(f"Diretórios: {stats['directories']}")
print(f"Chaves: {stats['registry_keys']}")
```

---

## 📊 Exemplo de Uso Completo

### Executar Plugin e Limpar

```bash
# 1. Executar plugin
python main.py run -p teamviewer -d 60

# 2. Ver o que foi criado
python main.py cleanup show

# 3. Limpar interativamente
python main.py cleanup run

# 4. Confirmar limpeza (quando perguntado)
Deseja deletar 5 arquivo(s)? [s/N]: s
Deseja deletar 2 diretório(s)? [s/N]: s
Deseja deletar 3 chave(s) de registro? [s/N]: s

# 5. Resultado
# ════════════════════════════════════════════════════════════════════════════════
# SUMÁRIO DE CLEANUP
# ════════════════════════════════════════════════════════════════════════════════
#
# 📄 Arquivos:        5 deletados, 0 erros, 0 pulados
# 📁 Diretórios:      2 deletados, 0 erros, 0 pulados
# 🔑 Registry:        3 deletados, 0 erros, 0 pulados
#
# Total: 10 deletados, 0 erros, 0 pulados
```

---

## ⚠️ Casos de Erro

### Arquivo Protegido

```
✗ Permissão negada ao deletar: C:\Windows\System32\test.txt
```

**Solução**: Executar como Administrador ou não rastrear arquivos protegidos

### Diretório Não Vazio

```
Diretório não vazio: C:\Temp\MyApp
```

**Solução**: Cleanup automático apenas deleta diretórios vazios

### Chave de Registro Não Existe

```
Chave não existe: HKEY_CURRENT_USER\Software\DeletedApp
```

**Solução**: Continua limpeza normalmente (é seguro)

---

## 🛡️ Boas Práticas

### 1. Sempre Revisar Antes de Deletar

```bash
# Sempre execute cleanup show antes
python main.py cleanup show

# Depois confirme o que será deletado
python main.py cleanup run
```

### 2. Use Dry-Run em Produção

```bash
# Teste primeiro
python main.py cleanup run --dry-run

# Se tudo OK, execute de verdade
python main.py cleanup run -y
```

### 3. Diretórios Críticos

Nunca rastreie ou delete:
- `C:\Windows\*`
- `C:\Program Files\*`
- `C:\Program Files (x86)\*`
- Diretórios do sistema

Use `track_cleanup=False` se necessário criar arquivos lá:

```python
self.system.write_file("C:\\Program Files\\MyApp\\config.ini", data, track_cleanup=False)
```

### 4. Limpeza Regular

```bash
# Após cada teste
python main.py cleanup run -y

# Ou manualmente se houver erros
python main.py cleanup reset
```

---

## 📈 Estatísticas e Monitoramento

### Obter Estatísticas

```bash
# Via CLI (não implementado ainda, use show)
python main.py cleanup show
```

### Via Código Python

```python
from utils.cleanup import get_cleanup_manager

cm = get_cleanup_manager()
stats = cm.get_stats()

print(f"Artifacts rastreados:")
print(f"  - Arquivos: {stats['files']}")
print(f"  - Diretórios: {stats['directories']}")
print(f"  - Chaves Registry: {stats['registry_keys']}")
```

---

## 🔐 Segurança

### Proteções Implementadas

✓ **Confirmação Obrigatória** - Pede confirmação antes de deletar (exceto com `-y`)  
✓ **Dry-Run Mode** - Simula limpeza sem deletar nada  
✓ **Error Handling** - Erros não param a limpeza completa  
✓ **Logging** - Todos os artifacts e ações são logados  
✓ **Rastreamento Granular** - Apenas o que foi criado é deletado  

### Não Há Risco De

✗ Deletar arquivos importantes (apenas rastreados)  
✗ Limpar sistema operacional  
✗ Danificar registry crítico  

---

## 📝 Notas Importantes

### Ordem de Limpeza

1. Arquivos primeiro
2. Diretórios vazios depois
3. Chaves de registro por último

Isso evita problemas com dependências.

### Limpeza Reversa de Registry

Chaves são deletadas em ordem reversa da criação para garantir que chaves filhas sejam deletadas antes das pai.

### Tracking Automático

Por padrão, `track_cleanup=True` em:
- `system.write_file()`
- `system.create_directory()`
- `registry.create_registry_key()`

---

## 🚀 Próximos Passos

1. **Use cleanup show** para ver artifacts antes de deletar
2. **Teste com --dry-run** para validar
3. **Execute cleanup run** quando estiver confiante
4. **Monitore logs** em `rmm_blueteam.log`

---

## ❓ FAQ

**P: O cleanup deleta arquivos de configuração importantes?**  
R: Não, apenas arquivos rastreados durante simulação.

**P: Posso executar cleanup enquanto um plugin está rodando?**  
R: Não, finalize o plugin primeiro.

**P: Preciso limpar manualmente depois?**  
R: Não, cleanup automático cuida disso. Use `cleanup show` para verificar.

**P: Pode danificar o Windows?**  
R: Não, apenas artifacts rastreados são deletados.

**P: Como saber se limpeza funcionou?**  
R: Use `cleanup show` novamente, deve estar vazio.

---

**Desenvolvido para Equipes de Blueteam - Janeiro 2026**
