@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv
  if errorlevel 1 (
    echo Python no instalado. Instala Python 3.11 o posterior.
    pause
    exit /b 1
  )
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  if errorlevel 1 (
    echo No se pudieron instalar las dependencias. Comprueba tu conexion a Internet.
    pause
    exit /b 1
  )
)
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 (pause & exit /b 1)
echo Abre http://127.0.0.1:8000 en tu navegador
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
pause
