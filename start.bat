@echo off
chcp 65001 >nul
echo ================================
echo   Оптимизатор маршрутов
echo ================================
echo.

cd /d "%~dp0"

if not exist venv (
    echo Создание виртуального окружения...
    python -m venv venv
    if errorlevel 1 (
        echo Ошибка создания виртуального окружения!
        echo Убедитесь, что Python установлен и добавлен в PATH
        pause
        exit /b 1
    )
)

echo Активация виртуального окружения...
call venv\Scripts\activate.bat

echo Установка зависимостей...
pip install -r src\requirements.txt -q
if errorlevel 1 (
    echo Ошибка установки зависимостей!
    pause
    exit /b 1
)

echo.
echo Запуск приложения...
echo.

start http://127.0.0.1:5000

cd src
python run.py

pause
