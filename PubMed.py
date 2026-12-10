import os
from Bio import Entrez,Medline
from dotenv import load_dotenv

load_dotenv()

def search_pubmed(query, max_results=5):

    email = os.getenv("NCBI_EMAIL")

    if not email:
        raise ValueError("NCBI_EMAIL is not set in the environment variables.")

    Entrez.email = email
    Entrez.tool = "ClinicalTrialScreener"




    # Search PubMEd
    search_handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)

    search_results = Entrez.read(search_handle)
    search_handle.close()

    pmids = search_results["IdList"]

    if not pmids:
        return[]


    # Fetch Research Records
    fetch_handle = Entrez.efetch(db = "pubmed", id=pmids, rettype="medline", retmode="text")

    records = list(Medline.parse(fetch_handle))
    fetch_handle.close()


    # Format result 
    articles = []

    for record in records:
        article = {
            "pmid": record.get("PMID", ""),
            "title": record.get("TI", ""),
            "abstract": record.get("AB", ""),
            "publication_year": record.get("DP", ""),
            "source_type": "real",
            "url":(
                "https://pubmed.ncbi.nlm.nih.gov/"+ record.get("PMID", "")+ "/"
            )
        }

        articles.append(article)

    return articles
