from pydantic import BaseModel
from typing import List, Optional

class SalleBase(BaseModel):
    code: str
    type: str
    capacite: int
    disponibilite: bool = True

class SalleCreate(SalleBase):
    pass

class SalleResponse(SalleBase):
    id: int
    
    class Config:
        from_attributes = True

class CreneauBase(BaseModel):
    id_matiere: int
    id_salle: int
    jour_semaine: int
    heure_debut: str
    heure_fin: str
    type_seance: str
    id_departement: int
    semaine_alternance: str = "toutes"

class CreneauCreate(CreneauBase):
    enseignant_ids: List[int] = []
    groupe_ids: List[int] = []

class CreneauResponse(BaseModel):
    id: int
    id_matiere: int
    id_salle: int
    jour_semaine: int
    heure_debut: str
    heure_fin: str
    type_seance: str
    id_departement: int
    semaine_alternance: str
    matiere: dict
    salle: dict
    enseignants: List[dict]
    groupes: List[dict]
    
    class Config:
        from_attributes = True

class EmploiGroupeResponse(BaseModel):
    groupe_id: int
    groupe_nom: str
    creneaux: List[CreneauResponse]

class EmploiEnseignantResponse(BaseModel):
    enseignant_id: int
    enseignant_nom: str
    enseignant_prenom: str
    creneaux: List[CreneauResponse]

class ConflictCheckResponse(BaseModel):
    has_conflict: bool
    conflicts: List[str]
    
class EmploiSalleResponse(BaseModel):
    salle_id: int
    salle_nom: str
    creneaux: List[CreneauResponse]