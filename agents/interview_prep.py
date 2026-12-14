class InterviewPreparationAgent:
    QUESTION_BANK = {
        "software-developer": [
            ("How would you explain an API?", "An API is a defined interface that lets software systems exchange requests and data.", "Mention endpoints, inputs, outputs, and a practical example."),
            ("What is the difference between a list and a set?", "A list is ordered and can contain duplicates; a set stores unique values and is optimized for membership checks.", "Discuss the trade-offs and give an example use case."),
            ("How do you debug a failing feature?", "Reproduce it, inspect logs and inputs, isolate the cause, make a small fix, then add a regression test.", "Show a calm, evidence-driven process."),
            ("What does version control help a team do?", "It tracks changes, supports collaboration, and lets teams review or restore code safely.", "Explain a branch-and-review workflow."),
            ("How would you design a simple URL shortener?", "Create a unique short key, persist the mapping, redirect on lookup, and consider collisions and abuse controls.", "Start with requirements, then describe data and request flow."),
        ],
        "data-analyst": [
            ("How do you handle missing data?", "First understand why values are missing, then choose deletion, imputation, or an explicit missing category based on context.", "Avoid applying one treatment without checking bias."),
            ("What is the difference between a join and a union?", "A join combines columns across related rows; a union stacks compatible rows from multiple queries.", "Use a small table example."),
            ("How would you explain a metric to a non-technical stakeholder?", "Define it in plain language, show its trend and context, then connect it to a decision.", "Lead with the implication rather than the formula."),
            ("How do you validate a dashboard?", "Check source totals, filters, date ranges, edge cases, and reconcile sample results against trusted queries.", "Describe repeatable checks."),
            ("What is a correlation and what does it not prove?", "Correlation measures how variables move together; it does not by itself establish causation.", "Mention confounders and experiments."),
        ],
        "machine-learning-engineer": [
            ("What is overfitting?", "A model overfits when it learns training-specific noise and performs poorly on unseen data.", "Mention validation data and regularization."),
            ("Why split data into train and test sets?", "Training fits model parameters; testing estimates performance on data not used during fitting.", "Prevent leakage by splitting before preprocessing where appropriate."),
            ("What is feature leakage?", "Leakage occurs when training data contains information that would not be available at prediction time.", "Give a time-based example."),
            ("How would you monitor a deployed model?", "Track service health, input distributions, prediction quality when labels arrive, and performance across user groups.", "Include alerts and a rollback plan."),
            ("When might a simpler model be better?", "When it is easier to explain, validate, maintain, or meets the product need with lower operational cost.", "Tie model choice to constraints."),
        ],
    }

    def generate(self, profile, career):
        bank = self.QUESTION_BANK.get(
            career["id"],
            [
                (f"What interests you about working as a {career['title']}?", "I enjoy solving meaningful problems in this area and have been building relevant skills through focused practice and projects.", "Connect your motivation to a real project or learning experience."),
                ("Tell me about a time you solved a difficult problem.", "I clarified the goal, broke the challenge into smaller steps, tested possible solutions, and reflected on the outcome.", "Use the STAR structure and make your contribution clear."),
                ("How do you prioritize when you have competing deadlines?", "I compare impact and urgency, agree on expectations, break work into milestones, and communicate risks early.", "Give a specific example if possible."),
                ("How do you respond to feedback?", "I listen carefully, ask clarifying questions, identify an actionable change, and follow up on the result.", "Show curiosity rather than defensiveness."),
                ("What skill are you currently developing?", "I am strengthening a relevant skill through structured practice and applying it in a small project.", "Name a concrete skill and how you measure progress."),
            ],
        )
        questions = []
        for index in range(10):
            if index < len(bank):
                question, answer, explanation = bank[index]
                kind = "Technical"
            else:
                hr = [
                    ("Tell me about a time you worked with a team.", "I aligned on a shared goal, communicated progress, and helped the team resolve a blocker.", "Use STAR: situation, task, action, result."),
                    ("What motivates you to learn?", "I enjoy turning curiosity into useful skills and seeing the results in something I can build or explain.", "Make the answer personal and specific."),
                    ("How do you handle a mistake?", "I own it, communicate early, fix what I can, and adjust my process to reduce repeat risk.", "Focus on accountability and learning."),
                    ("What would you like to achieve in your first year?", f"I would like to become a dependable contributor as a {career['title']}, learn from the team, and deliver measurable value.", "Keep goals realistic and relevant to the role."),
                    ("Do you have any questions for us?", "I would love to know how the team defines success for someone in this role during the first few months.", "Ask a thoughtful question about the work or team."),
                ][(index - len(bank)) % 5]
                kind = "HR"
            questions.append(
                {"id": f"q{index + 1}", "number": index + 1, "type": kind, "question": question, "answer": answer, "explanation": explanation}
            )
        return {"career_title": career["title"], "questions": questions}
