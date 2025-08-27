@echo off
REM ==== Activate virtual environment ====
cd /d C:\Users\haziq.hariri\Desktop\Pegasus\pegasus
call venv\Scripts\activate

REM ==== Run Flask app safely ====
python app.py

REM ==== Pause so window stays open after app stops ====
pause
