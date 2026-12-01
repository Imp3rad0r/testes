@echo off
cd /d "%~dp0"
title Bot de Ritmo - TPM v7.2
set "PY="
where py >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  where python >nul 2>&1
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto sempython

:menu
cls
echo ==============================================
echo     BOT DE RITMO + CONTADOR DE TPM
echo ==============================================
echo.
echo   1 - Instalar bibliotecas (so na 1a vez)
echo   2 - Calibrar (gera calibracao.png para conferir)
echo   3 - Teste SECO (le a tela e conta, SEM apertar teclas)
echo   4 - RODAR o bot
echo   5 - Criar o BotRitmo.exe (opcional)
echo   6 - RODAR com GRAVACAO de diagnostico (se o problema continuar)
echo   0 - Sair
echo.
choice /c 1234560 /n /m "Escolha uma opcao: "
if errorlevel 7 exit /b
if errorlevel 6 goto diag
if errorlevel 5 goto exe
if errorlevel 4 goto rodar
if errorlevel 3 goto seco
if errorlevel 2 goto calibrar
if errorlevel 1 goto instalar
goto menu

:instalar
%PY% -m pip install --upgrade pip
%PY% -m pip install mss numpy pillow pynput
if errorlevel 1 goto erro
echo.
echo Pronto! Bibliotecas instaladas.
pause
goto menu

:calibrar
%PY% bot_ritmo.py --calibrar
echo.
if exist calibracao.png start "" calibracao.png
pause
goto menu

:seco
%PY% bot_ritmo.py --seco
goto menu

:rodar
%PY% bot_ritmo.py
goto menu

:diag
%PY% bot_ritmo.py --diag
goto menu

:exe
%PY% -m pip install --upgrade pip
%PY% -m pip install mss numpy pillow pynput pyinstaller
if errorlevel 1 goto erro
%PY% -m PyInstaller --noconfirm --onefile --console --name BotRitmo --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 bot_ritmo.py
if errorlevel 1 goto erro
copy /y "dist\BotRitmo.exe" "BotRitmo.exe" >nul
echo.
echo PRONTO! O arquivo BotRitmo.exe foi criado nesta pasta.
echo Se o antivirus reclamar, veja o LEIA-ME.txt.
pause
goto menu

:erro
echo.
echo [ERRO] Algo deu errado. Confira a internet e tente de novo.
pause
goto menu

:sempython
cls
echo [ERRO] Python nao encontrado neste computador.
echo.
echo 1. Baixe em https://www.python.org/downloads/
echo 2. Na primeira tela do instalador, MARQUE "Add python.exe to PATH"
echo 3. Depois de instalar, abra este arquivo de novo.
echo.
pause
exit /b 1
