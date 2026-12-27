@echo off
cd /d "%~dp0"
if not exist venv py -3.12 -m venv venv || py -3.11 -m venv venv || goto :nopython
call venv\Scripts\activate.bat
pip install -r requirements.txt || goto :failed
python manage.py migrate || goto :failed
start "" http://127.0.0.1:8000/
python manage.py runserver
goto :eof
:nopython
echo Python 3.11 or 3.12 is required. Install it from python.org and run this again.
:failed
pause
