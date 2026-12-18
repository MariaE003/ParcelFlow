from sqlalchemy.orm import Session
import model  as Zone
from sqlalchemy import select


class ZoneRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, zone: Zone):
        self.db.add(zone) #save object dans session
        self.db.commit()#Valider définitivement la transaction
        self.db.refresh(zone)#Met à jour l'objet Python à partir des données de la base de données.
        return zone

    def get_by_id(self, zone_id: int):
        return self.db.get(Zone, zone_id)

    def get_all(self, skip: int = 0, limit: int = 10):#skip = le min
        statement = select(Zone).order_by(Zone.id).offset(skip).limit(limit)

        return self.db.scalars(statement).all()#execution du requete => list


    def delete(self, zone: Zone):
        self.db.delete(zone)
        self.db.commit()

