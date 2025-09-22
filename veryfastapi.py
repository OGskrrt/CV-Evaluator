from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os
from pathlib import Path
import traceback
import json
from CV_engine import CV_Engine_Dynamic, CV_Engine_Static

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
cv_engine_dynamic_results = {}

@app.post("/analyze")
async def analyze_cv(file: UploadFile = File(...), position_text: str = Form(None)):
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
            ############ ALL CV ANALYSIS PIPELINE HERE ############
            # Get static analysis results
            cv_engine_static = CV_Engine_Static(tmp_file_path)
            results = cv_engine_static.return_all()

            # Get AI, xgboost and vector compare analysis results
            cv_engine_dynamic = CV_Engine_Dynamic(
                cv_text=results["CV_text"],
                position_text=position_text,
                tech_score=results["Tech_score"],
                tech_count=results["Tech_count"],
                exp_years=results["Exp_years"],
                degree_level=results["Education_data"]["degrees"][0] if results["Education_data"]["degrees"] else "none",
                field_of_study=results["Education_data"]["fields"][0] if results["Education_data"]["fields"] else "Other"
            )
            dynamic_results = cv_engine_dynamic.return_dynamic()

            # Return results to HTML Page
            return JSONResponse(content={
                "success": True,
                "results": results,
                "dynamic_results": dynamic_results
            })

        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)