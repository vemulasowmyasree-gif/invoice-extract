from pypdf import PdfReader

pdf_path = "supplies.pdf"

def extract_pdf_text(pdf_path):
    reader = PdfReader(pdf_path)

    extracted_text = ""

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text:
            extracted_text += text + "\n"

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found in the PDF"
        )

    return extracted_text

# print(extract_pdf_text(pdf_path))
