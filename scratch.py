from src.ingestion.arxiv_client import (
    search_raw, print_papers, parse_entries, download_pdf)
import xml.etree.ElementTree as ET
from pathlib import Path
from src.ingestion.pdf_parser import inspect_blocks, naive_extract_text, order_blocks_for_reading

import fitz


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
page = doc[0]  # same page where you saw the bug
blocks = page.get_text("blocks")
blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]  # keep only non-empty text blocks

ordered = order_blocks_for_reading(blocks, page.rect.width)

for b in ordered:
    print(b[4][:80])
    print("---")

doc.close()