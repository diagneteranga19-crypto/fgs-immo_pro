# FGS IMMO PRO — Application Web
## Fabelle Global Services — Gestion Immobilière

---

## 🚀 DÉMARRAGE RAPIDE

### Sur Windows
Double-cliquez sur **`DEMARRER.bat`**
L'application s'ouvre automatiquement dans votre navigateur.

### Sur Mac / Linux
```bash
pip install -r requirements.txt
python main.py
```
Puis ouvrez : http://localhost:8000

---

## 📋 INSTALLATION MANUELLE

### 1. Prérequis
- Python 3.8 ou plus récent → https://python.org

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Lancer l'application
```bash
python main.py
```

### 4. Accéder à l'application
Ouvrez votre navigateur et allez sur :
**http://localhost:8000**

---

## 📁 STRUCTURE DES FICHIERS

```
fgs_immo/
├── main.py           ← Serveur backend (API FastAPI)
├── index.html        ← Interface web (ouverte dans le navigateur)
├── requirements.txt  ← Dépendances Python
├── DEMARRER.bat      ← Démarrage rapide Windows
└── README.md         ← Ce fichier
```

### Base de données
La base de données SQLite est automatiquement créée dans :
**Windows** : `C:\Users\[VotreNom]\Documents\FGS_IMMO\immobilier_fgs_pro.db`
**Mac/Linux** : `~/Documents/FGS_IMMO/immobilier_fgs_pro.db`

> ✅ Compatible avec l'ancienne base de données de l'application desktop !

---

## 🖥️ FONCTIONNALITÉS

| Section | Description |
|---|---|
| 📊 Tableau de Bord | Statistiques globales, synthèse financière |
| ⚙️ Configuration Sites | Ajouter/modifier/supprimer les sites Coop. et Cash |
| 👥 Clients Coopérative | Gestion des clients avec suivi des paiements |
| 💰 Ventes Cash | Enregistrement et suivi des ventes directes |
| 📈 Suivi Mensuel | Encaissement des mensualités, historique |
| 📄 Reçus PDF | Génération et téléchargement des reçus |

---

## 🌐 UTILISATION EN RÉSEAU LOCAL

Pour que plusieurs postes accèdent à l'application sur le même réseau :

1. Sur le PC serveur, modifiez `main.py` (dernière ligne) :
   ```python
   uvicorn.run(app, host="0.0.0.0", port=8000)
   ```
   (déjà configuré ainsi par défaut)

2. Trouvez l'IP du PC serveur :
   - Windows : `ipconfig` dans le terminal
   - Ex : `192.168.1.10`

3. Sur les autres PC, ouvrez : `http://192.168.1.10:8000`

---

## ❓ DÉPANNAGE

**"Module not found"** → Relancez `pip install -r requirements.txt`

**"Port already in use"** → Changez le port dans `main.py` :
```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```

**Les données ne s'affichent pas** → Vérifiez que le serveur est bien démarré (fenêtre CMD ouverte)
