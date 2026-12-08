@echo off
if not exist venv\Scripts\python.exe (
  py -m venv venv
  call venv\Scripts\activate
  python -m pip install --upgrade pip
  pip install -r requirements.txt
)
call venv\Scripts\activate
python backend\app.py
pause
