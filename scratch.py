from src.ingestion.arxiv_client import (
    search_raw, print_papers, parse_entries, download_pdf)
import xml.etree.ElementTree as ET
from pathlib import Path
from src.ingestion.pdf_parser import (
    inspect_blocks, naive_extract_text, order_blocks_for_reading, 
    SECTION_HEADING_PATTERN, split_into_sections, parse_pdf)
import fitz
from src.ingestion.paper_store import (
    create_database, insert_paper, get_pending_papers, update_status)


xml = search_raw('abs:"retrieval augmented generation"', max_results=2)
#print_papers(xml)

root = ET.fromstring(xml)
first_entry = root.findall(f"{{http://www.w3.org/2005/Atom}}entry")[0]
raw_title = first_entry.findtext("{http://www.w3.org/2005/Atom}title")
#print(repr(raw_title))


raw_abstract = first_entry.findtext("{http://www.w3.org/2005/Atom}summary")
#print(repr(raw_abstract))



xml = search_raw('abs:"retrieval augmented generation"', max_results=2)
papers = parse_entries(xml)

#for p in papers:
#    print(p)


xml = search_raw('abs:"retrieval augmented generation"', max_results=2)
papers = parse_entries(xml)

#for p in papers:
    #print(p)
    #print(p.tite1) 
    #print("---")

first_paper = papers[0]
saved_path = download_pdf(first_paper, Path("data/raw/pdfs"))
#print("Saved to:", saved_path)


text = naive_extract_text("data/raw/pdfs/2512.17194v1.pdf")
#print(text[2000:5000])

#inspect_blocks("data/raw/pdfs/2512.17194v1.pdf", page_number=1)

doc = fitz.open("data/raw/pdfs/2512.17194v1.pdf")
page = doc[0] 
blocks = page.get_text("blocks")
blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]  # keep only non-empty text blocks

ordered = order_blocks_for_reading(blocks, page.rect.width)

#for b in ordered:
    #print(b[4][:80])
    #print("---")

#doc.close()


test_blocks = [
    "Abstract",
    "Introduction",
    "RELATED WORK",
    "In this section we introduce a new method for retrieval.",
    "Method",
    "The results are shown in Table 2.",
    "1 Introduction",
    "4. Experiments",
]

#for block in test_blocks:
#    match = SECTION_HEADING_PATTERN.match(block.strip())
    #print(f"{block!r:65} -> {'HEADING' if match else 'not a heading'}")


"""doc = fitz.open("data/raw/pdfs/2512.17194v1.pdf")
page = doc[0]
blocks = page.get_text("blocks")
blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]

ordered = order_blocks_for_reading(blocks, page.rect.width)
block_texts = [b[4] for b in ordered]  # split_into_sections expects plain strings, not full block tuples

sections = split_into_sections(block_texts)

for s in sections:
    print("HEADING:", s.heading)
    print("TEXT:", s.text[:150])
    print("===")

doc.close()


for t in block_texts:
    print(repr(t[:50]))


#test = "Introduction\nIn recent years, multi-modal large language models..."
#parts = test.split("\n", maxsplit=1)
#print(parts)
#print(len(parts))


result = parse_pdf("data/raw/pdfs/2512.17194v1.pdf")

print("num_pages:", result.num_pages)
print("num_sections:", len(result.sections))
print("full_text length:", len(result.full_text))
print()

for s in result.sections:
    print("HEADING:", s.heading, "| length:", len(s.text))



create_database("data/processed/papers.db")

xml = search_raw('abs:"retrieval augmented generation"', max_results=2)
papers = parse_entries(xml)

for paper in papers:
    insert_paper(
        "data/processed/papers.db",
        arxiv_id=paper.arxiv_id,
        title=paper.title,
        abstract=paper.abstract,
        pdf_url=paper.pdf_url,
    )

print("Inserted", len(papers), "papers")



pending = get_pending_papers("data/processed/papers.db")
print(pending)
"""


update_status("data/processed/papers.db", "2512.17194v1", "downloaded")

pending = get_pending_papers("data/processed/papers.db")
print(pending)