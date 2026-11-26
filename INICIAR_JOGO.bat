@echo off
setlocal
cd /d "%~dp0"
title Operacao Captura - Inicializador

echo ==============================================
echo          OPERACAO CAPTURA - MODERNO 2D
echo ==============================================
echo.

set "PY_CMD="
where py >nul 2>&1
if not errorlevel 1 (
    py -3.13 --version >nul 2>&1 && set "PY_CMD=py -3.13"
    if not defined PY_CMD py -3.12 --version >nul 2>&1 && set "PY_CMD=py -3.12"
    if not defined PY_CMD py -3 --version >nul 2>&1 && set "PY_CMD=py -3"
)
if not defined PY_CMD (
    where python >nul 2>&1
    if not errorlevel 1 set "PY_CMD=python"
)
if not defined PY_CMD goto SEM_PYTHON

echo [1/3] Python encontrado.
%PY_CMD% -c "import pygame" >nul 2>&1
if errorlevel 1 goto INSTALAR_PYGAME

goto EXECUTAR

:INSTALAR_PYGAME
echo [2/3] Pygame nao encontrado. Instalando...
%PY_CMD% -m pip install pygame==2.6.1
if errorlevel 1 goto ERRO_PYGAME

goto EXECUTAR

:EXECUTAR
echo [3/3] Iniciando o jogo...
echo.
%PY_CMD% operacao_captura.py
if errorlevel 1 goto ERRO_JOGO
echo.
echo O jogo foi encerrado normalmente.
goto FIM

:SEM_PYTHON
echo ERRO: Python nao foi encontrado neste computador.
echo Instale Python 3.12 ou mais recente de 64 bits e marque a opcao para adicionar ao PATH.
goto FIM_ERRO

:ERRO_PYGAME
echo ERRO: nao foi possivel instalar o Pygame.
echo Confira sua conexao com a internet e tente novamente.
goto FIM_ERRO

:ERRO_JOGO
echo ERRO: o jogo encontrou um problema ao iniciar.
echo Copie ou fotografe a mensagem acima para suporte.
goto FIM_ERRO

:FIM_ERRO
echo.
echo ----- Diagnostico -----
if exist "%LocalAppData%\Programs\Python" dir /b "%LocalAppData%\Programs\Python"
echo -----------------------

:FIM
echo.
echo Pressione qualquer tecla para fechar esta janela.
pause >nul
endlocal
