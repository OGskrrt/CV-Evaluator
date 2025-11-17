import fitz
import re
import joblib
import pandas as pd
import CE_tech_weights as t_w
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import xgboost as xgb


class CV_Engine_Static:
    def __init__(self, pdf_file):
        # Init and Static Analysis pipeline here. 
        self.pdf_file = pdf_file
        # Extract text from PDF
        self.cv_text = self.extract_text()
        # Experience text extraction
        self.exp_sections = self.exp_section_text(self.cv_text)
        # Skills text extraction
        self.skills_sections = self.skills(self.cv_text)
        # Education text extraction
        self.education_sections = self.education(self.cv_text)
        # Projects text extraction
        self.projects_sections = self.projects(self.cv_text)
        # Calculate Tech Score, Tech Count, Experience Years, Education Data and CV Static Score
        self.tech_score, self.tech_count = self.call_tech_score(self.cv_text)
        self.exp_years = self.call_exp_years(self.cv_text, self.exp_sections)
        self.education_data = self.education_info(self.education_sections)
        self.CV_score_static = self.simple_score(self.tech_score, self.exp_years, self.education_data)

    def extract_text(self):
        doc = fitz.open(self.pdf_file)
        cv_text = ""
        for page in doc:
            cv_text += page.get_text()

        #print(f"Extracted {len(cv_text)} characters from the CV.")
        return cv_text
    
    def exp_section_text(self, cv_text):
        exp_sections = re.findall(
        r'\b(Experience|EXPERIENCE|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|Jobs?|JOBS?)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)', 
        cv_text, re.DOTALL
        )

        filtered_exp_sections = []
        for title, content, rest in exp_sections:
            section_text = f"{title} {content}"
            if not re.search(r"(volunteer|Volunteer|VOLUNTEER|volunteering|Volunteering|VOLUNTEERING|voluntary|Voluntary|VOLUNTARY)", section_text):
                filtered_exp_sections.append((title, content, rest))

        return filtered_exp_sections
    
    def skills(self, cv_text):
        skills_sections = re.findall(
            r'\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Positions|POSITIONS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)',
            cv_text,
            re.DOTALL
        )

        clean_sections = []
        for title, content, _ in skills_sections:
            clean_title = re.sub(r'[^\w\s]', '', title).strip()
            clean_sections.append((clean_title, content))

        return clean_sections

    def education(self, cv_text):
        education_sections = re.findall(
            r'\b(Education|EDUCATION|Academic|ACADEMIC|School|SCHOOL|Studies|STUDIES)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)',
            cv_text,
            re.DOTALL
        )
        return education_sections
    
    def projects(self, cv_text):
        projects_sections = re.findall(
            r'\b(Projects|PROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)',
            cv_text,
            re.DOTALL
        )
        return projects_sections
    
    def call_tech_score(self, cv_text):
        candi_tech = {}
        cv_text_lower = cv_text.lower()

        for category, keywords in t_w.CE_TECHNOLOGIES.items():
            candi_tech[category] = []
            for keyword, weight in keywords.items():
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, cv_text_lower, re.IGNORECASE):
                    candi_tech[category].append(keyword)

        raw_score = 0
        for category, found_skills in candi_tech.items():
            for skill in found_skills:
                raw_score += t_w.CE_TECHNOLOGIES[category].get(skill.lower(), 0)

        raw_score = min(raw_score, 200)
        tech_score = raw_score / 4

        tech_count = sum(len(v) for v in candi_tech.values())

        return tech_score, tech_count

    def call_exp_years(self, cv_text, exp_sections):
        all_text = ' '.join([content for title, content, _ in exp_sections])

        exp_years = 0

        years = re.findall(r'\b(20\d{2})\b', all_text)
        two_digit_years = re.findall(r"'\d{2}", all_text)

        for y in two_digit_years:
            yy = int(y.strip("'"))
            if yy <= 30:   
                years.append(str(2000 + yy))
            else:         
                years.append(str(1900 + yy))

        if len(years) < 2:
            exp_years = 0
        else:
            years = [int(y) for y in set(years)]
            years.sort()
            exp_years = years[-1] - years[0]

        return exp_years
    
    def education_info(self, education_sections):
        all_text = ' '.join([content for title, content, _ in education_sections])

        degrees = re.findall(r'Bachelor of Science|Bachelor of Arts|Bachelor of Engineering|Bachelor of Technology|Master of Science|Master of Arts|Master of Engineering|Master of Business Administration|Doctor of Philosophy|Doctor of Medicine|PhD|Ph\.D|MBA|BSc|MSc|BS|MS|MA|MEng|BTech|MTech|BE|ME|Associate Degree|Diploma|Certificate', all_text)

        uni_names = re.findall(r'([A-Za-z]+(?:\s+\d+\s+[A-Za-z]+)*)\s+University', all_text, re.IGNORECASE)

        fields = re.findall(r'Computer Engineering|Computer Science|Software Engineering|Information Technology|Data Science|Electrical Engineering|Mechanical Engineering|Civil Engineering|Mathematics|Statistics|Physics|Chemistry|Biology|Economics|Finance|Business|Medicine|Law|Psychology|Philosophy|Engineering', all_text, re.IGNORECASE)

        gpa = re.findall(r'GPA:?\s*(\d\.\d{1,2})|(\d\.\d{1,2})\s*\/\s*4\.0|(\d{1,2}\.\d{1,2})\s*\/\s*100', all_text, re.IGNORECASE)

        years = re.findall(r'\b(19\d{2}|20\d{2})\b', all_text)

        return {
            'degrees': list(set(degrees)),
            'universities': list(set(uni_names)),
            'fields': list(set(fields)),
            'gpa': [g for group in gpa for g in group if g],
            'years': sorted(set(years))
        }

    def simple_score(self, tech_score, exp_years, education_data):

        exp_score = min((exp_years / 10) * 30, 30)

        gpa_score = 0
        gpa_values = education_data.get("gpa", [])
        if gpa_values:
            try:
                gpa = float(gpa_values[0])
                if gpa > 4.0:  # Convert from 100-point scale to 4.0 scale
                    gpa = gpa / 25.0
                gpa_score = min((gpa / 4.0) * 20, 20)
            except (ValueError, TypeError, IndexError):
                gpa_score = 0

        # --- Final Score ---
        score = tech_score + exp_score + gpa_score
        return round(min(score, 100), 1)
    
    def return_all(self):
        #print("Returning all extracted data and scores.")
        #print(f"Tech Score: {self.tech_score}, Tech Count: {self.tech_count}, Experience Years: {self.exp_years}, Education Data: {self.education_data}, CV Score Static: {self.CV_score_static}")
        return {
            "CV_text": self.cv_text,
            "Experience_sections": self.exp_sections,
            "Skills_sections": self.skills_sections,
            "Education_sections": self.education_sections,
            "Projects_sections": self.projects_sections,
            "Tech_score": self.tech_score,   # float
            "Tech_count": self.tech_count,   # int
            "Exp_years": self.exp_years,
            "Education_data": self.education_data,
            "CV_score_static": self.CV_score_static
        }


