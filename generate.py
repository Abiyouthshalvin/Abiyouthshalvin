"""Builds the animated SVG cards for the profile README. Edit the text in the SETTINGS block."""
import json, os, random, urllib.request
from xml.sax.saxutils import escape

# ---------- SETTINGS ----------
USER = "Abiyouthshalvin"
NAME = "ABIYOUTH"
TAGLINE = "React.js | MERN Stack Developer | UAE"
ABOUT = [("now", "Looking for developer roles in the UAE"),
         ("2025-26", "React.js Developer at Adot Publishing Service, Chennai"),
         ("project", "Built a MERN movie ticket booking application"),
         ("2025", "B.E. Computer Science, Jeppiaar Engineering College"),
         ("2022", "Diploma in Computer Science, Morning Star Polytechnic")]
STACK = ["JavaScript", "TypeScript", "React.js", "Redux", "Node.js", "Express.js",
         "MongoDB", "MySQL", "HTML5", "CSS3", "Tailwind CSS", "Git"]
BG, DIM, TEXT, BLUES = "#0d1117", "#161b22", "#e6edf3", ["#0c2d6b", "#1158c7", "#388bfd", "#79c0ff"]
W = 840
# ------------------------------

FONT = {"A":"01110 10001 10001 11111 10001 10001 10001", "B":"11110 10001 10001 11110 10001 10001 11110",
        "I":"11111 00100 00100 00100 00100 00100 11111", "Y":"10001 10001 01010 00100 00100 00100 00100",
        "O":"01110 10001 10001 10001 10001 10001 01110", "U":"10001 10001 10001 10001 10001 10001 01110",
        "T":"11111 00100 00100 00100 00100 00100 00100", "H":"10001 10001 10001 11111 10001 10001 10001"}
random.seed(7)

def rect(x, y, s, fill, delay=None):
    a = "" if delay is None else f' class="p" style="animation-delay:{delay:.2f}s"'
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="2" fill="{fill}"{a}/>'

def text(x, y, t, size=14, fill=TEXT, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(str(t))}</text>'

def save(name, h, body):
    css = ("text{font-family:Consolas,Menlo,monospace}"
           ".p{animation:pop .5s ease-out both}@keyframes pop{from{opacity:0}to{opacity:1}}")
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
                          f'<style>{css}</style><rect width="{W}" height="{h}" rx="10" fill="{BG}"/>{body}</svg>')

def header():
    face, left = "", 0
    if os.path.exists("photo.jpg"):
        from PIL import Image, ImageOps
        im = ImageOps.fit(ImageOps.exif_transpose(Image.open("photo.jpg")).convert("L"), (30, 30))
        im = ImageOps.autocontrast(im)
        for y in range(30):
            for x in range(30):
                v = im.getpixel((x, y))
                face += rect(24 + x*6, 20 + y*6, 5, ([DIM] + BLUES)[min(v*5//256, 4)], random.random()*1.5)
        left = 190
    cell = 13
    x0 = left + (W - left - (len(NAME)*6 - 1)*cell) // 2
    body = face
    for i, ch in enumerate(NAME):
        for r, row in enumerate(FONT[ch].split()):
            for c, bit in enumerate(row):
                if bit == "1":
                    body += rect(x0 + (i*6+c)*cell, 46 + r*cell, cell-2, random.choice(BLUES[1:]), i*.15 + random.random())
    body += text(left + (W-left)//2, 180, TAGLINE, 18, extra='text-anchor="middle"')
    save("header.svg", 220, body)

def about():
    body = text(24, 34, "$ git log --about", 16, BLUES[3])
    body += f'<line x1="30" y1="62" x2="30" y2="{62+(len(ABOUT)-1)*30}" stroke="{BLUES[1]}" stroke-width="2"/>'
    for i, (tag, line) in enumerate(ABOUT):
        y = 62 + i*30
        body += f'<g class="p" style="animation-delay:{i*.3}s">' + rect(25, y-5, 10, BLUES[2])
        body += text(50, y+5, tag, 14, BLUES[3]) + text(135, y+5, line) + "</g>"
    save("about.svg", 78 + len(ABOUT)*30 - 12, body)

def stack():
    body = text(24, 34, "$ ls ~/stack", 16, BLUES[3])
    for i, s in enumerate(STACK):
        x, y = 24 + (i % 4)*200, 52 + (i//4)*46
        body += f'<g class="p" style="animation-delay:{i*.1:.1f}s"><rect x="{x}" y="{y}" width="190" height="36" rx="6" fill="{DIM}"/>'
        body += rect(x+12, y+12, 12, BLUES[1 + i % 3]) + text(x+34, y+23, s) + "</g>"
    save("stack.svg", 52 + ((len(STACK)+3)//4)*46 + 8, body)

def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = """query($u:String!){user(login:$u){repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": USER}}).encode(), {"Authorization": "bearer " + token})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def stats():
    d = fetch()
    body = text(24, 34, "$ git stats", 16, BLUES[3])
    if d is None:
        body += text(24, 70, "Waiting for the first update. Run the workflow in the Actions tab.")
        return save("stats.svg", 100, body)
    cal = d["contributionsCollection"]["contributionCalendar"]
    weeks = [[x["contributionCount"] for x in w["contributionDays"]] for w in cal["weeks"]]
    body += text(24, 66, f'{cal["totalContributions"]} contributions in the last year  |  {d["repositories"]["totalCount"]} public repositories')
    for i, w in enumerate(weeks):
        for j, n in enumerate(w):
            colour = DIM if n == 0 else BLUES[min((n-1)//2, 3)]
            body += rect(24 + i*15, 86 + j*15, 12, colour, i*.03)
    save("stats.svg", 210, body)

header(); about(); stack(); stats()
