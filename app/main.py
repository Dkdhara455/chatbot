from fastapi import FastAPI, UploadFile, File, Depends
from sqlalchemy.orm import Session
import shutil, os
from . import database, models, schemas, crud, utils, agent

models.Base.metadata.create_all(bind=database.engine)
app = FastAPI(title="LangChain ChatBot API")

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    save_path = f"data/{file.filename}"
    os.makedirs("data", exist_ok=True)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    doc_obj = schemas.DocumentCreate(filename=file.filename, filetype=file.filename.split('.')[-1], filepath=save_path)
    crud.create_document(db, doc_obj)
    
    # reload vectorstore
    all_docs = [utils.load_doc(d.filepath) for d in crud.get_all_documents(db)]
    agent.init_vectorstore([d for d in all_docs if d])
    
    return {"message": "File uploaded successfully!"}

@app.post("/query/")
def ask_query(req: schemas.QueryRequest):
    return {"response": agent.agent.run(req.query)}

@app.get("/documents/")
def list_documents(db: Session = Depends(database.get_db)):
    docs = crud.get_all_documents(db)
    return [{"id": d.id, "filename": d.filename, "filetype": d.filetype} for d in docs]
