class CareerRecommendationAgent:
    CAREERS = [
        {
            "id": "software-developer",
            "title": "Software Developer",
            "category": "Engineering",
            "description": "Design, build, and maintain software products used by people and businesses.",
            "required_skills": ["Python", "JavaScript", "Git", "SQL", "REST APIs", "Problem Solving"],
            "keywords": ["software", "web", "app", "coding", "backend", "frontend", "developer"],
            "salary": "$75k–$130k",
            "icon": "bi-code-slash",
        },
        {
            "id": "data-analyst",
            "title": "Data Analyst",
            "category": "Data & AI",
            "description": "Turn raw data into clear insights, reports, and evidence-based decisions.",
            "required_skills": ["SQL", "Python", "Excel", "Data Analysis", "Power BI", "Communication"],
            "keywords": ["data", "analytics", "research", "statistics", "insight", "business"],
            "salary": "$65k–$110k",
            "icon": "bi-bar-chart-line",
        },
        {
            "id": "machine-learning-engineer",
            "title": "Machine Learning Engineer",
            "category": "Data & AI",
            "description": "Build and deploy intelligent systems that learn from data and improve over time.",
            "required_skills": ["Python", "Machine Learning", "SQL", "Pandas", "TensorFlow", "Cloud Computing"],
            "keywords": ["ai", "machine learning", "artificial intelligence", "model", "data", "python"],
            "salary": "$95k–$160k",
            "icon": "bi-cpu",
        },
        {
            "id": "ux-ui-designer",
            "title": "UX/UI Designer",
            "category": "Design",
            "description": "Create intuitive, accessible digital experiences through research and visual design.",
            "required_skills": ["Figma", "Research", "Communication", "Creativity", "HTML", "CSS"],
            "keywords": ["design", "user", "creative", "visual", "experience", "figma"],
            "salary": "$70k–$120k",
            "icon": "bi-palette",
        },
        {
            "id": "cybersecurity-analyst",
            "title": "Cybersecurity Analyst",
            "category": "Security",
            "description": "Protect systems and data by identifying threats, monitoring activity, and reducing risk.",
            "required_skills": ["Linux", "Networking", "Cybersecurity", "Python", "Cloud Computing", "Critical Thinking"],
            "keywords": ["security", "cyber", "network", "risk", "linux", "protect"],
            "salary": "$80k–$135k",
            "icon": "bi-shield-check",
        },
        {
            "id": "cloud-engineer",
            "title": "Cloud Engineer",
            "category": "Infrastructure",
            "description": "Build reliable cloud platforms and automate secure, scalable infrastructure.",
            "required_skills": ["AWS", "Docker", "Linux", "Cloud Computing", "Python", "Kubernetes"],
            "keywords": ["cloud", "infrastructure", "devops", "systems", "aws", "platform"],
            "salary": "$90k–$150k",
            "icon": "bi-cloud",
        },
        {
            "id": "product-manager",
            "title": "Product Manager",
            "category": "Product",
            "description": "Connect customer needs, business goals, and engineering to guide product direction.",
            "required_skills": ["Communication", "Research", "Problem Solving", "Data Analysis", "Leadership", "Organization"],
            "keywords": ["product", "leadership", "business", "strategy", "communication"],
            "salary": "$85k–$145k",
            "icon": "bi-compass",
        },
    ]

    def recommend(self, profile, student=None):
        skills = {skill.lower() for skill in profile["technical_skills"] + profile["soft_skills"]}
        interests = " ".join(
            [profile.get("interests", ""), (student or {}).get("interests", "")]
        ).lower()
        scored = []
        for career in self.CAREERS:
            required = [skill.lower() for skill in career["required_skills"]]
            matched = sum(skill in skills for skill in required)
            keyword_hits = sum(keyword in interests for keyword in career["keywords"])
            score = 42 + (matched / len(required) * 42) + min(keyword_hits * 4, 12)
            if not interests and not skills:
                score = 55
            scored.append(
                {
                    **career,
                    "suitability": min(96, max(48, round(score))),
                    "matched_skills": [
                        skill for skill in career["required_skills"] if skill.lower() in skills
                    ],
                    "required_skills": career["required_skills"],
                }
            )
        scored.sort(key=lambda career: (-career["suitability"], career["title"]))
        return scored[:5]
