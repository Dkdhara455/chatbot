
import os, json
import pandas as pd
from PyPDF2 import PdfReader
from langchain.schema import Document as LC_Document
from langchain.vectorstores import Qdrant
from langchain.embeddings import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def load_doc(file_path: str):
    """Load PDF, CSV, JSON into a LangChain Document"""
    if file_path.endswith(".pdf"):
        text = "\n".join([p.extract_text() for p in PdfReader(file_path).pages])
        return LC_Document(page_content=text)
    elif file_path.endswith(".csv"):
        return LC_Document(page_content=pd.read_csv(file_path).to_string())
    elif file_path.endswith(".json"):
        return LC_Document(page_content=json.dumps(json.load(open(file_path))))
    return None

def build_vectorstore(docs):
    if not docs:
        return None
    return Qdrant.from_documents(docs, embedding=embedding_model, location=":memory:", collection_name="kb")
