# Course website

This folder is the course website. It is the only part of the seminar folder
that goes to GitHub.

**To update the site:** edit `Syllabus_v2.md`, then commit and push in GitHub
Desktop. About a minute later the page is live with your changes.

**Course details at the top of `Syllabus_v2.md`** (between the two `---` lines):
`short title` is the label at the top left of the bar; `meets`, `room`,
`instructor`, `email` and `office hours` appear under the title with small
icons. Edit them each term; delete a line to hide it.

**How headings become the page**
- `# Title` (the first one): the page title.
- `# Section` (every other one): a section with its own link in the top bar,
  for example `# Schedule`, `# Assignments`, `# Policies`.
- `## Unit II — Truth`: a unit divider inside a section.
- `## Wk 5 - Feb 9, 2027`: a week. The first **bold line** under it is the
  week's title. A line that is all *italic* (`*Primary readings and materials*`,
  `*To watch*`, `*Exercise (due this week)*`) becomes a small heading; they all
  look the same. Indent a bullet with a tab to list chapters under a book.
  Weeks get an "at a glance" list at the top of their section and
  previous/next links.
- `Due: First essay` on a line of its own inside a week: a deadline. It shows at
  the top of that week and in the sidebar that follows the schedule. If it is not
  due on the day of class, add the day: `Due Feb 19: First essay`.

**Files**
- `Syllabus_v2.md`: the syllabus (the only file you normally edit)
- `style.css`: the look (fonts, colours, spacing)
- `assignments/`: one Markdown file per exercise with full instructions (for example `week03-stochastic-parrots.md`); each becomes its own page, linked from the week in the syllabus as `assignments/<file name>.html`
- `handouts_and_notes/`: the course guides, their figures (`images/`) and the interactive pages (`interactive/`); each Markdown file becomes its own page. You can rename this folder; `build.py` finds it. Link to it from the syllabus by its file name, for example `handouts_and_notes/Example_A_Exam_Scores.md`
- `emblem.svg`: the picture beside the title (replace it to change the picture, delete it to show none)
- `template.html`: the page frame
- `build.py`: turns the Markdown into the page
- `.github/workflows/publish.yml`: tells GitHub to run `build.py` and publish

**Optional preview on your own computer:** `pip install markdown`, then
`python3 build.py`, and open `_site/index.html`.
