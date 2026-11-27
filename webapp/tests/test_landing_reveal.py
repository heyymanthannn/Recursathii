"""Regression: landing pages must not hide content unless the reveal script runs.

The old pattern `.reveal{opacity:0}` left the whole page blank whenever the
bottom-of-body script failed or never ran (some phones, in-app browsers).
Content must now be visible by default and only hidden under the `.js` class,
which the reveal script itself adds.
"""
import glob, os, re

LANDING = os.path.join(os.path.dirname(__file__), "..", "landing")


def test_reveal_pages_gate_hiding_behind_js_class():
    # every page that actually runs a reveal script must: gate the hiding CSS
    # on .js, add .js only from inside the reveal script (after the observer is
    # set up), and wrap the whole thing in try/catch so a script error can
    # never leave the page blank.
    for name in ("index.html", "guide.html"):
        s = open(os.path.join(LANDING, name), encoding="utf-8").read()
        assert ".js .reveal{opacity:0" in s, f"{name}: reveal hiding must be gated on the .js class"
        assert "document.documentElement.classList.add('js')" in s
        assert "}catch(e){}" in s, f"{name}: reveal script must fail safe"


def test_no_page_adds_js_class_unconditionally():
    # an early unconditional adder defeats the gate: if the reveal script later
    # fails, the .js class is already set and the page renders blank.
    for path in glob.glob(os.path.join(LANDING, "*.html")):
        s = open(path, encoding="utf-8").read()
        name = os.path.basename(path)
        for line in s.splitlines():
            stripped = line.strip()
            if stripped.startswith("<script>") and "classList.add('js')" in stripped:
                raise AssertionError(f"{name}: unconditional early .js adder defeats the reveal gate")


def test_no_landing_page_hides_content_without_js():
    for path in glob.glob(os.path.join(LANDING, "*.html")):
        s = open(path, encoding="utf-8").read()
        if ".reveal" not in s:
            continue
        ungated = re.search(r"(?<!\.js )\.reveal\{[^}]*opacity:\s*0", s)
        name = os.path.basename(path)
        assert ungated is None, f"{name}: ungated .reveal opacity:0 (page blanks without JS)"
        assert "classList.add('js')" in s or ".js .reveal" in s, (
            f"{name}: reveal elements present but no .js gate or reveal script"
        )
