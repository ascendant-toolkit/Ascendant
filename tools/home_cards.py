"""The Teachers / Tutors / Students cards on the home page, the syllabus-card style, with a drawing on each."""

# Small scenes drawn in the card's accent colour (classes are styled in style.css).
TEACHER = """<rect class="panel" x="40" y="14" width="160" height="92" rx="8"/><path class="line" d="M58 88h124M58 88V32"/>
<rect class="soft" x="72" y="66" width="18" height="22"/><rect class="soft" x="100" y="54" width="18" height="34"/><rect class="solid" x="128" y="40" width="18" height="48"/>
<path class="line" d="M70 56l36-14 22-12 36-2"/><circle class="solid" cx="164" cy="28" r="4"/><path class="line" d="M120 106v14M96 124l24-6 24 6"/>"""

TUTOR = """<rect class="panel" x="34" y="14" width="172" height="100" rx="10"/><path class="line" d="M24 122h192"/>
<circle class="soft" cx="76" cy="52" r="15"/><path class="soft" d="M52 98c0-16 11-26 24-26s24 10 24 26z"/>
<circle class="solid" cx="164" cy="52" r="15"/><path class="solid" d="M140 98c0-16 11-26 24-26s24 10 24 26z"/>
<path class="line" d="M108 38h24v16h-10l-7 7v-7h-7z"/>"""

STUDENT = """<circle class="track" cx="78" cy="68" r="42"/><circle class="ring" cx="78" cy="68" r="42" transform="rotate(-90 78 68)"/>
<path class="line" d="M62 69l11 11 22-24"/>
<rect class="panel" x="138" y="30" width="76" height="22" rx="6"/><rect class="panel" x="138" y="58" width="76" height="22" rx="6"/><rect class="panel" x="138" y="86" width="76" height="22" rx="6"/>
<path class="line" d="M147 41l4 4 7-8M147 69l4 4 7-8"/><path class="faint" d="M166 41h38M166 69h30M166 97h34"/><circle class="faint" cx="152" cy="97" r="5"/>"""

CARDS = [
    ("indigo", "Teachers", "Walk in with the lesson ready", ["Animations and labs to show the class", "Set homework with due dates", "See how each class is doing"],
     "Teacher Pro", "pricing/#ts", TEACHER),
    ("amber", "Tutors", "Make every session visual", ["Share your screen and explore together", "Students join free to take tests", "See their scores between sessions"],
     "Plan for tutors", "pricing/#ts", TUTOR),
    ("teal", "Students", "Understand it, then ace the exam", ["Step-by-step animations and practice", "Exam questions with model answers", "Track what you have left to cover"],
     "Student plans", "pricing/", STUDENT),
]


def cards():
    return '<div class="grid two">' + "".join(
        f'<a class="card who" data-accent="{accent}" href="{href}"><svg class="who-art" viewBox="0 0 240 136" aria-hidden="true">{art}</svg><span class="tag">{who}</span><span class="t">{line}</span>'
        f'<ul>{"".join(f"<li>{p}</li>" for p in points)}</ul><span class="count">{cta} &rarr;</span></a>'
        for accent, who, line, points, cta, href, art in CARDS) + "</div>"
