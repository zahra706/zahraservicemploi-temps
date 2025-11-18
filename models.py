from sqlalchemy import Column, Integer, String, ForeignKey, Table, Boolean
from sqlalchemy.orm import relationship
from database import Base

# Tables d'association
creneau_enseignant = Table(
    'creneau_enseignant',
    Base.metadata,
    Column('id_creneau', Integer, ForeignKey('creneau_emploi.id')),
    Column('id_enseignant', Integer, ForeignKey('enseignant.id'))
)

creneau_groupe = Table(
    'creneau_groupe',
    Base.metadata,
    Column('id_creneau', Integer, ForeignKey('creneau_emploi.id')),
    Column('id_groupe', Integer, ForeignKey('groupe.id'))
)

class Salle(Base):
    __tablename__ = "salle"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), nullable=False)
    type = Column(String(255), default='Salle')
    capacite = Column(Integer, nullable=False)
    disponibilite = Column(Boolean, default=True)

class CreneauEmploi(Base):
    __tablename__ = "creneau_emploi"
    id = Column(Integer, primary_key=True, index=True)
    id_matiere = Column(Integer, ForeignKey("matiere.id"), nullable=False)
    id_salle = Column(Integer, ForeignKey("salle.id"), nullable=False)
    jour_semaine = Column(Integer, nullable=False)
    heure_debut = Column(String(5), nullable=False)
    heure_fin = Column(String(5), nullable=False)
    type_seance = Column(String(20), nullable=False)
    id_departement = Column(Integer, ForeignKey("departement.id"), nullable=False)
    semaine_alternance = Column(String(10), default="toutes")
    
    matiere = relationship("Matiere", backref="creneaux")
    salle = relationship("Salle", backref="creneaux")
    departement = relationship("Departement", backref="creneaux")
    enseignants = relationship("Enseignant", secondary=creneau_enseignant, backref="creneaux")
    groupes = relationship("Groupe", secondary=creneau_groupe, backref="creneaux")

class Departement(Base):
    __tablename__ = "departement"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100))
    id_admin = Column(Integer, ForeignKey("admin.id"))
    id_chef = Column(Integer, ForeignKey("chef.id"))

class Enseignant(Base):
    __tablename__ = "enseignant"
    id = Column(Integer, primary_key=True)
    id_utilisateur = Column(Integer, ForeignKey("utilisateur.id"))
    nom = Column(String(100))
    prenom = Column(String(100))
    id_departement = Column(Integer, ForeignKey("departement.id"))
    grade = Column(String(50))
    email = Column(String(255))

class Matiere(Base):
    __tablename__ = "matiere"
    id = Column(Integer, primary_key=True)
    nom = Column(String(255))
    type = Column(String(50))
    volume_horaire = Column(Integer)
    id_departement = Column(Integer, ForeignKey("departement.id"))

class Groupe(Base):
    __tablename__ = "groupe"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100))
    numero = Column(Integer)
    id_specialite = Column(Integer, ForeignKey("specialite.id"))
    id_niveau = Column(Integer, ForeignKey("niveau.id"))
    
    specialite = relationship("Specialite", backref="groupes")
    niveau = relationship("Niveau", backref="groupes")

class Admin(Base):
    __tablename__ = "admin"
    id = Column(Integer, primary_key=True)
    id_utilisateur = Column(Integer, ForeignKey("utilisateur.id"))
    nom = Column(String(100))
    prenom = Column(String(100))
    email = Column(String(255))
    date_embauche = Column(String(50))  # Changé de Date à String pour simplifier

class Utilisateur(Base):
    __tablename__ = "utilisateur"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100))
    prenom = Column(String(100))
    email = Column(String(120))
    role = Column(String(20))
    login = Column(String(100))
    mdp_hash = Column(String(255))
    
class Specialite(Base):
    __tablename__ = "specialite"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100))
    id_departement = Column(Integer, ForeignKey("departement.id"))
    
class Niveau(Base):
    __tablename__ = "niveau"
    id = Column(Integer, primary_key=True)
    nom = Column(String(50))