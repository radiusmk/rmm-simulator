@echo off
REM Script de demonstração do RMM/RAT Blueteam Toolkit
REM Execute este arquivo como Administrador para melhores resultados

setlocal enabledelayedexpansion

echo.
echo ================================================================================
echo     RMM/RAT BLUETEAM SIMULATION TOOLKIT - Script de Demonstracao
echo ================================================================================
echo.

REM Verificar se está no diretório correto
if not exist "main.py" (
    echo ERRO: main.py nao encontrado no diretorio atual
    echo Certifique-se de executar este script no diretorio raiz do projeto
    pause
    exit /b 1
)

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao esta instalado ou nao esta no PATH
    echo Instale Python 3.8+ de https://www.python.org
    pause
    exit /b 1
)

REM Verificar ambiente virtual
if not exist "venv\Scripts\activate.bat" (
    echo Criando ambiente virtual...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Instalando dependencias...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

echo.
echo === MENU DE OPCOES ===
echo 1. Listar plugins disponiveis
echo 2. Executar todos os RMM Legitimos (45 segundos)
echo 3. Executar todos os RAT Maliciosos (45 segundos)
echo 4. Executar TeamViewer (60 segundos)
echo 5. Executar Poison Ivy (60 segundos)
echo 6. Executar TODOS os plugins (30 segundos cada)
echo 7. Modo debug - Listar com logs detalhados
echo 8. Sair
echo.

set /p choice="Escolha uma opcao (1-8): "

if "%choice%"=="1" (
    echo.
    python main.py list
    pause
    goto :menu
)

if "%choice%"=="2" (
    echo.
    echo [*] Simulando RMM Legitimos por 45 segundos...
    echo [*] Monitore seu SIEM/EDR durante a execucao
    echo.
    python main.py run-rmm -d 45
    pause
    goto :menu
)

if "%choice%"=="3" (
    echo.
    echo [*] Simulando RAT Maliciosos por 45 segundos...
    echo [*] Monitore seu SIEM/EDR durante a execucao
    echo.
    python main.py run-rat -d 45
    pause
    goto :menu
)

if "%choice%"=="4" (
    echo.
    echo [*] Simulando TeamViewer por 60 segundos...
    echo [*] Comportamento esperado:
    echo     - Conexoes TCP para servidores de TeamViewer
    echo     - Modificacoes no Registro Windows
    echo     - Processos auxiliares
    echo.
    python main.py run -p teamviewer -d 60
    pause
    goto :menu
)

if "%choice%"=="5" (
    echo.
    echo [!] AVISO: Simulando RAT por 60 segundos
    echo [!] Comportamento esperado (malicioso):
    echo     - Injecao em processos legitimos
    echo     - Conexoes C2 em portas alternativas
    echo     - Modificacoes agressivas de Registry
    echo.
    python main.py run -p poison_ivy -d 60
    pause
    goto :menu
)

if "%choice%"=="6" (
    echo.
    echo [*] Executando TODOS os 7 plugins (30s cada)
    echo [*] Duracao total: aproximadamente 3-4 minutos
    echo [*] Monitore seu SIEM/EDR durante toda a execucao
    echo.
    python main.py run-all -d 30
    pause
    goto :menu
)

if "%choice%"=="7" (
    echo.
    echo [DEBUG] Listando plugins com logs detalhados...
    echo.
    python main.py list -v -g
    pause
    goto :menu
)

if "%choice%"=="8" (
    echo Encerrando...
    exit /b 0
)

echo Opcao invalida
pause
goto :menu

:menu
cls
goto :menu
