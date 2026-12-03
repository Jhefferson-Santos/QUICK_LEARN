@echo off
setlocal EnableExtensions DisableDelayedExpansion

pushd "%~dp0" || (
    echo Erro: nao foi possivel acessar a pasta do Quick Learn. 1>&2
    pause >nul
    exit /b 1
)

call :iniciar
set "STATUS=%ERRORLEVEL%"
popd
if not "%STATUS%"=="0" pause
exit /b %STATUS%

:iniciar
set "QUICK_LEARN_UV="
for %%I in (uv.exe) do set "QUICK_LEARN_UV=%%~$PATH:I"
set "QUICK_LEARN_BIN=%LOCALAPPDATA%\QuickLearn\bin"
if not defined QUICK_LEARN_UV if exist "%QUICK_LEARN_BIN%\uv.exe" set "QUICK_LEARN_UV=%QUICK_LEARN_BIN%\uv.exe"
if not defined QUICK_LEARN_UV if exist "%USERPROFILE%\.local\bin\uv.exe" set "QUICK_LEARN_UV=%USERPROFILE%\.local\bin\uv.exe"
if not defined QUICK_LEARN_UV (
    call :instalar_uv
    if errorlevel 1 exit /b 1
)

echo Preparando o Python e as dependencias do Quick Learn...
"%QUICK_LEARN_UV%" sync --locked --inexact
set "STATUS=%ERRORLEVEL%"
if not "%STATUS%"=="0" (
    echo Erro: nao foi possivel preparar o ambiente do Quick Learn. 1>&2
    exit /b %STATUS%
)

echo Iniciando o Quick Learn...
"%QUICK_LEARN_UV%" run --no-sync quick-learn
set "STATUS=%ERRORLEVEL%"
if not "%STATUS%"=="0" echo Erro: o Quick Learn terminou com erro. 1>&2
exit /b %STATUS%

:instalar_uv
echo Instalando o uv para o usuario atual...
set "UV_UNMANAGED_INSTALL=%QUICK_LEARN_BIN%"
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$ErrorActionPreference = 'Stop'; & ([ScriptBlock]::Create((Invoke-WebRequest -UseBasicParsing 'https://astral.sh/uv/install.ps1').Content))"
if errorlevel 1 (
    echo Erro: nao foi possivel instalar o uv. Confira sua conexao com a internet. 1>&2
    exit /b 1
)
if not exist "%QUICK_LEARN_BIN%\uv.exe" (
    echo Erro: o executavel do uv nao foi encontrado apos a instalacao. 1>&2
    exit /b 1
)
set "QUICK_LEARN_UV=%QUICK_LEARN_BIN%\uv.exe"
exit /b 0
