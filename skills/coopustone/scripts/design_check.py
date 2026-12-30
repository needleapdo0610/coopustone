#!/usr/bin/env python3
"""coopustone design checker: dependency-free scan for the greppable design rules.

Usage:
  python3 design_check.py [PATH ...] [--json] [--max-per-rule N] [--only MODULES]
  python3 design_check.py [PATH ...] --write-baseline .coopustone-baseline.json
  python3 design_check.py [PATH ...] --baseline .coopustone-baseline.json

Exit code: 0 = pass, 1 = error-level finding (or, with --baseline, a file whose
error+warn count went up), 2 = bad usage.
Baseline (ratchet) for legacy projects: per-file error+warn counts may only go down.
More than the baseline fails; fewer passes and tells you to re-write the baseline.
Every finding is a heuristic. The agent must open the file and confirm before fixing.
Rule ids match the check modules in ../../<module>/SKILL.md.

--only takes a comma-separated list of module names, short aliases or rule ids/prefixes,
e.g. --only motion,ux-laws  or  --only loading  or  --only ESC,TOK-02.
Short aliases: motion, ux (hit), loading, units (css), tokens (color, colour, escapes),
theming (theme, dark), components (copy), typography (type). "all" = no filter.
A skill folder with no automated rules (typography-and-layout, tactile-motion, ...)
is a valid --only name and selects no automated findings.
"""
import json
import os
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".vue", ".svelte",
        ".astro", ".jsx", ".tsx", ".js", ".ts", ".mjs"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "out", ".next", ".nuxt",
             "coverage", "vendor", ".svelte-kit", "target", "__pycache__", "fixtures"}
TOKEN_FILE = re.compile(r"(token|theme|variables|vars|colou?rs|palette|design-system|tailwind\.config)", re.I)
SEV_ORDER = {"error": 0, "warn": 1, "info": 2}
ESCAPES = ("ESC-01", "ESC-02", "ESC-03")
PRIMITIVE_FILE = re.compile(r"^(Button|IconButton|Input|TextField|Dialog|Modal|Sheet|Drawer|Overlay)\.(jsx|tsx|vue|svelte|js|ts)$")

RULES = {
    "MOT-01": ("warn", "motion-principles", "Linear easing on UI motion",
               "Use ease-out for enter/exit, ease-in-out for on-screen moves; linear only for progress bars and infinite spinners."),
    "MOT-02": ("warn", "motion-principles", "UI animation longer than 300ms",
               "Bring it to <=300ms (micro 100-150ms, reveal ~200-250ms). Loops and celebrations are the only exceptions."),
    "MOT-03": ("error", "motion-principles", "Animations exist but prefers-reduced-motion is never handled",
               "Add @media (prefers-reduced-motion: reduce) (or motion-reduce: / useReducedMotion) that removes movement and keeps at most a short fade."),
    "MOT-04": ("warn", "motion-principles", "Entrance starts at scale(0)",
               "Start entrances at scale(0.95) with opacity 0."),
    "MOT-05": ("info", "motion-principles", ":hover styles with no (hover: hover) media query",
               "Wrap hover effects in @media (hover: hover) and (pointer: fine) so touch screens do not get sticky hovers."),
    "MOT-06": ("info", "motion-principles", "Animating layout properties (width/height/top/left/margin)",
               "Animate transform and opacity instead; layout animation is an explicit, documented exception only."),
    "UNIT-01": ("warn", "css-units-and-breakpoints", "Font size in px",
                "Use rem for text (px / 16) so it follows the user's browser font size."),
    "UNIT-02": ("warn", "css-units-and-breakpoints", "rem/em inside a media query",
                "Media-query rem/em always resolve against the browser default 16px; write breakpoints in px so CSS and JS share one number."),
    "UNIT-03": ("info", "css-units-and-breakpoints", "Border width in rem/em",
                "Borders, outlines and strokes stay in px (1px, 2px focus ring)."),
    "UNIT-04": ("info", "css-units-and-breakpoints", "Fixed height on a button",
                "Use min-height plus padding so the button grows with larger text and longer translations."),
    "HIT-01": ("warn", "ux-laws", "Interactive target smaller than 44px / 2.75rem",
               "Make the hit area >= 2.75rem (44px); 2.25rem (36px) only in dense toolbars. Extend with ::before if the visual must stay small."),
    "ESC-01": ("warn", "design-tokens-and-ai-rules-check", "Escape: hard-coded colour outside token files",
               "Replace with the matching token (var(--...) / theme key). If no token fits, list it as a token gap; do not invent a near-match."),
    "ESC-02": ("warn", "component-patterns", "Escape: raw element re-implements an existing primitive",
               "Use the project's existing component (e.g. <Button>, <Input>) instead of a raw <button>/<input> with custom classes."),
    "ESC-03": ("warn", "component-patterns", "Escape: hand-built full-screen overlay",
               "Use the project's Dialog/Modal/Sheet primitive (focus trap, Esc, scroll lock, aria-modal) instead of a fixed inset-0 div."),
    "TOK-02": ("error", "design-tokens-and-ai-rules-check", "Text contrast below 4.5:1",
               "Darken the text or lighten the background until body text reaches >= 4.5:1."),
    "TOK-03": ("info", "design-tokens-and-ai-rules-check", "Pure-black shadow",
               "Use a tinted neutral shadow colour (e.g. a dark blue-grey or warm grey token), not #000."),
    "LOAD-01": ("warn", "loading-states", "Loaders found but no 300ms show-delay",
                "Show no loader if the wait is under 300ms; keep old content until the swap."),
    "LOAD-02": ("warn", "loading-states", "Loaders found but no 500ms minimum display",
                "Once a loader is visible, keep it at least 500ms to avoid a flash."),
    "THEME-01": ("warn", "theming", "backdrop-filter without an opaque fallback",
                 "Add @supports not (backdrop-filter: blur(1px)) and @media (prefers-reduced-transparency: reduce) with an opaque surface."),
    "COPY-01": ("info", "component-patterns", "Generic button label",
                "Label the button with what it does (\"Cancel trip\", \"Save draft\"), not OK / Yes / Confirm / Submit."),
    "COPY-02": ("info", "component-patterns", "Uppercase button text",
                "Use sentence case for buttons; ALL CAPS reads slower."),
}

