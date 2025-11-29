@echo off
echo Khoi tao moi truong ao va cai dat cac thu vien can thiet...

:: Lenh quan trong nhat: Nhay ve thu muc GOC cua du an
cd .. 

:: 1. Tao moi truong ao (venv) tai thu muc GOC
echo Tao moi truong ao 'venv'...
python -m venv venv

:: 2. Kich hoat moi truong ao
call venv\Scripts\activate

:: 3. Cai dat cac thu vien tu requirements.txt
:: LUU Y: Duong dan den file la "setup\requirements.txt" vi chung ta dang o thu muc goc
echo Cai dat cac thu vien...
pip install --upgrade pip
pip install -r setup\requirements.txt

if %errorlevel% neq 0 (
    echo Da xay ra loi trong qua trinh cai dat. Vui long kiem tra lai.
    pause
    exit /b 1
)

echo.
echo ==========================================================
echo ✅ Qua trinh cai dat hoan tat!
echo De chay chuong trinh, ban can lam theo cac buoc sau trong CMD:
echo   1. cd /d "C:\Users\GIGABYTE\Documents\hoc\Chuyen de\LicensePlateRecognition"
echo   2. call venv\Scripts\activate
echo   3. python ten_file_chinh_cua_ban.py
echo ==========================================================
pause