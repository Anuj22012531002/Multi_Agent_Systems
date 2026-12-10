from rag.document_loader import load_synthetic_documents
from rag.embeddings import get_embedding_model
from rag.vectore_store import create_vector_store
from rag.retriever import retrieve_documents
from tools.PubMed import search_pubmed


def run_search_agent(query):

    # Load synthetic documents
    documents = load_synthetic_documents(
        "data/synthetic_clinical_abstracts.json"
    )

    # Create embedding model
    embeddings = get_embedding_model()

    # Create FAISS vector store
    vector_store = create_vector_store(
        documents,
        embeddings
    )

    # Retrieve all 8 synthetic studies
    synthetic_results = retrieve_documents(
        vector_store,
        query,
        k=8
    )

    # Search real studies from PubMed
    real_results = search_pubmed(
        query,
        max_results=5
    )

    # Prepare synthetic results
    formatted_synthetic = []

    for doc in synthetic_results:

        formatted_synthetic.append({
            "record_id": doc.metadata["record_id"],
            "title": doc.metadata["title"],
            "publication_year": doc.metadata["publication_year"],
            "abstract": doc.page_content,
            "source_type": "synthetic"
        })

    # Normalize PubMed records
    formatted_real = []

    for article in real_results:

        article["record_id"] = article["pmid"]
        formatted_real.append(article)

    return {
        "synthetic_studies": formatted_synthetic,
        "real_studies": formatted_real
    }
