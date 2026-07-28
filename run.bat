@echo off
setlocal

set "PROJECT_ROOT=%~dp0"
set "PYTHON_EXE=%PROJECT_ROOT%venv\Scripts\python.exe"
set "JAVA_HOME=C:\Program Files\Java\jdk-11"
set "PATH=%JAVA_HOME%\bin;%PATH%"

if not exist "%PYTHON_EXE%" (
    echo venv not found. Run install.ps1 first.
    exit /b 1
)

"%PYTHON_EXE%" "%PROJECT_ROOT%app.py"
