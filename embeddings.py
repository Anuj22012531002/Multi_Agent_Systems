from langchain_community.embeddings import (HuggingFaceEmbeddings)
from langchain_google_genai import embeddings

def get_embedding_model():
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    return embeddings