"""Body of the About us page (/about/). Short, visual panels behind tabs; assets/about.js does the switching.
No personal names or photos: the repo and the page are public."""
import social_links

# 24x24 line icons, drawn with the current text colour.
ICONS = {
    "eye": '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "teacher": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 21l4-1 4 1M7 12l3-3 3 2 4-4"/>',
    "tutor": '<circle cx="8" cy="8" r="3"/><circle cx="17" cy="10" r="2.5"/><path d="M2 20c0-3.5 2.7-6 6-6s6 2.5 6 6M15 15.5c3.5-.5 6.5 1.5 7 4.5"/>',
    "student": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11.5V16c1.5 1.8 3.5 2.6 6 2.6s4.5-.8 6-2.6v-4.5M22 9v6"/>',
    "school": '<path d="M3 21h18M5 21V10l7-5 7 5v11M10 21v-5h4v5M12 5V2h4v2h-4"/>',
    "book": '<path d="M12 6c-2-1.5-5-2-9-1.5v14c4-.5 7 0 9 1.5 2-1.5 5-2 9-1.5v-14C17 4 14 4.500 12 6zM12 6v14"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.5l6 3.500-6 3.500z"/>',
    "sliders": '<path d="M4 6h16M4 12h16M4 18h16"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="7" cy="18" r="2"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.500l3 3 5-6"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    "pencil": '<path d="M4 20l1-5L16 4l4 4L9 19zM14 6l4 4"/>',
    "key": '<circle cx="8" cy="15" r="4.500"/><path d="M11.500 12L20 3.500M16 7.500l3 3"/>',
    "chart": '<path d="M4 20V4M4 20h16M8 16v-4M12 16V8M16 16v-6"/>',
    "clip": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M9 11l2 2 4-4M9 17h6"/>',
    "plus": '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
    "badge": '<circle cx="12" cy="9" r="6"/><path d="M9 14l-2 7 5-3 5 3-2-7M9.500 9l2 2 3-3.500"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
    "send": '<path d="M21 3L10 14M21 3l-7 18-4-7-7-4z"/>',
}


