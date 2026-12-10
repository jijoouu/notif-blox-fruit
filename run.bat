@echo off
title Blox Fruits Stock Notifier (Telegram)
cd /d "%~dp0"

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [INFO] File .env baru saja dibuat dari .env.example.
    echo [INFO] Silakan buka file .env dan isi TELEGRAM_BOT_TOKEN Anda terlebih dahulu!
    notepad ".env"
    pause
    exit /b
)

python bot.py
pause
