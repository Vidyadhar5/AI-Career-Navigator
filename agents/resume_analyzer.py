import re


class ResumeAnalyzerAgent:
    TECH_SKILLS = [
        "Python", "Java", "JavaScript", "TypeScript", "C++", "SQL", "HTML", "CSS",
        "React", "Node.js", "Flask", "Django", "Git", "Docker", "AWS", "Azure",
        "Machine Learning", "Data Analysis", "Pandas", "TensorFlow", "PyTorch",
        "Excel", "Power BI", "Tableau", "Figma", "Linux", "REST APIs", "PostgreSQL",
        "MongoDB", "Kubernetes", "Cybersecurity", "Cloud Computing",
    ]
    SOFT_SKILLS = [
        "communication", "leadership", "teamwork", "problem solving", "adaptability",
        "time management", "critical thinking", "collaboration", "creativity",
        "presentation", "research", "organization",
    ]
    EDUCATION_TERMS = [
        "bachelor", "b.tech", "b.e.", "bsc", "b.sc", "master", "m.tech", "m.sc",
        "associate", "diploma", "phd", "university", "college",
    ]

    def analyze(self, resume_text, student=None):
        text = resume_text[:50000]
        lower = text.lower()
        technical = [skill for skill in self.TECH_SKILLS if skill.lower() in lower]
        soft = [skill.title() for skill in self.SOFT_SKILLS if skill in lower]
        education_lines = [
            line.strip() for line in text.splitlines()
            if any(term in line.lower() for term in self.EDUCATION_TERMS)
        ][:4]
        experience = re.findall(
            r"\b(?:intern(?:ship)?|(?:work\s+)?experience|(?:19|20)\d{2}\s*[-–]\s*(?:present|(?:19|20)\d{2}))\b",
            lower,
        )
        projects = len(re.findall(r"\b(?:project|built|developed|implemented)\b", lower))

        strengths = []
        if technical:
            strengths.append(f"Demonstrates {len(technical)} in-demand technical skill(s).")
        if projects:
            strengths.append(f"Shows hands-on initiative through {projects} project/build reference(s).")
        if soft:
            strengths.append("Highlights transferable strengths: " + ", ".join(soft[:3]) + ".")
        if not strengths:
            strengths.append("A clear starting profile is available to build on with focused projects.")

        weaknesses = []
        if not technical:
            weaknesses.append("Add specific technical tools or methods to make your profile easier to match.")
        if not projects:
            weaknesses.append("Include 1–2 measurable projects that show how you apply your skills.")
        if not education_lines and not (student or {}).get("education"):
            weaknesses.append("Add your education or relevant coursework to strengthen role matching.")
        if len(weaknesses) == 0:
            weaknesses.append("Add measurable outcomes and links to work to make your evidence stronger.")

        return {
            "technical_skills": technical,
            "soft_skills": soft,
            "education": (student or {}).get("education") or (education_lines[0] if education_lines else "Not specified"),
            "education_details": education_lines,
            "experience": "Experience or internship mentioned" if experience else "Early-career / student profile",
            "experience_level": (student or {}).get("experience_level", "student"),
            "interests": (student or {}).get("interests", ""),
            "project_references": projects,
            "strengths": strengths,
            "weaknesses": weaknesses,
        }
