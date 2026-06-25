import fitz
import re
from dataclasses import dataclass

@dataclass
class Section:
    heading: str
    text: str

@dataclass
class ParsedPaper:
    source_path: str
    full_text: str
    sections: list[Section]
    num_pages: int

def naive_extract_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    doc.close()
    return full_text

def inspect_blocks(pdf_path: str, page_number: int = 1) -> None:
    """Print the raw blocks (with coordinates)"""
    doc = fitz.open(pdf_path)
    page = doc[page_number]
    blocks = page.get_text("blocks")

    for b in blocks:
        x0, y0, x1, y1, text, block_no, block_type = b
        print(f"x0={x0:.0f} y0={y0:.0f} x1={x1:.0f} y1={y1:.0f}")
        print(repr(text[:60]))
        print("---")

    doc.close()


def split_by_column(blocks, page_width): 
    """Split blocks into left and right lists based on x0.""" 
    midpoint = page_width / 2 
    left = [] 
    right = [] 
    
    for block in blocks: 
        x0 = block 
        if x0 < midpoint: 
            left.append(block) 
        else: 
            right.append(block) 
    return left, right

def split_by_column(blocks, page_width):
    """Split blocks into left, right, and full-width groups based on x0/width."""
    midpoint = page_width / 2
    full_width_threshold = page_width * 0.7

    left = []
    right = []
    full_width = []

    for block in blocks:
        x0 = block[0]
        x1 = block[2]
        width = x1 - x0

        if width > full_width_threshold:
            full_width.append(block)
        elif x0 < midpoint:
            left.append(block)
        else:
            right.append(block)

    return left, right, full_width


def order_blocks_for_reading(blocks, page_width):
    """ordering text blocks for reading"""
    midpoint = page_width / 2
    full_width_threshold = page_width * 0.7

    left = []
    right = []
    full_width = []

    for block in blocks:
        x0 = block[0]
        x1 = block[2]
        width = x1 - x0

        if width > full_width_threshold:
            full_width.append(block)
        elif x0 < midpoint:
            left.append(block)
        else:
            right.append(block)

    sorted_left = sorted(left, key=lambda b: b[1])
    sorted_right = sorted(right, key=lambda b: b[1])

    return full_width + sorted_left + sorted_right

SECTION_HEADING_PATTERN = re.compile(
    r"^(?:\d{1,2}[\.\)]?\s+)?"
    r"(abstract|introduction|related work|method|methodology|"
    r"experiments|results|discussion|conclusion|references)$",
    re.IGNORECASE,
)

def split_into_sections(blocks):
    """Group ordered text blocks into labeled sections based on detected headings."""
    sections = []
    current_heading = "preamble"
    current_lines = []

    for block in blocks:
        block_text = block.strip()
        parts = block_text.split("\n", 1)
        first_line = parts[0]
        rest = parts[1] if len(parts) > 1 else ""


        if SECTION_HEADING_PATTERN.match(first_line):
            if current_lines:
                sections.append(Section(
                    heading=current_heading,
                    text="\n".join(current_lines)
                ))
            current_heading = first_line

            if rest:
                current_lines = [rest]
            else:
                current_lines = []
        else:
            current_lines.append(block_text)

    if current_lines:
        sections.append(Section(
            heading=current_heading,
            text="\n".join(current_lines)
        ))

    return sections

def parse_pdf(pdf_path: str) -> ParsedPaper:
    doc = fitz.open(pdf_path)
    all_block_text = []

    for page in doc:
        blocks = page.get_text("blocks")
        text_blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]

        ordered_blocks = order_blocks_for_reading(text_blocks,
                                                  page.rect.width)
        page_text = [b[4] for b in ordered_blocks] 

        all_block_text.extend(page_text)

    num_pages = doc.page_count
    doc.close()

    full_text = "\n".join(all_block_text)

    sections = split_into_sections(all_block_text)
    
    return ParsedPaper(
        source_path=str(pdf_path),
        full_text=full_text,
        sections=sections,
        num_pages=num_pages,
    )