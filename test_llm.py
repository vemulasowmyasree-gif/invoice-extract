from extract import extract_pdf_text
from llm import invoice
import json

pdf_path = "supplies.pdf"

text = extract_pdf_text(pdf_path)

result = invoice(text)

print("Invoice JSON Output:")
print(json.dumps(result, indent=4))
