class LearningRoadmapAgent:
    def generate(self, profile, career, skill_gap):
        missing = skill_gap["missing_skills"]
        focus = missing or career["required_skills"]
        weekly_themes = [
            ("Build foundations", "Understand core concepts and set up your learning environment."),
            ("Practice with purpose", "Turn concepts into repeatable, hands-on skills."),
            ("Build a portfolio project", "Apply your skills to a realistic career-specific challenge."),
            ("Polish and present", "Improve, document, and confidently explain your work."),
        ]
        days_per_week = [7, 7, 7, 9]
        weeks = []
        for week_index, (theme, objective) in enumerate(weekly_themes):
            skill = focus[week_index % len(focus)]
            tasks = []
            daily_actions = [
                f"Explore the fundamentals of {skill} and write a 5-point learning note.",
                f"Follow a beginner-friendly {skill} tutorial and reproduce the key example.",
                f"Complete 3 small practice exercises using {skill}.",
                f"Apply {skill} to a mini challenge related to {career['title']}.",
                f"Review your work, note one blocker, and explain one concept aloud.",
                f"Create a small artifact that demonstrates your {skill} progress.",
                f"Reflect on the week and plan your next learning steps.",
            ]
            for day in range(1, days_per_week[week_index] + 1):
                task = daily_actions[(day - 1) % len(daily_actions)]
                task_id = f"w{week_index + 1}-d{day}"
                tasks.append(
                    {
                        "id": task_id,
                        "day": sum(days_per_week[:week_index]) + day,
                        "title": task,
                        "objective": f"Practice {skill} toward {career['title']}",
                        "done": False,
                    }
                )
            weeks.append(
                {
                    "week": week_index + 1,
                    "theme": theme,
                    "objective": objective,
                    "project": (
                        f"Week {week_index + 1} mini-project: "
                        f"{['a guided concept notebook', 'a skills practice pack', 'a career-relevant portfolio prototype', 'a polished project case study'][week_index]} for {career['title']}."
                    ),
                    "tasks": tasks,
                }
            )
        return {
            "title": f"30-day path to {career['title']}",
            "weeks": weeks,
            "progress": 0,
            "focus_skills": focus[:4],
            "based_on_gaps": bool(missing),
        }
