import requests
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


ARXIV_API_URL = "http://export.arxiv.org/api/query"
ATOM_NS = "{http://www.w3.org/2005/Atom}"

@dataclass
class ArxivPaper:
    arxiv_id: str
    title: str
    abstract: str
    authors: list[str]
    pdf_url: str

def search_raw(query: str, max_results: int = 5) -> str:
    """Make one request to the arXiv API and return the raw XML text."""
    params = {
        "search_query": query,
        "max_results": max_results,
    }
    response = requests.get(ARXIV_API_URL, params=params, timeout=30)
    response.raise_for_status()
    return response.text

def print_papers(xml_text: str) -> None:
    """Parse the XML and print title + abstract + PDF link for each entry."""
    root = ET.fromstring(xml_text)
    entries = root.findall(f"{ATOM_NS}entry")

    for entry in entries:
        title = entry.findtext(f"{ATOM_NS}title")
        abstract = entry.findtext(f"{ATOM_NS}summary")

        pdf_url = None
        for link in entry.findall(f"{ATOM_NS}link"):
            if link.get("title") == "pdf":
                pdf_url = link.get("href")

        print("TITLE:", title)
        print("ABSTRACT:", abstract[:100], "...")
        print("PDF:", pdf_url)
        print("---")


def parse_entries(xml_text: str) -> list[ArxivPaper]:
    """Parse the XML into a list of plain dicts, one per paper."""
    root = ET.fromstring(xml_text)
    entries = root.findall(f"{ATOM_NS}entry")

    papers = []
    for entry in entries:
        title = entry.findtext(f"{ATOM_NS}title")
        abstract = entry.findtext(f"{ATOM_NS}summary")

        full_id = entry.findtext(f"{ATOM_NS}id")
        arxiv_id = full_id.split("/")[-1]

        authors = []
        for author in entry.findall(f"{ATOM_NS}author"):
            name = author.findtext(f"{ATOM_NS}name")
            authors.append(name)

        pdf_url = None
        for link in entry.findall(f"{ATOM_NS}link"):
            if link.get("title") == "pdf":
                pdf_url = link.get("href")

        papers.append(ArxivPaper(
            arxiv_id = arxiv_id,
            title = title,
            abstract = abstract,
            authors = authors,
            pdf_url = pdf_url,
        ))

    return papers

def download_pdf(paper: ArxivPaper, dest_dir: Path) -> Path:
    """Download one paper's PDF to dest_dir, named by its arxiv_id."""
    dest_dir.mkdir(parents=True, exist_ok=True)

    filename = paper.arxiv_id.replace("/", "_") + ".pdf"
    out_path = dest_dir / filename

    response = requests.get(paper.pdf_url, timeout=60)
    response.raise_for_status()
    out_path.write_bytes(response.content)

    return out_path