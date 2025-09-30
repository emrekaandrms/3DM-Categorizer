@echo off
echo ========================================
echo 3DM Dosya Kategorileme Sistemi
echo Kurulum ve Calistirma Scripti
echo ========================================
echo.

REM Python kontrolu
python --version >nul 2>&1
if errorlevel 1 (
    echo HATA: Python bulunamadi!
    echo Lutfen Python 3.8 veya daha yeni bir surum yukleyin.
    echo Indirme: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo Python bulundu.
echo.

REM Pip kontrolu
pip --version >nul 2>&1
if errorlevel 1 (
    echo HATA: pip bulunamadi!
    echo Python kurulumunuzda bir sorun var.
    echo.
    pause
    exit /b 1
)

echo pip bulundu.
echo.

REM Gerekli paketleri yukle
echo Gerekli paketler yukleniyor...
echo Bu islem birkaç dakika surebilir.
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo HATA: Paket yukleme basarisiz!
    echo Internet baglantinizi kontrol edin.
    echo.
    pause
    exit /b 1
)

echo.
echo Paketler basariyla yuklendi.
echo.

REM Uygulamayi calistir
echo Uygulama baslatiliyor...
echo.
python main.py

if errorlevel 1 (
    echo.
    echo HATA: Uygulama baslatilirken hata olustu!
    echo.
    pause
    exit /b 1
)

echo.
echo Uygulama kapatildi.
pause

