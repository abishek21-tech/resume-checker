from flask import Flask, render_template, request
import pdfplumber
import docx

app = Flask(__name__)

SKILLS_DB = [
    "python", "java", "django", "flask",
    "react", "node", "sql", "mysql",
    "postgresql", "git", "docker",
    "aws", "rest api", "html", "css",
    "javascript"
]

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text.lower()

def extract_text_from_docx(file):
    doc = docx.Document(file)
    text = ""
    for para in doc.paragraphs:
        text += para.text + " "
    return text.lower()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        resume = request.files["resume"]
        job_description = request.form["job_description"].lower()

        # Extract resume text
        if resume.filename.endswith(".pdf"):
            resume_text = extract_text_from_pdf(resume)
        elif resume.filename.endswith(".docx"):
            resume_text = extract_text_from_docx(resume)
        else:
            return "Unsupported file format"

        # Extract required skills from job description
        required_skills = [
            skill for skill in SKILLS_DB if skill in job_description
        ]

        matched = []
        missing = []

        for skill in required_skills:
            if skill in resume_text:
                matched.append(skill)
            else:
                missing.append(skill)

        if len(required_skills) == 0:
            match_percentage = 0
        else:
            match_percentage = round(
                (len(matched) / len(required_skills)) * 100, 2
            )

        return render_template(
            "index.html",
            matched=matched,
            missing=missing,
            match_percentage=match_percentage
        )

    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)