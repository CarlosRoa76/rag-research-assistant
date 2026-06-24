from src.ingestion.arxiv_client import search_raw

xml = search_raw('abs:"retrieval augmented generation"', max_results=2)
print(xml)