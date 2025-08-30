from sqlalchemy.orm import Session
from . import models, schemas

def create_document(db: Session, doc: schemas.DocumentCreate):
    db_doc = models.Document(filename=doc.filename, filetype=doc.filetype, filepath=doc.filepath)
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc

def get_all_documents(db: Session):
    return db.query(models.Document).all()
