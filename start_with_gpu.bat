@echo off
chcp 65001 >nul
echo ========================================
echo   Проверка и установка зависимостей
echo ========================================
echo.

REM Проверяем наличие виртуального окружения
if not exist "venv\" (
    echo Создание виртуального окружения...
    python -m venv venv
    if errorlevel 1 (
        echo ОШИБКА: Не удалось создать виртуальное окружение
        pause
        exit /b 1
    )
)

REM Активируем виртуальное окружение
call venv\Scripts\activate.bat

REM Проверяем Python
python --version
echo.

REM Обновляем pip
echo Обновление pip...
python -m pip install --upgrade pip
echo.

REM Устанавливаем зависимости
echo Установка зависимостей...
pip install -r requirements.txt
if errorlevel 1 (
    echo ОШИБКА: Не удалось установить зависимости
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Проверка GPU доступности
echo ========================================
echo.

REM Запускаем проверку системы
python check_gpu.py

echo.
echo ========================================
echo   Запуск приложения
echo ========================================
echo.
echo Откройте браузер: http://127.0.0.1:5000
echo.
echo Нажмите Ctrl+C для остановки сервера
echo.

REM Запускаем приложение
python run.py

pause
