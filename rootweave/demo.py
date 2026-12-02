"""A small sample project with independent edits and one conflict."""

from uuid import uuid4

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Field Notes</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <main>
    <p>FIELD NOTES / 01</p>
    <h1>Weekend field guide</h1>
    <section>
      <h2>North Ridge</h2>
      <p>Take the long trail to the overlook. Return before dusk.</p>
    </section>
  </main>
</body>
</html>
"""

STYLE = """* { box-sizing: border-box; }
body { background: #eaece6; color: #172b22; font: 1rem system-ui; margin: 0; }
main { width: min(100% - 3rem, 48rem); margin: 12vh auto; }
h1 { font-size: clamp(3rem, 8vw, 6rem); line-height: .95; letter-spacing: -.075em; }
section { background: #fff; padding: 2rem; border-radius: 1rem; }
"""


def create_demo(store):
    root = store.root / "samples" / uuid4().hex / "Field Notes"
    root.mkdir(parents=True)
    (root / "index.html").write_text(PAGE, encoding="utf-8")
    (root / "style.css").write_text(STYLE, encoding="utf-8")
    (root / "route.txt").write_text("Leave at 08:00.\n", encoding="utf-8")
    project = store.register(root)
    branch = store.create_branch(project, "Evening palette")
    files = store.branch_path(project, branch)
    (root / "index.html").write_text(
        PAGE.replace("Weekend field guide", "North Ridge field guide"), encoding="utf-8"
    )
    (files / "style.css").write_text(
        STYLE.replace("#eaece6", "#24332e").replace("#172b22", "#e1f8d7")
        .replace("#fff", "#334c41"), encoding="utf-8"
    )
    (files / "palette.txt").write_text("Test a darker background for evening reading.\n",
                                      encoding="utf-8")
    (root / "route.txt").write_text("Leave at 09:00.\n", encoding="utf-8")
    (files / "route.txt").write_text("Leave at 10:00.\n", encoding="utf-8")
    return project, branch
