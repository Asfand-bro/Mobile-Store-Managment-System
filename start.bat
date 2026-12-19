@echo off
cd /d "%~dp0"
python Mobile_store_management.py
if errorlevel 1 pause
