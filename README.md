# AI CV Evaluator Engine

A FastAPI project that allows uploading CVs (PDFs) to generate **static analysis** (technology score, years of experience, education extraction), **dynamic analysis** (job fit score, XGBoost salary prediction) and **Gemini-based ATS evaluation**.

The front-end is a single page (`templates/wow.html`) served through FastAPI.


*** Example CV to test engine is provided as CVVV.pdf ***


---
<img width="1272" height="1267" alt="image" src="https://github.com/user-attachments/assets/5fac9815-0d8b-4d94-bd00-caa410bb74b2" />
<img width="1276" height="1264" alt="image" src="https://github.com/user-attachments/assets/ee2109b6-bee0-4595-ae68-d7db0ea0cd7d" />
<img width="1261" height="1270" alt="image" src="https://github.com/user-attachments/assets/be7f30aa-94af-4d52-95a1-84c49248228e" />
<img width="1262" height="1264" alt="image" src="https://github.com/user-attachments/assets/6d1fb29c-0d4f-4cfc-b497-7b9bdb208efa" />

## ✨ Features

**Static Analysis (CV_Engine_Static)**
- PDF text extraction (PyMuPDF / `fitz`)
- Section detection: Experience, Skills, Education, Projects (Regex)
- Technology scoring: weighted calculation based on `CE_tech_weights.py` dictionary
- Experience years calculation: difference from year ranges
- Education extraction: degree/field/university/GPA regex
- Simple composite score: `tech_score + exp_score + gpa_score` (100 ceiling)

**Dynamic Analysis (CV_Engine_Dynamic)**
- **Job fit**: **TF-IDF + cosine similarity** between CV content and **job description text**
- **Salary prediction**: XGBoost regression using `xgb_salary_model.pkl` and `xgb_salary_features.pkl`
- **Gemini (optional)**: ATS compatibility, technologies, strengths/weaknesses, recommendations — _JSON output_

**Frontend**
- Elegant single page: Upload PDF, paste job description → See scores and details instantly
- Renders Gemini responses as **beautiful cards** (cleans code-fence and escape characters)

---

## 📁 Project Structure

```
.
├── CV_engine.py
├── CE_tech_weights.py
├── veryfastapi.py
├── requirements.txt
├── xgb_salary_model.pkl          # (trained model)
├── xgb_salary_features.pkl       # (column list for model)
├── gemini_api_key.txt            # (optional - local/development)
└── templates/
    └── wow.html
```

> `templates/wow.html` **must** be copied to the image or mounted as a volume.

---

## 🧰 Prerequisites

- Python 3.11
- Docker & Docker Desktop (optional but recommended)

---

## 🧪 Local Development

### 1. Virtual Environment (optional but recommended)
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

If you get form upload errors:
```bash
pip install python-multipart
```

### 3. (Optional) Set up Gemini API Key

**Option A – Environment Variable**
Set `GEMINI_API_KEY`:

Windows PowerShell:
```powershell
$env:GEMINI_API_KEY = "YOUR_KEY"
```

macOS/Linux:
```bash
export GEMINI_API_KEY="YOUR_KEY"
```

**Option B – File**
Create `gemini_api_key.txt` in project root:
```
YOUR_KEY
```

If no key is provided, Gemini analysis is gracefully disabled; static analysis + job fit + salary prediction continue to work.

### 4. Start the Server
```bash
uvicorn veryfastapi:app --host 0.0.0.0 --port 8000 --reload
```

Visit: http://localhost:8000/

---

## 🤖 Gemini Integration (Free Model Preference)

Gemini calls are optional in the code. If no key is provided:
```json
{"error": "No API Key provided. Gemini API is not configured properly."}
```

**Model Selection:**
- Default: `"gemini-2.0-flash"` (fast and cost-effective)
- Alternative free/trial models can be changed in the code


---

## 📈 XGBoost Salary Model

The project expects two files for inference:
- `xgb_salary_model.pkl`
- `xgb_salary_features.pkl`

You need to train and save these with your dataset. Example training flow:



---

## 🧮 Job Fit Analysis

CV content + job description → TfidfVectorizer → cosine_similarity → % match




---

## 🖼️ Frontend (wow.html)

- PDF upload interface
- Job description text area
- Static/dynamic score display
- Gemini analysis cards (ATS, strengths, weaknesses, suggestions)

---

## 🐳 Docker Deployment

### Build and Run
```bash
docker build -t my-cv-app .
docker run -p 12000:8000 my-cv-app
```

Visit: http://localhost:12000/




---

## 🔐 Security Considerations

- Maximum PDF size: 10MB
- Don't commit API keys to version control
- For production: use HTTPS, reverse proxy, and antivirus scanning

---

## 📋 Requirements.txt

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
PyMuPDF==1.23.8
pandas==2.1.3
scikit-learn==1.3.2
xgboost==2.0.2
joblib==1.3.2
google-generativeai==0.3.2
jinja2==3.1.2
```


## 🚀 Getting Started Quick Guide

1. **Clone and setup**:
   ```bash
   git clone <your-repo>
   cd cv-evaluator-engine
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. **Set API key** (optional):
   ```bash
   export GEMINI_API_KEY="your-key-here"
   ```

3. **Run**:
   ```bash
   uvicorn veryfastapi:app --reload
   ```

4. **Test**: Upload a CV and job description at http://localhost:8000

That's it! Your CV evaluator is ready to analyze resumes and provide intelligent insights.