ALIASES = {
    "motion": "motion-principles", "animation": "motion-principles",
    "ux": "ux-laws", "hit": "ux-laws",
    "loading": "loading-states",
    "units": "css-units-and-breakpoints", "css": "css-units-and-breakpoints", "breakpoints": "css-units-and-breakpoints",
    "tokens": "design-tokens-and-ai-rules-check", "color": "design-tokens-and-ai-rules-check",
    "colour": "design-tokens-and-ai-rules-check", "contrast": "design-tokens-and-ai-rules-check",
    "theming": "theming", "theme": "theming", "dark": "theming",
    "components": "component-patterns", "copy": "component-patterns",
    "typography": "typography-and-layout", "type": "typography-and-layout",
}


def resolve_only(spec):
    """Return the set of rule ids selected by --only, or None for no filter. Raises ValueError on unknown names."""
    if not spec:
        return None
    skills_root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    skill_names = set()
    if os.path.isdir(skills_root):
        for folder in os.listdir(skills_root):
            if os.path.isfile(os.path.join(skills_root, folder, "SKILL.md")):
                skill_names.add(folder)
    selected = set()
    for raw in spec.split(","):
        name = raw.strip()
        if not name:
            continue
        low = name.lower()
        if low == "all":
            return None
        if low in ("escapes", "esc"):
            selected |= {r for r in RULES if r.startswith("ESC-")}
            continue
        module = ALIASES.get(low, low)
        by_module = {r for r, v in RULES.items() if v[1] == module}
        by_id = {r for r in RULES if r == name.upper() or r.startswith(name.upper().rstrip("-") + "-")}
        if not (by_module or by_id):
            if module in skill_names:
                continue  # skill exists but has no automated rules yet; manual checks only
            raise ValueError(f"unknown module or rule for --only: {name}")
        selected |= by_module | by_id
    return selected


