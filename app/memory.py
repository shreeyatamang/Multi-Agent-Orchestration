import chromadb

client = chromadb.PersistentClient(path="chroma_data")
reports = client.get_or_create_collection("reports")


def save_report(task, report):
    reports.add(
        ids=[str(reports.count() + 1)],
        documents=[report],
        metadatas=[{"task": task}],
    )


def find_similar(task, n=2, max_distance=1.0):
    if reports.count() == 0:
        return []
    result = reports.query(query_texts=[task], n_results=n)
    docs = result["documents"][0]
    distances = result["distances"][0]
    return [d for d, dist in zip(docs, distances) if dist < max_distance]