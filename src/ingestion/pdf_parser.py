import fitz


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