## Dynamic Analysis Pipeline Here
## Gemini, XGBoost, Vector Similarity
import os

# Try environment variable first, then fall back to file
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY and os.path.exists("gemini_api_key.txt"):
    with open("gemini_api_key.txt", "r") as f:
        API_KEY = f.read().strip()

if API_KEY:
    import google.generativeai as genai
    genai.configure(api_key=API_KEY)
    client = genai
    model = genai.GenerativeModel("gemini-1.5-flash")
else:
    client = None
    model = None 

class CV_Engine_Dynamic:
    def __init__(self, cv_text, position_text, tech_score, tech_count, exp_years, degree_level, field_of_study):
        self.cv_text = cv_text
        # position description text from form
        self.position_text = position_text
        # other static analysis inputs for xgboost
        self.tech_score = tech_score
        self.tech_count = tech_count
        self.exp_years = exp_years
        self.degree_level = degree_level
        self.field_of_study = field_of_study
        # Compute Job Fit Score if position text is provided
        if position_text:
            self.job_fit_score = self.compute_job_fit(cv_text, position_text)

        # XGBoost Salary Prediction
        self.salary_prediction = self.get_salary_pred_xgboost(tech_score, tech_count, exp_years, degree_level, field_of_study)
        # Gemini CV Analysis
        self.gemini_analysis = self.get_gemini_analyze(cv_text)


    def compute_job_fit(self, cv_text, job_desc) -> float:
        exp_sections = " ".join([str(x) for x in self.exp_section_text(cv_text)])
        skills_sections = " ".join([str(x) for x in self.skills(cv_text)])
        education_sections = " ".join([str(x) for x in self.education(cv_text)])
        projects_sections = " ".join([str(x) for x in self.projects(cv_text)])

        text = " ".join([exp_sections, skills_sections, education_sections, projects_sections])

        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform([text, job_desc])

        sim = cosine_similarity(vectors[0], vectors[1])[0][0]
        return round(sim * 100, 2)


    def get_gemini_analyze(self, cv_text: str) -> dict:
        if client is None or model is None:
            return {"error": "No API Key provided. Gemini API is not configured properly."}

        prompt = f"""
        You are an expert career advisor and ATS (Applicant Tracking System) consultant.
        Carefully analyze the following CV:

        CV Content:
        {cv_text}

        Your tasks:
        1. Check if the CV is ATS-compatible (structure, keywords, formatting).
        2. Identify and list the main technologies and tools mentioned in the CV.
        3. Extract the candidate's strengths.
        4. Extract the candidate's weaknesses or missing points.
        5. Provide concrete, practical suggestions to improve this CV for job applications.

        Return your answer strictly in JSON format with the following keys:
        - ats_compatible (boolean)
        - technologies (list of strings)
        - strengths (list of strings)
        - weaknesses (list of strings)
        - suggestions (list of strings)
        """

        resp = model.generate_content(prompt)

        import json, re
        text = (resp.text or "").strip()
        text = re.sub(r"^```json\s*", "", text, flags=re.IGNORECASE).strip()
        text = re.sub(r"^```", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    
        text = text.replace("\\n", "\n").replace("\\t", "\t")

        if "{" in text and "}" in text:
            start = text.find("{")
            end = text.rfind("}")
            candidate = text[start:end + 1]
        else:
            candidate = text

        try:
            parsed = json.loads(candidate)
            return {
                "ats_compatible": bool(parsed.get("ats_compatible", False)),
                "technologies": list(parsed.get("technologies", [])),
                "strengths": list(parsed.get("strengths", [])),
                "weaknesses": list(parsed.get("weaknesses", [])),
                "suggestions": list(parsed.get("suggestions", [])),
            }
        except Exception:
            return {"raw_text": text}

        
    
    def get_salary_pred_xgboost(self, tech_score, tech_count, exp_years, degree_level, field_of_study):
        
        model = joblib.load("xgb_salary_model.pkl")
        features = joblib.load("xgb_salary_features.pkl")
        data = {
            "tech_score": [tech_score],
            "tech_count": [tech_count],
            "exp_years": [exp_years],
            "degree_level": [degree_level],
            "field_of_study": [field_of_study]
        }
        cv_df = pd.DataFrame(data)


        cv_df = pd.get_dummies(cv_df, columns=["degree_level", "field_of_study"], drop_first=False)
        for col in features:
            if col not in cv_df.columns:
                cv_df[col] = 0

        cv_df = cv_df[features]

        predicted_salary = model.predict(cv_df)[0]
        return float(predicted_salary) 
    
    def return_dynamic(self):
        result = {
            "Job_fit_score": getattr(self, 'job_fit_score', None),
            "Salary_prediction": self.salary_prediction,
            "Gemini_analysis": self.gemini_analysis
        }
        return result
    
    def exp_section_text(self, cv_text):
        exp_sections = re.findall(
        r'\b(Experience|EXPERIENCE|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|Jobs?|JOBS?)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)', 
        cv_text, re.DOTALL
        )

        filtered_exp_sections = []
        for title, content, rest in exp_sections:
            section_text = f"{title} {content}"
            if not re.search(r"(volunteer|Volunteer|VOLUNTEER|volunteering|Volunteering|VOLUNTEERING|voluntary|Voluntary|VOLUNTARY)", section_text):
                filtered_exp_sections.append((title, content, rest))

        return filtered_exp_sections
    
    def skills(self, cv_text):
        skills_sections = re.findall(
            r'\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Positions|POSITIONS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)',
            cv_text,
            re.DOTALL
        )

        clean_sections = []
        for title, content, _ in skills_sections:
            clean_title = re.sub(r'[^\w\s]', '', title).strip()
            clean_sections.append((clean_title, content))

        return clean_sections

    def education(self, cv_text):
        education_sections = re.findall(
            r'\b(Education|EDUCATION|Academic|ACADEMIC|School|SCHOOL|Studies|STUDIES)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)',
            cv_text,
            re.DOTALL
        )
        return education_sections
    
    def projects(self, cv_text):
        projects_sections = re.findall(
            r'\b(Projects|PROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b(.*?)(?=\b(Skills|SKILLS|Technical Skills|TECHNICAL SKILLS|Technologies|TECHNOLOGIES|Positions|POSITIONS|Programming|PROGRAMMING|Competencies|COMPETENCIES|Expertise|EXPERTISE|Tools|TOOLS|Softwares|SOFTWARES|Languages|LANGUAGES|Frameworks|FRAMEWORKS|Experience|EXPERIENCE|Education|EDUCATION|Projects|PROJECTS|References|REFERENCES|Contact|CONTACT|Experience and Internship|EXPERIENCE AND INTERNSHIP|Work|WORK|Employment|EMPLOYMENT|Professional|PROFESSIONAL|Career|CAREER|JobsProjects|JOBSPROJECTS|Personal Projects|PERSONAL PROJECTS|Academic Projects|ACADEMIC PROJECTS|Portfolio|PORTFOLIO|Work Projects|WORK PROJECTS|Professional Projects|PROFESSIONAL PROJECTS|Key Projects|KEY PROJECTS)\b|$)',
            cv_text,
            re.DOTALL
        )
        return projects_sections
    

            
    
        

