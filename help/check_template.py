"""Checks help/template.json and shows how an app turns it into a style sheet.

    python3 help/check_template.py          # checks; exits 1 on a problem
    python3 help/check_template.py --css 11 dark   # prints the style sheet for 11 pt, dark

Apps use the same few lines (style_sheet below) to read their copy of template.json.
"""

import json
import re
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path=HERE / "template.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def style_sheet(t, dark, size):
    """The style sheet for a text size (points) and theme, from a loaded template."""
    s = t["sizes"]
    values = dict(t["colors"]["dark" if dark else "light"])
    values.update(size=size, h1=round(size * s["h1"]), h2=round(size * s["h2"]),
                  h3=round(size * s["h3"]), h3_gap=size * 2, small=size - 1, large=size + 1)
    return string.Template("\n".join(t["style_sheet"])).substitute(values)


def problems(t):
    out = []
    light, dark = t["colors"]["light"], t["colors"]["dark"]
    if set(light) != set(dark):
        out.append("light and dark colors differ in names: %s" % sorted(set(light) ^ set(dark)))
    for theme, cols in t["colors"].items():
        for name, value in cols.items():
            if not re.fullmatch(r"#[0-9a-f]{6}", value):
                out.append("%s color %s is not #rrggbb lowercase: %s" % (theme, name, value))
    s = t["sizes"]
    if s["default_pt"] not in s["steps_pt"]:
        out.append("default_pt is not one of steps_pt")
    if s["steps_pt"] != sorted(set(s["steps_pt"])):
        out.append("steps_pt must rise, without repeats")
    for dark in (False, True):
        for size in s["steps_pt"]:
            try:
                css = style_sheet(t, dark, size)
            except (KeyError, ValueError) as e:
                out.append("style sheet placeholder not filled: %s" % e)
                return out
            if "$" in css:
                out.append("style sheet still holds a $ after filling")
                return out
    return out


def main(argv):
    t = load()
    if len(argv) >= 3 and argv[0] == "--css":
        sys.stdout.write(style_sheet(t, argv[2] == "dark", int(argv[1])) + "\n")
        return 0
    found = problems(t)
    for p in found:
        sys.stderr.write(p + "\n")
    sys.stdout.write("template %s: %s\n" % (t["version"], "OK" if not found else "%d problem(s)" % len(found)))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
