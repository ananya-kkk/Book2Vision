from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import tempfile
import shutil
from typing import List, Dict, Any
from pypdf import PdfReader
import pdfplumber
import importlib.util
from fastapi import Body

from services.text_cleaner import TextCleaner
from services.summarizer import VisualSummarizer
from services.scene_extractor import SceneExtractor

# Initialize service instances
text_cleaner = TextCleaner()
summarizer = VisualSummarizer()
scene_extractor = SceneExtractor()

app = FastAPI(
    title="PDF to Visual Story API",
    description="API for uploading PDFs and extracting text page-by-page",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)
TEMP_DIR = tempfile.gettempdir()

def validate_pdf_file(file: UploadFile)->None:
    if not file.filename.tolower().endswith(".pdf"):
        raise HTTPException(status_code = 400 , 
        detail = "Invalid file type"
        )

    if file.content_type != "application/pdf":  #prevents renamed files 
        raise HTTPException(
            status_code=400,
            detail="Invalid content type. File must be a PDF."
        )

def extract_text_from_pdf(file_path: str)-> List[Dict[str , Any]]:
    pages_data = []
    try:
        with pdfplumber.open(file_path) as pdf:
            if len(pdf.pages) ==0:
                raise HTTPException(
                    status_code = 400,
                    detail = "no pages found"
                )
            for page_num , page in enumerate(pdf.pages , start =1):
                text = page.extract_text()

                if text is None:
                    text = ""
                text = text.strip()

                pages_data.append({
                        "page_number": page_num,
                        "content": text
                    })
                has_content = any(page["content"] for page in pages_data)
                
                if not has_content:
                    raise HTTPException(
                        status_code=400,
                        detail="PDF appears to be scanned or contains no extractable text. "
                               "Scanned PDFs are not supported in Phase 1."
                    )
    except HTTPException:
        raise
    except Exception as e:
        # Handle any other errors (corrupted PDF, permission issues, etc.)
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read PDF file. The file may be corrupted or password-protected. Error: {str(e)}"
        )

    return pages_data

@app.get("/")
def root():
    return {
        "message": "PDF to Visual Story API",
        "version": "1.0.0",
        "status": "active"
    }

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    temp_file_path = None
    try:
        validate_pdf_file(file)

        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix='.pdf',
            dir=TEMP_DIR
        )
        temp_file_path = temp_file.name
        with temp_file as f:
            shutil.copyfileobj(file.file, f)

            pages_data = extract_text_from_pdf(temp_file_path)
        
        # Prepare response
        response = {
            "filename": file.filename,
            "total_pages": len(pages_data),
            "pages": pages_data
        }
        
        return JSONResponse(content=response, status_code=200)
    
    except HTTPException:
        # Re-raise HTTP exceptions with their original status codes
        raise
    
    except Exception as e:
        # Catch-all for unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )
    finally:
        # Clean up: delete temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception as e:
                # Log error but don't fail the request
                print(f"Warning: Could not delete temporary file {temp_file_path}: {e}")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "pdf-story-api"
    }

@app.post("/process-text")
async def process_text(pages: List[Dict[str , Any]]= Body(...)):
    try:
        # Validate input
        if not pages:
            raise HTTPException(
                status_code=400,
                detail="No pages provided. Please provide extracted text from /upload-pdf endpoint."
            )
        
        # Validate page structure
        for page in pages:
            if "page_number" not in page or "content" not in page:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid page structure. Each page must have 'page_number' and 'content' fields."
                )
        
        # STEP 1: Clean text
        cleaned_pages = []
        for page in pages:
            cleaned_content = text_cleaner.clean_text(page["content"])
            cleaned_pages.append({
                "page_number": page["page_number"],
                "content": cleaned_content
            })
        
        # STEP 2: Generate summaries
        summarized_pages = []
        for page in cleaned_pages:
            summary = summarizer.summarize_page(page["content"])
            summarized_pages.append({
                "page_number": page["page_number"],
                "content": page["content"],
                "summary": summary
            })
        
        # STEP 3: Extract scenes
        processed_pages = []
        for page in summarized_pages:
            scenes = scene_extractor.extract_scenes(
                page["content"], 
                page["page_number"]
            )
            
            # Build final page structure
            processed_page = {
                "page_number": page["page_number"],
                "summary": page["summary"],
                "scenes": scenes
            }
            
            processed_pages.append(processed_page)
        
        # Prepare response
        response = {
            "total_pages": len(processed_pages),
            "processed_pages": processed_pages
        }
        
        return JSONResponse(content=response, status_code=200)
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except Exception as e:
        # Catch-all for unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred during text processing: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Auto-reload on code changes (development only)
    )