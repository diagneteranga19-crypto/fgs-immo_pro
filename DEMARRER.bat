@echo off
title FGS IMMO PRO - Démarrage
echo.
echo  ====================================
echo   FGS IMMO PRO - Fabelle Global Services
echo  ====================================
echo.

:: Vérifier Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Python n'est pas installé. Téléchargez-le sur python.org
    pause
    exit
)

:: Installer les dépendances si nécessaire
echo [1/2] Installation des dépendances...
pip install -r requirements.txt --quiet

:: Lancer le serveur
echo [2/2] Démarrage du serveur FGS IMMO PRO...
echo.
echo  ✓ L'application va s'ouvrir dans votre navigateur
echo  ✓ Adresse : http://localhost:8000
echo  ✓ Pour arrêter : fermer cette fenêtre
echo.

:: Ouvrir le navigateur après 2 secondes
start /b timeout /t 2 /nobreak >nul && start http://localhost:8000

:: Lancer l'API
python main.py
pause
