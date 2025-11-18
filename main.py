from fastapi import FastAPI, Depends, Form, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import models
import schemas
from database import get_db, engine
from auth import verify_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import joinedload
# Créer les tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Service Emploi du Temps")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    return verify_token(credentials.credentials)

@app.get("/")
def read_root():
    return {"message": "Service Emploi du Temps - En ligne!"}

@app.get("/health")
def health_check():
    return {"status": "OK", "service": "Emploi du Temps"}

# Routes pour les salles
@app.get("/salles/", response_model=List[schemas.SalleResponse])
def get_salles(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    salles = db.query(models.Salle).all()
    return salles

@app.post("/salles/", response_model=schemas.SalleResponse)
def create_salle(salle: schemas.SalleCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_salle = models.Salle(**salle.dict())
    db.add(db_salle)
    db.commit()
    db.refresh(db_salle)
    return db_salle

@app.delete("/salles/{salle_id}")
def delete_salle(salle_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    salle = db.query(models.Salle).filter(models.Salle.id == salle_id).first()
    if not salle:
        raise HTTPException(status_code=404, detail="Salle non trouvée")
    db.delete(salle)
    db.commit()
    return {"message": "Salle supprimée"}

# Routes pour les créneaux
@app.get("/creneaux/", response_model=List[schemas.CreneauResponse])
def get_creneaux(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    creneaux = db.query(models.CreneauEmploi).all()
    
    result = []
    for creneau in creneaux:
        creneau_data = {
            "id": creneau.id,
            "id_matiere": creneau.id_matiere,
            "id_salle": creneau.id_salle,
            "jour_semaine": creneau.jour_semaine,
            "heure_debut": creneau.heure_debut,
            "heure_fin": creneau.heure_fin,
            "type_seance": creneau.type_seance,
            "id_departement": creneau.id_departement,
            "semaine_alternance": creneau.semaine_alternance,
            "matiere": {"nom": creneau.matiere.nom} if creneau.matiere else {"nom": "Inconnue"},
            "salle": {"code": creneau.salle.code} if creneau.salle else {"code": "Inconnue"},
            "enseignants": [{"id": ens.id, "nom": ens.nom, "prenom": ens.prenom} for ens in creneau.enseignants],
            "groupes": [{"id": grp.id, "nom": grp.nom} for grp in creneau.groupes]
        }
        result.append(creneau_data)
    
    return result

@app.post("/creneaux/", response_model=schemas.CreneauResponse)
def create_creneau(creneau: schemas.CreneauCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_creneau = models.CreneauEmploi(
        id_matiere=creneau.id_matiere,
        id_salle=creneau.id_salle,
        jour_semaine=creneau.jour_semaine,
        heure_debut=creneau.heure_debut,
        heure_fin=creneau.heure_fin,
        type_seance=creneau.type_seance,
        id_departement=creneau.id_departement,
        semaine_alternance=creneau.semaine_alternance
    )
    db.add(db_creneau)
    db.commit()
    db.refresh(db_creneau)
    
    # Ajouter les enseignants et groupes associés
    for enseignant_id in creneau.enseignant_ids:
        enseignant = db.query(models.Enseignant).filter(models.Enseignant.id == enseignant_id).first()
        if enseignant:
            db_creneau.enseignants.append(enseignant)
    
    for groupe_id in creneau.groupe_ids:
        groupe = db.query(models.Groupe).filter(models.Groupe.id == groupe_id).first()
        if groupe:
            db_creneau.groupes.append(groupe)
    
    db.commit()
    db.refresh(db_creneau)
    
    return {
        "id": db_creneau.id,
        "id_matiere": db_creneau.id_matiere,
        "id_salle": db_creneau.id_salle,
        "jour_semaine": db_creneau.jour_semaine,
        "heure_debut": db_creneau.heure_debut,
        "heure_fin": db_creneau.heure_fin,
        "type_seance": db_creneau.type_seance,
        "id_departement": db_creneau.id_departement,
        "semaine_alternance": db_creneau.semaine_alternance,
        "matiere": {"nom": db_creneau.matiere.nom} if db_creneau.matiere else {"nom": "Inconnue"},
        "salle": {"code": db_creneau.salle.code} if db_creneau.salle else {"code": "Inconnue"},
        "enseignants": [{"id": ens.id, "nom": ens.nom, "prenom": ens.prenom} for ens in db_creneau.enseignants],
        "groupes": [{"id": grp.id, "nom": grp.nom} for grp in db_creneau.groupes]
    }

@app.delete("/creneaux/{creneau_id}")
def delete_creneau(creneau_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    creneau = db.query(models.CreneauEmploi).filter(models.CreneauEmploi.id == creneau_id).first()
    if not creneau:
        raise HTTPException(status_code=404, detail="Créneau non trouvé")
    db.delete(creneau)
    db.commit()
    return {"message": "Créneau supprimé"}

# Routes pour les matières
@app.get("/matieres/", response_model=List[dict])
def get_matieres(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    matieres = db.query(models.Matiere).all()
    return [{"id": m.id, "nom": m.nom} for m in matieres]

# Routes pour les groupes
@app.get("/groupes/", response_model=List[dict])
def get_groupes(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    groupes = db.query(models.Groupe).all()
    return [{"id": g.id, "nom": g.nom} for g in groupes]

# Routes pour les enseignants
@app.get("/enseignants/", response_model=List[dict])
def get_enseignants(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    enseignants = db.query(models.Enseignant).all()
    return [{"id": e.id, "nom": e.nom, "prenom": e.prenom} for e in enseignants]

# Routes pour l'emploi du temps
@app.get("/emploi/groupe/{groupe_id}", response_model=schemas.EmploiGroupeResponse)
def get_emploi_groupe(groupe_id: int, semaine: str = "toutes", db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    groupe = db.query(models.Groupe).filter(models.Groupe.id == groupe_id).first()
    if not groupe:
        raise HTTPException(status_code=404, detail="Groupe non trouvé")
    
    # Récupérer les créneaux du groupe
    creneaux = db.query(models.CreneauEmploi).join(models.CreneauEmploi.groupes).filter(models.Groupe.id == groupe_id).all()
    
    if semaine != "toutes":
        creneaux = [c for c in creneaux if c.semaine_alternance in [semaine, "toutes"]]
    
    creneaux_data = []
    for creneau in creneaux:
        creneau_data = {
            "id": creneau.id,
            "id_matiere": creneau.id_matiere,
            "id_salle": creneau.id_salle,
            "jour_semaine": creneau.jour_semaine,
            "heure_debut": creneau.heure_debut,
            "heure_fin": creneau.heure_fin,
            "type_seance": creneau.type_seance,
            "id_departement": creneau.id_departement,
            "semaine_alternance": creneau.semaine_alternance,
            "matiere": {"nom": creneau.matiere.nom} if creneau.matiere else {"nom": "Inconnue"},
            "salle": {"code": creneau.salle.code} if creneau.salle else {"code": "Inconnue"},
            "enseignants": [{"id": ens.id, "nom": ens.nom, "prenom": ens.prenom} for ens in creneau.enseignants],
            "groupes": [{"id": grp.id, "nom": grp.nom} for grp in creneau.groupes]
        }
        creneaux_data.append(creneau_data)
    
    return {
        "groupe_id": groupe.id,
        "groupe_nom": groupe.nom,
        "creneaux": creneaux_data
    }

@app.get("/emploi/enseignant/{enseignant_id}", response_model=schemas.EmploiEnseignantResponse)
def get_emploi_enseignant(enseignant_id: int, semaine: str = "toutes", db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    enseignant = db.query(models.Enseignant).filter(models.Enseignant.id == enseignant_id).first()
    if not enseignant:
        raise HTTPException(status_code=404, detail="Enseignant non trouvé")
    
    # Récupérer les créneaux de l'enseignant
    creneaux = db.query(models.CreneauEmploi).join(models.CreneauEmploi.enseignants).filter(models.Enseignant.id == enseignant_id).all()
    
    if semaine != "toutes":
        creneaux = [c for c in creneaux if c.semaine_alternance in [semaine, "toutes"]]
    
    creneaux_data = []
    for creneau in creneaux:
        creneau_data = {
            "id": creneau.id,
            "id_matiere": creneau.id_matiere,
            "id_salle": creneau.id_salle,
            "jour_semaine": creneau.jour_semaine,
            "heure_debut": creneau.heure_debut,
            "heure_fin": creneau.heure_fin,
            "type_seance": creneau.type_seance,
            "id_departement": creneau.id_departement,
            "semaine_alternance": creneau.semaine_alternance,
            "matiere": {"nom": creneau.matiere.nom} if creneau.matiere else {"nom": "Inconnue"},
            "salle": {"code": creneau.salle.code} if creneau.salle else {"code": "Inconnue"},
            "enseignants": [{"id": ens.id, "nom": ens.nom, "prenom": ens.prenom} for ens in creneau.enseignants],
            "groupes": [{"id": grp.id, "nom": grp.nom} for grp in creneau.groupes]
        }
        creneaux_data.append(creneau_data)
    
    return {
        "enseignant_id": enseignant.id,
        "enseignant_nom": enseignant.nom,
        "enseignant_prenom": enseignant.prenom,
        "creneaux": creneaux_data
    }

# Dans votre fichier main.py - Remplacer la fonction check_conflicts
@app.get("/conflicts/", response_model=schemas.ConflictCheckResponse)
def check_conflicts(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    conflicts = []
    
    # Vérifier les conflits de salles
    creneaux = db.query(models.CreneauEmploi).all()
    
    for i, creneau1 in enumerate(creneaux):
        for creneau2 in creneaux[i+1:]:
            # Vérifier si c'est le même jour
            if creneau1.jour_semaine != creneau2.jour_semaine:
                continue
                
            # Vérifier si les semaines d'alternance sont compatibles
            semaine_compatible = (
                creneau1.semaine_alternance == "toutes" or 
                creneau2.semaine_alternance == "toutes" or 
                creneau1.semaine_alternance == creneau2.semaine_alternance
            )
            
            if not semaine_compatible:
                continue
            
            # Vérifier le chevauchement des horaires
            if (creneau1.heure_debut < creneau2.heure_fin and 
                creneau1.heure_fin > creneau2.heure_debut):
                
                # Conflit de salle
                if creneau1.id_salle == creneau2.id_salle:
                    salle_nom = creneau1.salle.code if creneau1.salle else f"Salle {creneau1.id_salle}"
                    conflicts.append(
                        f"🚨 Conflit de salle: {salle_nom} utilisée par deux créneaux "
                        f"le {get_jour_nom(creneau1.jour_semaine)} entre {creneau1.heure_debut}-{creneau1.heure_fin} "
                        f"et {creneau2.heure_debut}-{creneau2.heure_fin}"
                    )
                
                # Conflit d'enseignant
                enseignants1 = {ens.id for ens in creneau1.enseignants}
                enseignants2 = {ens.id for ens in creneau2.enseignants}
                enseignants_communs = enseignants1.intersection(enseignants2)
                
                for enseignant_id in enseignants_communs:
                    enseignant = db.query(models.Enseignant).filter(models.Enseignant.id == enseignant_id).first()
                    if enseignant:
                        conflicts.append(
                            f"👨‍🏫 Conflit d'enseignant: {enseignant.prenom} {enseignant.nom} a deux créneaux "
                            f"le {get_jour_nom(creneau1.jour_semaine)} à la même heure "
                            f"({creneau1.heure_debut}-{creneau1.heure_fin})"
                        )
    
    return {
        "has_conflict": len(conflicts) > 0,
        "conflicts": conflicts,
        "total_conflicts": len(conflicts)
    }





# Ajoutez cette fonction utilitaire pour comparer les horaires
def horaires_chevauchent(heure_debut1, heure_fin1, heure_debut2, heure_fin2):
    """Vérifie si deux plages horaires se chevauchent"""
    return (heure_debut1 < heure_fin2 and heure_fin1 > heure_debut2)

# Version corrigée de la fonction check_conflicts
@app.get("/conflicts/", response_model=schemas.ConflictCheckResponse)
def check_conflicts(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    conflicts = []
    
    # Charger tous les créneaux avec leurs relations
    creneaux = db.query(models.CreneauEmploi).options(
        joinedload(models.CreneauEmploi.salle),
        joinedload(models.CreneauEmploi.enseignants),
        joinedload(models.CreneauEmploi.groupes)
    ).all()
    
    print(f"🔍 Vérification de {len(creneaux)} créneaux pour les conflits...")
    
    for i, creneau1 in enumerate(creneaux):
        for creneau2 in creneaux[i+1:]:
            # Vérifier si c'est le même jour
            if creneau1.jour_semaine != creneau2.jour_semaine:
                continue
                
            print(f"📅 Comparaison créneau {creneau1.id} et {creneau2.id} - Jour: {creneau1.jour_semaine}")
                
            # Vérifier si les semaines d'alternance sont compatibles
            semaine_compatible = (
                creneau1.semaine_alternance == "toutes" or 
                creneau2.semaine_alternance == "toutes" or 
                creneau1.semaine_alternance == creneau2.semaine_alternance
            )
            
            if not semaine_compatible:
                continue
            
            # Vérifier le chevauchement des horaires
            if horaires_chevauchent(creneau1.heure_debut, creneau1.heure_fin, 
                                  creneau2.heure_debut, creneau2.heure_fin):
                
                print(f"⏰ Chevauchement détecté entre {creneau1.heure_debut}-{creneau1.heure_fin} et {creneau2.heure_debut}-{creneau2.heure_fin}")
                
                # Conflit de salle
                if creneau1.id_salle == creneau2.id_salle:
                    salle_nom = creneau1.salle.code if creneau1.salle else f"Salle {creneau1.id_salle}"
                    conflict_msg = (
                        f"🚨 Conflit de salle: {salle_nom} utilisée par deux créneaux "
                        f"le {get_jour_nom(creneau1.jour_semaine)} entre {creneau1.heure_debut}-{creneau1.heure_fin} "
                        f"et {creneau2.heure_debut}-{creneau2.heure_fin}"
                    )
                    conflicts.append(conflict_msg)
                    print(f"   {conflict_msg}")
                
                # Conflit d'enseignant
                enseignants1 = {ens.id for ens in creneau1.enseignants}
                enseignants2 = {ens.id for ens in creneau2.enseignants}
                enseignants_communs = enseignants1.intersection(enseignants2)
                
                for enseignant_id in enseignants_communs:
                    enseignant = next((ens for ens in creneau1.enseignants if ens.id == enseignant_id), None)
                    if enseignant:
                        conflict_msg = (
                            f"👨‍🏫 Conflit d'enseignant: {enseignant.prenom} {enseignant.nom} a deux créneaux "
                            f"le {get_jour_nom(creneau1.jour_semaine)} à la même heure "
                            f"({creneau1.heure_debut}-{creneau1.heure_fin})"
                        )
                        conflicts.append(conflict_msg)
                        print(f"   {conflict_msg}")
                
                # Conflit de groupe
                groupes1 = {grp.id for grp in creneau1.groupes}
                groupes2 = {grp.id for grp in creneau2.groupes}
                groupes_communs = groupes1.intersection(groupes2)
                
                for groupe_id in groupes_communs:
                    groupe = next((grp for grp in creneau1.groupes if grp.id == groupe_id), None)
                    if groupe:
                        conflict_msg = (
                            f"👥 Conflit de groupe: {groupe.nom} a deux créneaux "
                            f"le {get_jour_nom(creneau1.jour_semaine)} à la même heure "
                            f"({creneau1.heure_debut}-{creneau1.heure_fin})"
                        )
                        conflicts.append(conflict_msg)
                        print(f"   {conflict_msg}")
    
    print(f"✅ Vérification terminée: {len(conflicts)} conflits trouvés")
    
    return {
        "has_conflict": len(conflicts) > 0,
        "conflicts": conflicts,
        "total_conflicts": len(conflicts)
    }

def get_jour_nom(jour_semaine: int) -> str:
    jours = ["Dimanche", "Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]
    return jours[jour_semaine] if 0 <= jour_semaine < len(jours) else f"Jour {jour_semaine}"



def get_jour_nom(jour_semaine: int) -> str:
    jours = ["Dimanche", "Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]
    return jours[jour_semaine] if 0 <= jour_semaine < len(jours) else f"Jour {jour_semaine}"
    
    
    
    # Route pour l'emploi du temps par salle
@app.get("/emploi/salle/{salle_id}", response_model=schemas.EmploiSalleResponse)
def get_emploi_salle(salle_id: int, semaine: str = "toutes", db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    salle = db.query(models.Salle).filter(models.Salle.id == salle_id).first()
    if not salle:
        raise HTTPException(status_code=404, detail="Salle non trouvée")
    
    # Récupérer les créneaux de la salle
    creneaux = db.query(models.CreneauEmploi).filter(models.CreneauEmploi.id_salle == salle_id).all()
    
    if semaine != "toutes":
        creneaux = [c for c in creneaux if c.semaine_alternance in [semaine, "toutes"]]
    
    creneaux_data = []
    for creneau in creneaux:
        creneau_data = {
            "id": creneau.id,
            "id_matiere": creneau.id_matiere,
            "id_salle": creneau.id_salle,
            "jour_semaine": creneau.jour_semaine,
            "heure_debut": creneau.heure_debut,
            "heure_fin": creneau.heure_fin,
            "type_seance": creneau.type_seance,
            "id_departement": creneau.id_departement,
            "semaine_alternance": creneau.semaine_alternance,
            "matiere": {"nom": creneau.matiere.nom} if creneau.matiere else {"nom": "Inconnue"},
            "salle": {"code": creneau.salle.code} if creneau.salle else {"code": "Inconnue"},
            "enseignants": [{"id": ens.id, "nom": ens.nom, "prenom": ens.prenom} for ens in creneau.enseignants],
            "groupes": [{"id": grp.id, "nom": grp.nom} for grp in creneau.groupes]
        }
        creneaux_data.append(creneau_data)
    
    return {
        "salle_id": salle.id,
        "salle_nom": salle.code,
        "creneaux": creneaux_data
    }
    
from fastapi import UploadFile, File
from fastapi.responses import FileResponse
import tempfile
import os

# Routes pour l'import/export PDF
@app.post("/import/pdf/")
async def import_pdf(
    pdf_type: str = Form(...),
    pdf_file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Sauvegarder le fichier temporairement
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        content = await pdf_file.read()
        temp_file.write(content)
        temp_path = temp_file.name
    
    try:
        # Ici, vous intégrerez une bibliothèque d'extraction PDF comme PyPDF2 ou pdfplumber
        # Pour l'exemple, nous retournons des données simulées
        extracted_data = [
            {
                "matiere": "Algorithmique et programmation 1",
                "enseignant": "Iftikhar CHETOUI",
                "groupe": "Tl 11",
                "jour": "Lundi",
                "heure_debut": "08:30",
                "heure_fin": "10:00",
                "salle": "S1 01"
            }
            # Ajoutez d'autres créneaux extraits...
        ]
        
        return {
            "message": "PDF analysé avec succès",
            "type": pdf_type,
            "data": extracted_data
        }
        
    finally:
        # Nettoyer le fichier temporaire
        os.unlink(temp_path)

@app.post("/import/confirm/")
async def confirm_import(
    import_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Implémentez la logique pour sauvegarder les données extraites
    # dans la base de données
    try:
        for item in import_data.get("data", []):
            # Créer les créneaux dans la base de données
            # Cette partie dépend de votre structure de données
            pass
            
        return {"message": "Données importées avec succès"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/export/pdf/{export_type}/{id}")
async def export_pdf(
    export_type: str,
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Implémentez la génération de PDF selon le type et l'ID
    # Pour l'exemple, nous retournons un fichier PDF simulé
    
    # Ici, vous utiliserez une bibliothèque comme reportlab ou weasyprint
    # pour générer le PDF
    
    pdf_path = f"temp_emploi_{export_type}_{id}.pdf"
    
    # Simuler la création d'un PDF
    with open(pdf_path, "w") as f:
        f.write("PDF simulé - À implémenter avec une bibliothèque PDF")
    
    return FileResponse(
        pdf_path,
        media_type='application/pdf',
        filename=f"emploi_{export_type}_{id}.pdf"
    )

if __name__ == "__main__":
    import uvicorn
    from config import EMPLOI_SERVICE_PORT
    uvicorn.run(app, host="127.0.0.1", port=EMPLOI_SERVICE_PORT, log_level="info")