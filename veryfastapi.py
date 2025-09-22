from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os
from pathlib import Path
import traceback
import json
from CV_engine import CV_Engine_Static

ROOT_DIR = Path(__file__).resolve().parent
HTML_DIR = ROOT_DIR / "templates" / "wow.html"

app = FastAPI(title="CV Evaluator API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/templates", StaticFiles(directory=ROOT_DIR / "templates"), name="templates")

@app.get("/", response_class=FileResponse)
def home_page():
    return FileResponse(HTML_DIR)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "CV Evaluator API is running"}

cv_engine_static_results = {}

@app.post("/analyze")
async def analyze_cv(file: UploadFile = File(...)):
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        content = await file.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large. Maximum size is 10MB")

        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(content)
            tmp_file_path = tmp_file.name

        try:
            cv_engine = CV_Engine_Static(tmp_file_path)
            results = cv_engine.return_all()
            print("Analysis results:", results)

            return JSONResponse(content={
                "success": True,
                "results": results
            })

        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )




"""@app.get("/results.html", response_class=JSONResponse)
def results_page():
    global cv_engine_static_results

    if not cv_engine_static_results:
        return JSONResponse(
            content={"success": False, "error": "No results found! Please analyze a CV first."},
            status_code=404
        )

    return JSONResponse(content={"success": True, "results": cv_engine_static_results})"""



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)