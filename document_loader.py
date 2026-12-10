import json
from langchain_core.documents import Document

def load_synthetic_documents(file_path):

    #Load Json data
    with open(file_path, 'r', encoding='utf-8') as file:
        dataset = json.load(file)

    documents = []

    # Extract each research abstract
    for record in dataset["records"]:

        document = Document(
            page_content=record["abstract"],
            metadata={
                "record_id": record["record_id"],
                "title": record["title"],
                "publication_year": record["publication_year"],
                "source_type": "synthetic"
            }
        ) 

        documents.append(document)

    return documents    

