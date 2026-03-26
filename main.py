from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os
from datetime import datetime
from fpdf import FPDF
import io

app = FastAPI(title="FGS IMMO PRO API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DOCS_DIR = os.path.join(os.path.expanduser("~"), "Documents", "FGS_IMMO")
os.makedirs(DOCS_DIR, exist_ok=True)
DB_PATH = os.path.join(DOCS_DIR, "immobilier_fgs_pro.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS sites_coop 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT, prix_total REAL, mensualite REAL, superficie TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS sites_cash 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT, prix_total REAL, localisation TEXT, superficie TEXT, num_terrain TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS clients_coop 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT, telephone TEXT, cni TEXT, site_id INTEGER, nb_terrains INTEGER, num_parcelle TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS clients_cash 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, num_client TEXT, nom TEXT, prenom TEXT, telephone TEXT, cni TEXT, site_cash_id INTEGER, reduction REAL)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS paiements 
        (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER, type_client TEXT, montant REAL, date_p TEXT, note TEXT)''')
    try: cur.execute("ALTER TABLE clients_coop ADD COLUMN num_parcelle TEXT")
    except: pass
    try: cur.execute("ALTER TABLE clients_cash ADD COLUMN telephone TEXT")
    except: pass
    conn.commit()
    conn.close()

init_db()

# ======== MODELS ========
class SiteCoop(BaseModel):
    nom: str
    superficie: str
    prix_total: float
    mensualite: float

class SiteCash(BaseModel):
    nom: str
    superficie: str
    localisation: str
    prix_total: float
    num_terrain: str

class ClientCoop(BaseModel):
    nom: str
    telephone: str
    cni: str
    site_id: int
    num_parcelle: str
    acompte: float = 0

class ClientCash(BaseModel):
    nom: str
    prenom: str
    telephone: str
    cni: str
    site_cash_id: int
    montant_paye: float = 0

class Paiement(BaseModel):
    client_id: int
    type_client: str
    montant: float
    note: str

class UpdateSiteCoop(BaseModel):
    nom: str
    superficie: str
    prix_total: float
    mensualite: float

class UpdateSiteCash(BaseModel):
    nom: str
    superficie: str
    localisation: str
    prix_total: float
    num_terrain: str

class UpdateClientCoop(BaseModel):
    nom: str
    telephone: str
    cni: str
    num_parcelle: str

class UpdateClientCash(BaseModel):
    nom: str
    prenom: str
    telephone: str
    cni: str

# ======== SITES COOP ========
@app.get("/api/sites_coop")
def list_sites_coop():
    conn = get_db()
    rows = conn.execute("SELECT * FROM sites_coop").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/sites_coop")
def add_site_coop(s: SiteCoop):
    conn = get_db()
    conn.execute("INSERT INTO sites_coop (nom, superficie, prix_total, mensualite) VALUES (?,?,?,?)",
                 (s.nom, s.superficie, s.prix_total, s.mensualite))
    conn.commit(); conn.close()
    return {"ok": True}

@app.put("/api/sites_coop/{i}")
def update_site_coop(i: int, s: UpdateSiteCoop):
    conn = get_db()
    conn.execute("UPDATE sites_coop SET nom=?, superficie=?, prix_total=?, mensualite=? WHERE id=?",
                 (s.nom, s.superficie, s.prix_total, s.mensualite, i))
    conn.commit(); conn.close()
    return {"ok": True}

@app.delete("/api/sites_coop/{i}")
def del_site_coop(i: int):
    conn = get_db()
    conn.execute("DELETE FROM sites_coop WHERE id=?", (i,))
    conn.commit(); conn.close()
    return {"ok": True}

# ======== SITES CASH ========
@app.get("/api/sites_cash")
def list_sites_cash():
    conn = get_db()
    rows = conn.execute("SELECT * FROM sites_cash").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/sites_cash")
def add_site_cash(s: SiteCash):
    conn = get_db()
    conn.execute("INSERT INTO sites_cash (nom, superficie, localisation, prix_total, num_terrain) VALUES (?,?,?,?,?)",
                 (s.nom, s.superficie, s.localisation, s.prix_total, s.num_terrain))
    conn.commit(); conn.close()
    return {"ok": True}

@app.put("/api/sites_cash/{i}")
def update_site_cash(i: int, s: UpdateSiteCash):
    conn = get_db()
    conn.execute("UPDATE sites_cash SET nom=?, superficie=?, localisation=?, prix_total=?, num_terrain=? WHERE id=?",
                 (s.nom, s.superficie, s.localisation, s.prix_total, s.num_terrain, i))
    conn.commit(); conn.close()
    return {"ok": True}

@app.delete("/api/sites_cash/{i}")
def del_site_cash(i: int):
    conn = get_db()
    conn.execute("DELETE FROM sites_cash WHERE id=?", (i,))
    conn.commit(); conn.close()
    return {"ok": True}

# ======== CLIENTS COOP ========
@app.get("/api/clients_coop")
def list_clients_coop(search: str = ""):
    conn = get_db()
    q = "SELECT c.*, s.nom as site_nom, s.prix_total, s.mensualite FROM clients_coop c JOIN sites_coop s ON c.site_id=s.id"
    if search:
        q += f" WHERE c.nom LIKE '%{search}%' OR c.telephone LIKE '%{search}%'"
    rows = conn.execute(q).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        paye = conn.execute("SELECT SUM(montant) FROM paiements WHERE client_id=? AND type_client='COOP'", (r['id'],)).fetchone()[0] or 0
        d['total_paye'] = paye
        d['reste'] = r['prix_total'] - paye
        result.append(d)
    conn.close()
    return result

@app.post("/api/clients_coop")
def add_client_coop(c: ClientCoop):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO clients_coop (nom, telephone, cni, site_id, nb_terrains, num_parcelle) VALUES (?,?,?,?,?,?)",
                (c.nom, c.telephone, c.cni, c.site_id, 1, c.num_parcelle))
    cid = cur.lastrowid
    cur.execute("INSERT INTO paiements (client_id, type_client, montant, date_p, note) VALUES (?,?,?,?,?)",
                (cid, "COOP", c.acompte, datetime.now().strftime("%d/%m/%Y"), "Acompte Inscription"))
    conn.commit(); conn.close()
    return {"ok": True, "id": cid}

@app.put("/api/clients_coop/{i}")
def update_client_coop(i: int, c: UpdateClientCoop):
    conn = get_db()
    conn.execute("UPDATE clients_coop SET nom=?, telephone=?, cni=?, num_parcelle=? WHERE id=?",
                 (c.nom, c.telephone, c.cni, c.num_parcelle, i))
    conn.commit(); conn.close()
    return {"ok": True}

@app.delete("/api/clients_coop/{i}")
def del_client_coop(i: int):
    conn = get_db()
    conn.execute("DELETE FROM clients_coop WHERE id=?", (i,))
    conn.commit(); conn.close()
    return {"ok": True}

# ======== CLIENTS CASH ========
@app.get("/api/clients_cash")
def list_clients_cash(search: str = ""):
    conn = get_db()
    q = "SELECT c.*, s.nom as site_nom, s.prix_total, s.num_terrain FROM clients_cash c JOIN sites_cash s ON c.site_cash_id=s.id"
    if search:
        q += f" WHERE c.nom LIKE '%{search}%' OR c.prenom LIKE '%{search}%' OR c.telephone LIKE '%{search}%'"
    rows = conn.execute(q).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        paye = conn.execute("SELECT SUM(montant) FROM paiements WHERE client_id=? AND type_client='CASH'", (r['id'],)).fetchone()[0] or 0
        d['total_paye'] = paye
        d['reste'] = r['prix_total'] - paye
        result.append(d)
    conn.close()
    return result

@app.post("/api/clients_cash")
def add_client_cash(c: ClientCash):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO clients_cash (nom, prenom, telephone, cni, site_cash_id, reduction) VALUES (?,?,?,?,?,?)",
                (c.nom, c.prenom, c.telephone, c.cni, c.site_cash_id, 0))
    cid = cur.lastrowid
    cur.execute("INSERT INTO paiements (client_id, type_client, montant, date_p, note) VALUES (?,?,?,?,?)",
                (cid, "CASH", c.montant_paye, datetime.now().strftime("%d/%m/%Y"), "Achat Direct Cash"))
    conn.commit(); conn.close()
    return {"ok": True, "id": cid}

@app.put("/api/clients_cash/{i}")
def update_client_cash(i: int, c: UpdateClientCash):
    conn = get_db()
    conn.execute("UPDATE clients_cash SET nom=?, prenom=?, telephone=?, cni=? WHERE id=?",
                 (c.nom, c.prenom, c.telephone, c.cni, i))
    conn.commit(); conn.close()
    return {"ok": True}

@app.delete("/api/clients_cash/{i}")
def del_client_cash(i: int):
    conn = get_db()
    conn.execute("DELETE FROM clients_cash WHERE id=?", (i,))
    conn.commit(); conn.close()
    return {"ok": True}

# ======== PAIEMENTS ========
@app.get("/api/paiements/{client_id}")
def get_paiements(client_id: int, type_client: str):
    conn = get_db()
    rows = conn.execute("SELECT * FROM paiements WHERE client_id=? AND type_client=? ORDER BY id DESC",
                        (client_id, type_client)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/paiements")
def add_paiement(p: Paiement):
    conn = get_db()
    conn.execute("INSERT INTO paiements (client_id, type_client, montant, date_p, note) VALUES (?,?,?,?,?)",
                 (p.client_id, p.type_client, p.montant, datetime.now().strftime("%d/%m/%Y"), p.note))
    conn.commit(); conn.close()
    return {"ok": True}

@app.delete("/api/paiements/{i}")
def del_paiement(i: int):
    conn = get_db()
    conn.execute("DELETE FROM paiements WHERE id=?", (i,))
    conn.commit(); conn.close()
    return {"ok": True}

# ======== PDF REÇU ========
@app.get("/api/recu_pdf")
def generer_recu(client_nom: str, parcelle: str, montant: float, date: str, note: str):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(190, 8, "FABELLE GLOBAL SERVICES", ln=True, align='C')
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 6, "AGENCE IMMOBILIERE", ln=True, align='C')
        pdf.set_font("Arial", '', 9)
        pdf.cell(190, 5, "NINEA : 010222074 - SN THS 2023 A 1807", ln=True, align='C')
        pdf.cell(190, 5, "Tel : 77 535 34 80 - 77 627 44 37 - 78 806 95 31", ln=True, align='C')
        pdf.ln(10)
        pdf.set_font("Arial", 'B', 22)
        pdf.cell(190, 15, "RECU", ln=True, align='C')
        pdf.ln(5)
        pdf.set_font("Arial", '', 14)
        for lab, val in [("Mr ou Mme:", client_nom.upper()), ("La somme de :", f"{montant:,.0f} FCFA"), ("Mois :", note), ("Parcelle N :", parcelle)]:
            pdf.cell(45, 12, lab)
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(145, 12, str(val), border="B", ln=True)
            pdf.set_font("Arial", '', 14)
            pdf.ln(4)
        pdf.ln(10)
        pdf.cell(120)
        pdf.cell(70, 10, f"Date : {date}", ln=True)
        pdf.ln(5)
        pdf.cell(120)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(70, 10, "Le Responsable", ln=True)

        pdf_bytes = pdf.output(dest='S').encode('latin-1')
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=Recu_{client_nom}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ======== STATS DASHBOARD ========
@app.get("/api/stats")
def get_stats():
    conn = get_db()
    nb_clients_coop = conn.execute("SELECT COUNT(*) FROM clients_coop").fetchone()[0]
    nb_clients_cash = conn.execute("SELECT COUNT(*) FROM clients_cash").fetchone()[0]
    total_encaisse = conn.execute("SELECT SUM(montant) FROM paiements").fetchone()[0] or 0
    total_coop_du = conn.execute("SELECT SUM(s.prix_total) FROM clients_coop c JOIN sites_coop s ON c.site_id=s.id").fetchone()[0] or 0
    total_cash_du = conn.execute("SELECT SUM(s.prix_total) FROM clients_cash c JOIN sites_cash s ON c.site_cash_id=s.id").fetchone()[0] or 0
    total_du = total_coop_du + total_cash_du
    conn.close()
    return {
        "nb_clients_coop": nb_clients_coop,
        "nb_clients_cash": nb_clients_cash,
        "total_encaisse": total_encaisse,
        "total_du": total_du,
        "reste_global": total_du - total_encaisse
    }

# ======== SERVE FRONTEND ========
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
def root():
    return FileResponse("index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)