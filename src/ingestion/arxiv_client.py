import requests

ARXIV_API_URL = "http://export.arxiv.org/api/query"


def search_raw(query: str, max_results: int = 5) -> str:
    """Make one request to the arXiv API and return the raw XML text."""
    params = {
        "search_query": query,
        "max_results": max_results,
    }
    response = requests.get(ARXIV_API_URL, params=params, timeout=30)
    response.raise_for_status()
    return response.text