def icon(name):
    return (f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


# A climb to a flag: the vision and the three goals on the way up.
SUMMIT = """<svg class="ab-art" viewBox="0 0 320 200" role="img" aria-label="A path climbing three steps to a flag on a summit">
<path class="hill" d="M0 200L95 95l40 35 85-95 100 130v35z"/>
<path class="path" d="M20 188L80 165 110 135 160 125 195 82 220 38"/>
<path class="pole" d="M220 38V8"/><path class="flag" d="M220 8h34l-9 9 9 9h-34z"/>
<g class="stop"><circle cx="80" cy="165" r="11"/><circle cx="160" cy="125" r="11"/><circle cx="195" cy="82" r="11"/></g>
<g class="num"><text x="80" y="169">1</text><text x="160" y="129">2</text><text x="195" y="86">3</text></g></svg>"""


def _cards(items, cls="ab-grid"):
    return f'<ul class="{cls}">' + "".join(
        f'<li data-accent="{a}">{icon(i)}<b>{t}</b><span>{d}</span></li>' for i, a, t, d in items) + "</ul>"


def _flow(who, title, accent, steps):
    li = "".join(f'<li>{icon(i)}<b>{t}</b><span>{d}</span></li>' for i, t, d in steps)
    return f'<div class="ab-flow" data-accent="{accent}"><h3><span class="lp-tag">{who}</span> {title}</h3><ol>{li}</ol></div>'


def _chips(items):
    return '<p class="ab-chips">' + "".join(f"<span>{s}</span>" for s in items) + "</p>"


def body(chapter_tabs, faq, contact_school):
    purpose = (
        '<div class="ab-split"><div><span class="lp-tag">Our vision</span>'
        '<p class="ab-vision">To be the global leader in producing engaging education resources for teachers, tutors, students and schools.</p></div>'
        f'{SUMMIT}</div><h2>Our goals</h2><ol class="ab-goals">'
        '<li data-accent="teal"><span class="n">1</span><span class="lp-tag">Short term</span><p>Build a website covering a wide range of popular subjects.</p></li>'
        '<li data-accent="indigo"><span class="n">2</span><span class="lp-tag">Medium term</span><p>Develop a school-based resource that improves teaching and learning for teachers, students and whole-school stakeholders.</p></li>'
        '<li data-accent="plum"><span class="n">3</span><span class="lp-tag">Long term</span><p>Build industry-wide and nationwide partnerships that strengthen holistic education and enrich each student\'s learning journey.</p></li></ol>')

    who = (
        '<h2>Teachers, building for teachers</h2>'
        + _cards([("badge", "teal", "Fully qualified", "Everyone involved holds Qualified Teacher Status (QTS)."),
                  ("teacher", "indigo", "Still teaching", "We are all practising teachers with many years of experience."),
                  ("clock", "amber", "23 years", "Our founder's time in teaching.")])
        + '<h2>Our subjects</h2>' + _chips(["Economics", "Computer Science", "Business", "ICT", "Maths", "English", "The Sciences"])
        + '<p class="hint">Economics and Computer Science are on the site now. More subjects will follow as it grows.</p>'
        '<h2>Our story</h2><div class="ab-story">'
        '<p>Ascendant began when our founder took two years out of the classroom to try tutoring online. It quickly became clear that there was a serious lack of '
        'visual, engaging resources for teaching Cambridge International courses, so they set about building a full suite of materials to help tutors and teachers facing the same problem.</p>'
        '<p>Now back in full-time teaching, our founder has passed the project to a team of educators, who are ready to expand the site into other subjects.</p></div>'
        + '<h2>Follow us</h2><p class="hint">Short lessons, worked examples and revision tips.</p>' + social_links.html(True))

    audience = (
        '<h2>Who it is for</h2>'
        + _cards([("teacher", "indigo", "Teachers", "Lessons ready to show, homework to set and class progress to check."),
                  ("tutor", "amber", "Tutors", "Visual material for every session, and a way to see what each student has done."),
                  ("student", "teal", "Students", "Learn, practise and revise at your own pace, with feedback."),
                  ("school", "plum", "Schools", f'Interested in using Ascendant in your school? <a href="{contact_school}">Contact us</a>.')], "ab-grid four"))

    feature_icons = [("book", "teal"), ("play", "indigo"), ("sliders", "amber"), ("check", "green"), ("globe", "teal"), ("pencil", "plum"), ("key", "indigo")]
    features = (
        '<h2>Seven tabs in every chapter</h2>'
        + _cards([(i, a, t, d) for (i, a), (t, d) in zip(feature_icons, chapter_tabs)], "ab-grid four")
        + '<h2>Around the lessons</h2>'
        + _cards([("clip", "teal", "Assessments and topic tests", "Instant marking, plus written answers checked against the mark scheme. Topic tests are added chapter by chapter."),
                  ("chart", "indigo", "Dashboards", "Progress and scores for students, class tracking for teachers."),
                  ("send", "amber", "Homework and join codes", "Set work for a class. Students join free with a code to take tests."),
                  ("plus", "plum", "More to come", "New subjects, content and features as the site grows.")], "ab-grid four"))

    howto = (
        '<h2>How to use it</h2><p class="lede">Four common ways in, for teachers, tutors and students.</p>'
        + _flow("Teacher", "Teaching a lesson", "indigo", [("book", "Pick the chapter", "Choose your syllabus and topic."), ("play", "Show it", "Use Watch and Explore from the front."),
                                                ("check", "Practise", "Run a quick activity together."), ("pencil", "Exam it", "Work through a question and model answer.")])
        + _flow("Teacher and tutor", "Setting homework (Teacher Pro)", "plum", [("teacher", "Make a class", "Set it up on your dashboard."), ("key", "Share the code", "Students join free."),
                                                            ("send", "Set the work", "Choose it and give a due date."), ("chart", "Check", "See who has done it and the scores.")])
        + _flow("Tutor", "Tutoring one to one", "amber", [("clip", "Find the gap", "Use a test to see what is weak."), ("sliders", "Explain it visually", "Share your screen and explore."),
                                                 ("pencil", "Apply it", "Try an exam question together."), ("chart", "Follow up", "Set practice for before next time.")])
        + _flow("Student", "Studying on your own", "teal", [("book", "Learn", "Read the chapter in plain English."), ("sliders", "Try it", "Watch, explore and practise."),
                                                 ("clip", "Test yourself", "Take the assessment."), ("chart", "Track", "See what is left to cover.")]))

    questions = '<h2>Questions</h2><div class="faq">' + "".join(
        f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq) + "</div>"

    panels = [("purpose", "Purpose", "eye", purpose), ("who-we-are", "Who we are", "badge", who), ("who-its-for", "Who it's for", "tutor", audience),
              ("features", "Key features", "sliders", features), ("how-to-use", "How to use", "play", howto), ("faq", "FAQ", "check", questions)]
    tabs = "".join(f'<a href="#{k}" id="tab-{k}">{icon(i)}<span>{label}</span></a>' for k, label, i, _ in panels)
    sections = "".join(f'<section class="ab-panel" id="{k}" aria-labelledby="tab-{k}">{html}</section>' for k, _, _, html in panels)
    return ('<section class="hero small"><p class="kicker">About us</p><h1>Made by teachers who wanted better resources, and more time</h1>'
            '<p class="lead">Visual, engaging materials for Cambridge IGCSE and A-Level, built by practising teachers.</p></section>'
            f'<nav class="ab-tabs" aria-label="About Ascendant">{tabs}</nav>{sections}'
            '<p class="cta ab-end"><a class="btn" href="../index.html#samples">Try a free lesson</a><a class="btn ghost" href="../pricing/">See plans</a></p>'
            f'<p class="hint">Interested in using Ascendant in your school? <a href="{contact_school}">Contact us</a>.</p>')