DUR = re.compile(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b")
HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
CSS_ANIM_DECL = re.compile(r"\b(transition|animation)(-duration|-timing-function)?\s*:\s*([^;{}]+)", re.I)
INTERACTIVE_SEL = re.compile(r"(^|[\s,>+~(])(button|a|input|select|summary|\[role=[\"']?(button|tab|switch|checkbox)[\"']?\]|[.#][\w-]*(btn|button|icon|toggle|chip|tab|close|switch)[\w-]*)\b", re.I)


def ms(value, unit):
    v = float(value)
    return v * 1000 if unit.lower() == "s" else v


def is_token_file(path):
    return bool(TOKEN_FILE.search(os.path.basename(path)))


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in EXTS and not f.endswith((".min.js", ".min.css", ".d.ts")):
                    yield os.path.join(root, f)


def css_blocks(text):
    """Yield (selector, body, body_start_offset) for simple CSS rule blocks (also inside <style>)."""
    for m in re.finditer(r"([^{}@;]+)\{([^{}]*)\}", text):
        yield m.group(1).strip(), m.group(2), m.start(2)


def luminance(hexcol):
    h = hexcol.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    h = h[:6]
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class Scanner:
    def __init__(self, max_per_rule=40, only=None):
        self.only = only
        self.findings = []
        self.max_per_rule = max_per_rule
        self.project = {"anim": None, "reduced": False, "hover": None, "hover_mq": False,
                        "loader": None, "delay300": False, "min500": False,
                        "backdrop": None, "backdrop_fallback": False}
        self.vars = {}
        self.font_sizes = {}
        self.radii = {}
        self.files = 0
        self.primitives = set()

    def add(self, rule, path, line, detail):
        if self.only is not None and rule not in self.only:
            return
        self.findings.append({"rule": rule, "file": path, "line": line, "detail": detail.strip()[:160]})

    def scan(self, paths):
        texts = []
        for path in iter_files(paths):
            try:
                with open(path, encoding="utf-8", errors="ignore") as fh:
                    text = fh.read()
            except OSError:
                continue
            self.files += 1
            texts.append((path, text))
            pm = PRIMITIVE_FILE.match(os.path.basename(path))
            if pm:
                self.primitives.add(pm.group(1))
            for m in re.finditer(r"(--[\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8})\b", text):
                self.vars[m.group(1)] = m.group(2)
        for path, text in texts:
            self.scan_file(path, text)
        self.project_rules()
        return self

    def scan_file(self, path, text):
        lines = text.splitlines()
        token_file = is_token_file(path)
        lineno = lambda off: text.count("\n", 0, off) + 1
        P = self.project

        if re.search(r"prefers-reduced-motion|motion-reduce:|useReducedMotion|reducedMotion", text):
            P["reduced"] = True
        if re.search(r"\(\s*hover\s*:\s*hover\s*\)", text):
            P["hover_mq"] = True
        if re.search(r"@supports\s+not\s*\(\s*(-webkit-)?backdrop-filter|prefers-reduced-transparency", text):
            P["backdrop_fallback"] = True
        if re.search(r"(delay|DELAY|Delay|threshold|THRESHOLD)\w*\W{0,6}[^\n]{0,30}\b300\b", text):
            P["delay300"] = True
        if re.search(r"(min|MIN|Min)\w*\W{0,6}[^\n]{0,30}\b500\b", text):
            P["min500"] = True

        for i, line in enumerate(lines, 1):
            # ---- motion ----
            for m in CSS_ANIM_DECL.finditer(line):
                val = m.group(3)
                if "infinite" in val or re.search(r"progress|spin", line, re.I):
                    continue
                P["anim"] = P["anim"] or (path, i)
                if re.search(r"\blinear\b", val) and m.group(2) != "-duration":
                    self.add("MOT-01", path, i, line)
                if m.group(2) != "-timing-function":
                    durs = [ms(*d.groups()) for d in DUR.finditer(val)]
                    # transition shorthand: first time is duration, second is delay
                    if durs and durs[0] > 300:
                        self.add("MOT-02", path, i, line)
                if re.search(r"\b(width|height|top|left|right|bottom|margin[\w-]*)\b", val) and m.group(1).lower() == "transition":
                    self.add("MOT-06", path, i, line)
            for m in re.finditer(r"\bease-linear\b", line):
                if not re.search(r"progress|spin", line, re.I):
                    self.add("MOT-01", path, i, line)
            for m in re.finditer(r"\bduration-(\d+)\b", line):
                P["anim"] = P["anim"] or (path, i)
                if int(m.group(1)) > 300:
                    self.add("MOT-02", path, i, line)
            if re.search(r"\b(transition|animate-)", line) and re.search(r"class(Name)?=", line):
                P["anim"] = P["anim"] or (path, i)
            if re.search(r"scale\(\s*0\s*\)|[\"'\s]scale-0[\"'\s]|scale:\s*0[,}\s]", line):
                self.add("MOT-04", path, i, line)
            if ":hover" in line or re.search(r"\bhover:", line):
                P["hover"] = P["hover"] or (path, i)

            # ---- units ----
            m = re.search(r"font-size\s*:\s*(\d*\.?\d+)px", line) or re.search(r"\btext-\[(\d*\.?\d+)px\]", line)
            if m:
                self.add("UNIT-01", path, i, line)
            for m in re.finditer(r"font-size\s*:\s*([^;}\"']+)", line):
                self.font_sizes.setdefault(m.group(1).strip(), (path, i))
            for m in re.finditer(r"border-radius\s*:\s*([^;}\"']+)", line):
                self.radii.setdefault(m.group(1).strip(), (path, i))
            if re.search(r"@media[^{]*\d(\.\d+)?(rem|em)\b", line):
                self.add("UNIT-02", path, i, line)
            if re.search(r"\b(border(-(top|right|bottom|left))?(-width)?|outline(-width)?)\s*:\s*\d*\.?\d+(rem|em)\b", line):
                self.add("UNIT-03", path, i, line)

            # ---- tokens ----
            if not token_file and not re.match(r"\s*(--[\w-]+)\s*:", line) and not line.strip().startswith(("//", "*", "/*", "<!--")):
                for m in HEX.finditer(line):
                    before = line[:m.start()]
                    if re.search(r"(href|src|url\(|&)\S*$", before):
                        continue
                    self.add("ESC-01", path, i, line)
                    break
            if re.search(r"(box-shadow|drop-shadow|shadow-color)[^;]*(#000\b|#000000\b|rgba?\(\s*0\s*,\s*0\s*,\s*0)", line, re.I):
                self.add("TOK-03", path, i, line)

            # ---- hit areas in markup (Tailwind / inline) ----
            if re.search(r"<(button|a)\b|role=[\"'](button|tab)|IconButton", line):
                for m in re.finditer(r"\b(h|w|size|min-h|min-w)-(\d+(\.5)?)\b", line):
                    if float(m.group(2)) * 4 < 44 and float(m.group(2)) > 0:
                        self.add("HIT-01", path, i, line)
                        break
                for m in re.finditer(r"\b(?:h|w|size)-\[(\d+)px\]", line):
                    if int(m.group(1)) < 44:
                        self.add("HIT-01", path, i, line)
                        break
                if re.search(r"\buppercase\b", line):
                    self.add("COPY-02", path, i, line)
            base = os.path.splitext(os.path.basename(path))[0]
            if base not in self.primitives:
                if "Button" in self.primitives and re.search(r"<button\b", line):
                    self.add("ESC-02", path, i, line)
                elif ({"Input", "TextField"} & self.primitives) and re.search(r"<input\b", line):
                    self.add("ESC-02", path, i, line)
            if base not in ("Dialog", "Modal", "Sheet", "Drawer", "Overlay") and re.search(r"<div\b[^>]*\bfixed\b[^>]*\binset-0\b|<div\b[^>]*\binset-0\b[^>]*\bfixed\b", line):
                self.add("ESC-03", path, i, line)
            if re.search(r">\s*(OK|Ok|Okay|Confirm|Submit|Yes|No)\s*<", line):
                self.add("COPY-01", path, i, line)

            # ---- loading / theming signals ----
            if re.search(r"\b(spinner|Spinner|Loader|loader|isLoading|Skeleton|skeleton)\b", line):
                P["loader"] = P["loader"] or (path, i)
            if "backdrop-filter" in line or re.search(r"\bbackdrop-blur", line):
                P["backdrop"] = P["backdrop"] or (path, i)

        # ---- block-level CSS checks ----
        for sel, body, off in css_blocks(text):
            if INTERACTIVE_SEL.search(sel):
                for m in re.finditer(r"(?<![\w-])(min-height|height|width|min-width)\s*:\s*(\d*\.?\d+)(px|rem)\b", body):
                    px = float(m.group(2)) * (16 if m.group(3) == "rem" else 1)
                    if 0 < px < 44:
                        self.add("HIT-01", path, lineno(off + m.start()), f"{sel} {{ {m.group(0)} }}")
                        break
                if re.search(r"(?<![\w-])height\s*:\s*\d", body) and re.search(r"\b(button|btn)\b", sel, re.I):
                    m = re.search(r"(?<![\w-])height\s*:", body)
                    self.add("UNIT-04", path, lineno(off + m.start()), f"{sel} {{ {m.group(0)} ... }}")
                if re.search(r"text-transform\s*:\s*uppercase", body) and re.search(r"\b(button|btn)\b", sel, re.I):
                    self.add("COPY-02", path, lineno(off), sel)
            if re.search(r"position\s*:\s*fixed", body) and re.search(r"(?<![\w-])inset\s*:\s*0(\s*;|\s*$)|(?<![\w-])width\s*:\s*100vw", body) \
                    and not re.search(r"(dialog|modal|sheet|drawer|overlay)", os.path.basename(path), re.I):
                self.add("ESC-03", path, lineno(off), sel)
            fg = re.search(r"(?<![\w-])color\s*:\s*(#[0-9a-fA-F]{3,8}|var\((--[\w-]+)\))", body)
            bg = re.search(r"background(-color)?\s*:\s*(#[0-9a-fA-F]{3,8}|var\((--[\w-]+)\))\s*(;|$|!)", body)
            if fg and bg:
                a = fg.group(1) if fg.group(1).startswith("#") else self.vars.get(fg.group(2))
                b = bg.group(2) if bg.group(2).startswith("#") else self.vars.get(bg.group(3))
                if a and b and len(a.lstrip("#")) in (3, 6) and len(b.lstrip("#")) in (3, 6):
                    r = contrast(a, b)
                    if r < 4.5:
                        self.add("TOK-02", path, lineno(off + fg.start()), f"{sel}: {a} on {b} = {r:.2f}:1")

    def project_rules(self):
        P = self.project
        if P["anim"] and not P["reduced"]:
            self.add("MOT-03", *P["anim"], "first animation found here; no reduced-motion handling anywhere in the scanned files")
        if P["hover"] and not P["hover_mq"]:
            self.add("MOT-05", *P["hover"], "first :hover found here")
        if P["loader"] and not P["delay300"]:
            self.add("LOAD-01", *P["loader"], "first loader found here; no 300ms delay constant found")
        if P["loader"] and not P["min500"]:
            self.add("LOAD-02", *P["loader"], "first loader found here; no 500ms minimum constant found")
        if P["backdrop"] and not P["backdrop_fallback"]:
            self.add("THEME-01", *P["backdrop"], "first backdrop-filter found here")

    def report(self):
        seen, out = {}, []
        fs = sorted(self.findings, key=lambda f: (SEV_ORDER[RULES[f["rule"]][0]], f["rule"], f["file"], f["line"]))
        for f in fs:
            seen[f["rule"]] = seen.get(f["rule"], 0) + 1
            if seen[f["rule"]] <= self.max_per_rule:
                out.append(f)
        return fs, out, seen


def to_markdown(sc, root):
    fs, shown, counts = sc.report()
    sev = {s: sum(1 for f in fs if RULES[f["rule"]][0] == s) for s in SEV_ORDER}
    scope = getattr(sc, "only_spec", None)
    L = ["# Design check (automated pass)", "",
         f"Scanned {sc.files} files under `{root}`" + (f" (focus: {scope})" if scope else "") +
         f". Errors {sev['error']}, warnings {sev['warn']}, info {sev['info']}.",
         "Heuristic results: confirm each one in the file before fixing.", ""]
    def rows(items):
        out = ["| Sev | Rule | Where | Problem | Fix |", "|---|---|---|---|---|"]
        for f in items:
            s, mod, title, fix = RULES[f["rule"]]
            where = f"`{os.path.relpath(f['file'], root) if os.path.isdir(root) else f['file']}:{f['line']}`"
            detail = f["detail"].replace("|", "\\|").replace("`", "'")
            out.append(f"| {s} | {f['rule']} | {where} | {title}: `{detail}` | {fix} |")
        return out
    esc = [f for f in shown if f["rule"] in ESCAPES]
    rest = [f for f in shown if f["rule"] not in ESCAPES]
    if not fs:
        L.append("No greppable violations found. Run the manual checks in coopustone/SKILL.md.")
    if esc:
        L += ["## Design-system escapes (fix these first)", ""] + rows(esc) + [""]
    if rest:
        L += ["## Other findings", ""] + rows(rest)
    hidden = {r: n - sc.max_per_rule for r, n in counts.items() if n > sc.max_per_rule}
    if hidden:
        L += ["", "More not shown: " + ", ".join(f"{r} +{n}" for r, n in sorted(hidden.items()))]
    L += ["", "## Scale inventory (compare with your tokens)",
          f"- Distinct font-size values ({len(sc.font_sizes)}): " + ", ".join(sorted(sc.font_sizes)[:30]),
          f"- Distinct border-radius values ({len(sc.radii)}): " + ", ".join(sorted(sc.radii)[:30]),
          "", "## Human review still required",
          "Passing these checks is not visual QA. Rules cannot judge whether a layout looks good: "
          "a person must review screenshots of the main screens (default, empty, loading, error; light and dark; 100% and 140% font size)."]
    return "\n".join(L)


def per_file_counts(sc, root):
    counts = {}
    for f in sc.findings:
        if RULES[f["rule"]][0] in ("error", "warn"):
            key = os.path.relpath(f["file"], root) if os.path.isdir(root) else f["file"]
            counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


def compare_baseline(current, baseline):
    worse = {f: (baseline.get(f, 0), n) for f, n in current.items() if n > baseline.get(f, 0)}
    better = {f: (n, current.get(f, 0)) for f, n in baseline.items() if current.get(f, 0) < n}
    return worse, better


def main(argv):
    args, as_json, max_per, base_in, base_out, only_spec = [], False, 40, None, None, None
    it = iter(argv)
    for a in it:
        if a == "--json":
            as_json = True
        elif a == "--only":
            only_spec = next(it)
        elif a.startswith("--only="):
            only_spec = a.split("=", 1)[1]
        elif a == "--baseline":
            base_in = next(it)
        elif a == "--write-baseline":
            base_out = next(it)
        elif a == "--max-per-rule":
            max_per = int(next(it))
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            args.append(a)
    paths = args or ["."]
    for p in paths:
        if not os.path.exists(p):
            print(f"not found: {p}", file=sys.stderr)
            return 2
    try:
        only = resolve_only(only_spec)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    if only is not None and (base_in or base_out):
        print("--only cannot be combined with a baseline (the baseline counts every rule)", file=sys.stderr)
        return 2
    sc = Scanner(max_per, only).scan(paths)
    sc.only_spec = only_spec
    fs, shown, _ = sc.report()
    if base_out:
        with open(base_out, "w", encoding="utf-8") as fh:
            json.dump(per_file_counts(sc, paths[0]), fh, indent=2)
            fh.write("\n")
        print(f"baseline written: {base_out} ({len(per_file_counts(sc, paths[0]))} files with error/warn findings)")
        return 0
    if base_in:
        with open(base_in, encoding="utf-8") as fh:
            baseline = json.load(fh)
        worse, better = compare_baseline(per_file_counts(sc, paths[0]), baseline)
        for f, (old, new) in worse.items():
            print(f"FAIL {f}: {old} -> {new} (new violations; fix them, the count may only go down)")
        for f, (old, new) in better.items():
            print(f"down {f}: {old} -> {new} (re-run with --write-baseline {base_in} to lock it in)")
        if not worse:
            print("baseline ok: no file got worse")
        return 1 if worse else 0
    if as_json:
        print(json.dumps({"files": sc.files, "findings": [
            dict(f, severity=RULES[f["rule"]][0], module=RULES[f["rule"]][1], title=RULES[f["rule"]][2], fix=RULES[f["rule"]][3])
            for f in fs], "font_sizes": sorted(sc.font_sizes), "radii": sorted(sc.radii)}, indent=2))
    else:
        print(to_markdown(sc, paths[0]))
    return 1 if any(RULES[f["rule"]][0] == "error" for f in fs) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
