from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.exception_handlers import http_exception_handler
from pypdf.errors import PyPdfError
from starlette.exceptions import HTTPException as StarletteHTTPException

from extract import extract_pdf_text
from llm import extraction_prompt, invoice, summary_prompt


app = FastAPI()


@app.exception_handler(StarletteHTTPException)
async def invoice_upload_error(request: Request, exc: StarletteHTTPException):
    if (
        request.method == "POST"
        and request.url.path == app.url_path_for("process_invoice")
        and exc.status_code == 400
        and exc.detail in (
            "There was an error parsing the body",
            "Missing boundary in multipart.",
            "Invalid multipart data.",
        )
    ):
        exc = HTTPException(
            status_code=400,
            detail=(
                "Send the PDF as a multipart/form-data file field named 'file'. "
                "In Postman, select Body > form-data and remove any manually set "
                "Content-Type header so Postman can set the multipart boundary."
            ),
        )
    return await http_exception_handler(request, exc)


@app.post("/invoice")
def process_invoice(file: UploadFile = File(...)):
    if b"%PDF-" not in file.file.read(1024):
        raise HTTPException(status_code=415, detail="Upload a PDF file.")
    file.file.seek(0)

    try:
        text = extract_pdf_text(file.file)
    except PyPdfError as exc:
        raise HTTPException(status_code=422, detail="Could not read the PDF.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="No readable text found in the PDF.") from exc

    extracted_fields = invoice(text=text, prompt_type="extraction", prompt=extraction_prompt)
    
    summary = invoice(text=extracted_fields, prompt_type="summary", prompt=summary_prompt)
    return {"extracted_fields": extracted_fields, "summary": summary}
