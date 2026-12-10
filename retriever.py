def retrieve_documents(vector_store, query, k=5):

    results = vector_store.similarity_search(query, k=k)

    return results