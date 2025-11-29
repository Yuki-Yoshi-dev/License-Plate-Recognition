@echo off
echo Dang khoi dong chuong trinh nhan dien bien so xe chuyen sau...

:: 1. Kich hoat moi truong ao (venv) - BAT BUOC
call venv\Scripts\activate

:: 2. CHUYỂN THƯ MỤC VÀO NƠI CHỨA CODE PYTHON
cd models

:: 3. Chay file Python chinh
python yolo_lpr.py

echo.
echo Chuong trinh da ket thuc.
pause