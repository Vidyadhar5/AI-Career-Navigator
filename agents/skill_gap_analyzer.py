class SkillGapAnalysisAgent:
    LEVELS = {
        "Beginner": ["HTML", "CSS", "Git", "Excel", "Figma", "Communication", "Research", "Organization"],
        "Intermediate": ["Python", "JavaScript", "SQL", "REST APIs", "Data Analysis", "Power BI", "Docker", "Linux"],
        "Advanced": ["Machine Learning", "TensorFlow", "Kubernetes", "Cloud Computing", "AWS", "Cybersecurity"],
    }

    def analyze(self, profile, career):
        existing = {
            skill.lower() for skill in profile.get("technical_skills", []) + profile.get("soft_skills", [])
        }
        requirements = career["required_skills"]
        matched = [skill for skill in requirements if skill.lower() in existing]
        missing = [skill for skill in requirements if skill.lower() not in existing]
        categorized = {
            level: [skill for skill in missing if skill in skills]
            for level, skills in self.LEVELS.items()
        }
        categorized["Intermediate"] += [
            skill for skill in missing if all(skill not in values for values in self.LEVELS.values())
        ]
        return {
            "career_id": career["id"],
            "career_title": career["title"],
            "required_count": len(requirements),
            "matched_skills": matched,
            "missing_skills": missing,
            "by_level": categorized,
            "coverage": round(len(matched) / len(requirements) * 100) if requirements else 0,
            "summary": f"{len(matched)} of {len(requirements)} required skills currently identified",
        }
