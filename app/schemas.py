from pydantic import BaseModel

class DocumentCreate(BaseModel):
    filename: str
    filetype: str
    filepath: str

class QueryRequest(BaseModel):
    query: str
