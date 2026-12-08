"""The Teachers / Tutors / Students cards on the home page, in the same style as the syllabus cards above them."""

CARDS = [
    ("indigo", "Teachers", "Walk in with the lesson ready", ["Animations and labs to show the class", "Set homework with due dates", "See how each class is doing"],
     "Teacher Pro", "pricing/#ts"),
    ("amber", "Tutors", "Make every session visual", ["Share your screen and explore together", "Students join free to take tests", "See their scores between sessions"],
     "Plan for tutors", "pricing/#ts"),
    ("teal", "Students", "Understand it, then ace the exam", ["Step-by-step animations and practice", "Exam questions with model answers", "Track what you have left to cover"],
     "Student plans", "pricing/"),
]


def cards():
    return '<div class="grid two">' + "".join(
        f'<a class="card who" data-accent="{accent}" href="{href}"><span class="tag">{who}</span><span class="t">{line}</span>'
        f'<ul>{"".join(f"<li>{p}</li>" for p in points)}</ul><span class="count">{cta} &rarr;</span></a>'
        for accent, who, line, points, cta, href in CARDS) + "</div>"
