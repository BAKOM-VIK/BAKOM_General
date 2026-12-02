@echo off
rem ---------------------------------------------------------------------------
rem  OS-Abgleich GEVER -> E-Gov starten
rem  Erwartet die beiden Exporte (GEVER und E-Gov) im Unterordner "eingang".
rem  Ergebnis (Importdatei und Pruefbericht) liegt danach im Unterordner "ausgabe".
rem ---------------------------------------------------------------------------
chcp 65001 >nul
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 (
    py -3 os_abgleich.py %*
    goto ende
)
where python >nul 2>nul
if not errorlevel 1 (
    python os_abgleich.py %*
    goto ende
)
echo.
echo Python wurde auf diesem Computer nicht gefunden.
echo Bitte Python 3 installieren lassen (siehe Anleitung, Abschnitt "Einmalige Einrichtung").
echo.
pause
exit /b 1

:ende
if not "%~1"=="" pause
