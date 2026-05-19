import fitz  # PyMuPDF
import os

INPUT_PDF  = r"c:\Users\yuvab\OneDrive\Desktop\internship report suchitha.pdf"
OUTPUT_PDF = r"c:\Users\yuvab\OneDrive\Desktop\internship report redacted.pdf"

# All name/USN variants found across the document
TARGETS = [
    # Uppercase variants (title page, acknowledgement, certificate)
    "SHUCHITHA M Y NITHYASHREE",   # must come before shorter matches
    "SHUCHITHA M",
    "Y NITHYASHREE",
    "Y.NITHYASHREE",
    # Title-case variants (declaration, acknowledgement)
    "Shuchitha M",
    "Y Nithyashree",
    # USN variants
    "1RN19IS150",
    "1RN19IS181",
    "USN:1RN19IS150",
    "USN:1RN19IS181",
    "USN: 1RN19IS150",
    "USN: 1RN19IS181",
]

def redact_pdf(input_path: str, output_path: str) -> None:
    if not os.path.exists(input_path):
        print(f"ERROR: Input file not found: {input_path}")
        return

    doc = fitz.open(input_path)
    total_redactions = 0

    for page_num, page in enumerate(doc, start=1):
        page_hits = 0
        for target in TARGETS:
            # search_for returns a list of Rect objects (bounding boxes)
            hits = page.search_for(target, quads=False)
            for rect in hits:
                # Slightly expand the rect so no ink bleeds at the edges
                expanded = rect + fitz.Rect(-1, -2, 1, 2)
                page.add_redact_annot(expanded, fill=(1, 1, 1), text="")
                page_hits += 1

        if page_hits:
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
            print(f"  Page {page_num:>2}: {page_hits} redaction(s) applied")
            total_redactions += page_hits

    doc.save(output_path, garbage=4, deflate=True)
    doc.close()

    print(f"\nDone. {total_redactions} total redaction(s).")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    print(f"Processing: {INPUT_PDF}\n")
    redact_pdf(INPUT_PDF, OUTPUT_PDF)
