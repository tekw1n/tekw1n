#!/usr/bin/env python3
"""Build the pixel-art SVGs used by the profile README.

Project cards:  python3 scripts/build_assets.py
Animated room:  GITHUB_TOKEN=... python3 scripts/build_assets.py room <login> <output.svg>
Sprites are text grids: one character is one pixel, "." is transparent.
"""
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Anyone can push a commit under someone else's email, so only these accounts are shown.
# Add the owner here when a new team repository should appear on the monitor.
TRUSTED_OWNERS = ("tekw1n", "Ennes-ai", "DodgeU", "demol1shed")

PALETTE = {
    "k": "#0D1117",  # page background
    "n": "#161B22",  # panel
    "g": "#30363D",  # border
    "d": "#484F58",  # dark grey
    "m": "#8B949E",  # mid grey
    "w": "#E6EDF3",  # white
    "t": "#2DD4BF",  # teal accent
    "T": "#0F766E",  # dark teal
    "r": "#F0616D",  # red
    "R": "#A63446",  # dark red
    "y": "#FBBF24",  # yellow
    "o": "#F08A4B",  # orange
    "v": "#A78BFA",  # violet
    "V": "#5B3FA8",  # dark violet
    "b": "#8A5A3C",  # wood
    "B": "#5C3A28",  # dark wood
    "s": "#F3C9A0",  # skin
    "c": "#F5E6CF",  # cream
    "G": "#3FB950",  # green
    "W": "#141A2B",  # wall
    "X": "#1B2338",  # wall, lighter
    "F": "#10141F",  # floor
    "N": "#0A1024",  # night sky
}

SHIP = """
....w....
....w....
...www...
...wtw...
.r.wtw.r.
.wwwwwww.
wwwtwtwww
ww.wow.ww
"""
ENEMY = """
v.....v
.vvvvv.
vvwvwvv
vvvvvvv
.v.v.v.
"""
ENEMY_RED = """
.rrrrr.
rrwrwrr
rrrrrrr
r.r.r.r
"""
MUSHROOM = """
.....rrrrrr.....
...rrrrrwwrrr...
..rrwwrrwwrrrr..
.rrrwwrrrrrrwrr.
.rrrrrrrrrrrrrr.
rrwrrrrrwwrrrrrr
RRRRRRRRRRRRRRRR
.RRcccccccccRRR.
.....cccccc.....
.....cccccm.....
.....cccccm.....
.....cccccm.....
"""
POT = """
ooooooooooooo
ooooooooooooo
.bbbbbbbbbbb.
.bbbbbbbbbbb.
..bbbbbbbbb..
..bbbbbbbbb..
"""
DOLL_LARGE = """
...rrrr...
..rrrrrr..
.rrssssrr.
.rrskskrr.
.rrssssrr.
..rrrrrr..
.ryyyyyyr.
rryrwwryrr
rryrwwryrr
rryyyyyyrr
.rrrrrrrr.
..RRRRRR..
"""
DOLL_MEDIUM = """
..tttt..
.tsssst.
.tskskt.
.tsssst.
..tttt..
.tyyyyt.
ttywwytt
ttyyyytt
.TTTTTT.
"""
DOLL_SMALL = """
..vv..
.vssv.
.vssv.
.vyyv.
vvyyvv
.VVVV.
"""
TOWER = """
m.mm.mm.m
mmmmmmmmm
mddddddmm
.mmmmmmm.
.mmyymmd.
.mmyymmd.
.mmmmmmd.
.mmmmmmd.
.mdmmmdd.
.mmmmmmd.
mmmmmmmdd
mmmmmmmdd
"""
STONE = """
.mmmmmmmmmm.
mmwwmmmmmmmd
mwmmmmmmmmdd
mmmmmttmmmdd
mmmmtmmtmmdd
mmmmtmmtmmdd
mmmmmttmmmdd
mmmmmmmmmmdd
mmdmmmmmdmdd
.dddddddddd.
"""
SPEAKER = """
ggggggggg
gnnnnnnng
gnnmmmnng
gnnmdmnng
gnnmmmnng
gnnnnnnng
gnmmmmmng
gnmdddmng
gnmdkdmng
gnmdddmng
gnmmmmmng
gnnnnnnng
ggggggggg
"""
LAMP = """
......yyyyy...
.....yyyyyyy..
....yyyyyyyyy.
...yyyyyyyyyyy
.......d......
......d.......
.....d........
....d.........
.....d........
......d.......
.......d......
.......d......
....ddddddd...
"""
MUG = """
.wwwwww..
.wwwwwwww
.wttwww.w
.wttwwwww
.wwwwww..
"""
HERO = """
..bbbb..
.bbbbbb.
.bsksks.
..ssss..
.tttttss
.ttttsss
.tttt...
.TTTT...
.T..T...
.b..bb..
"""
NOTE = """
..yyy
..y.y
..y.y
yyyyy
yy.yy
"""
PIN = """
.ttt.
ttwtt
twwwt
ttwtt
.ttt.
..t..
"""
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "G": "01111 10000 10000 10011 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "&": "01100 10010 10100 01000 10101 10010 01101",
    "·": "00000 00000 00000 00100 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}

CSS = """
.twinkle{animation:twinkle 3s steps(2) infinite}
.bob{animation:bob 3s steps(4) infinite}
.bar{animation:bar 1.6s steps(5) infinite alternate;transform-box:fill-box;transform-origin:bottom}
@keyframes twinkle{50%{opacity:.25}}
@keyframes bob{50%{transform:translateY(-2px)}}
@keyframes bar{from{transform:scaleY(.25)}to{transform:scaleY(1)}}
"""


class Layer:
    """A pixel grid that renders to one SVG path per colour."""

    def __init__(self):
        self.pixels = {}

    def rect(self, x, y, width, height, color):
        for row in range(y, y + height):
            for column in range(x, x + width):
                self.pixels[column, row] = color
        return self

    def sprite(self, art, x, y):
        for row, line in enumerate(art.strip("\n").split("\n")):
            for column, color in enumerate(line):
                if color != ".":
                    self.pixels[x + column, y + row] = color
        return self

    def text(self, message, x, y, color, scale=1):
        for index, letter in enumerate(message):
            for row, bits in enumerate(FONT[letter].split()):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(x + (index * 6 + column) * scale, y + row * scale, scale, scale, color)
        return self

    def svg(self, css_class="", style="", extra=""):
        runs = {}
        for x, y in sorted(self.pixels, key=lambda pixel: (pixel[1], pixel[0])):
            color = self.pixels[x, y]
            color_runs = runs.setdefault(color, [])
            if color_runs and color_runs[-1][1] == y and sum(color_runs[-1][::2]) == x:
                color_runs[-1][2] += 1
            else:
                color_runs.append([x, y, 1])
        paths = "".join(
            f'<path fill="{PALETTE[color]}" d="'
            + "".join(f"M{x} {y}h{width}v1h-{width}z" for x, y, width in color_runs)
            + '"/>'
            for color, color_runs in runs.items()
        )
        attributes = (f' class="{css_class}"' if css_class else "") + (f' style="{style}"' if style else "") + extra
        return f"<g{attributes}>{paths}</g>"


def write(path, width, height, label, css, body):
    label = label.replace("&", "&amp;")
    document = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width * 4}" '
        f'height="{height * 4}" role="img" aria-label="{label}" shape-rendering="crispEdges">'
        f"<style>{CSS}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f'<defs><clipPath id="frame"><rect width="{width}" height="{height}" rx="4"/></clipPath></defs>'
        f'<g clip-path="url(#frame)">{"".join(body)}</g>'
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="3.5" fill="none" '
        f'stroke="{PALETTE["g"]}" shape-rendering="auto"/></svg>\n'
    )
    Path(path).write_text(document, encoding="utf-8")


def delay(seconds):
    return f"animation-delay:{-seconds:g}s"


def bell(x, baseline, width, height):
    """Yield the pixel columns of a normal curve as (column, top)."""
    for column in range(width):
        z = (column - (width - 1) / 2) / (width / 6)
        yield x + column, baseline - round(height * math.exp(-z * z / 2))


def fetch_commits(login, token):
    """Return the newest public commits of the user as (repository, title), newest first."""
    owners = " ".join(f"user:{owner}" for owner in TRUSTED_OWNERS)
    query = urllib.parse.urlencode(
        {"q": f"author:{login} is:public {owners}", "sort": "author-date", "order": "desc", "per_page": 30}
    )
    request = urllib.request.Request(
        f"https://api.github.com/search/commits?{query}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        items = json.load(response)["items"]
    # Fail the job instead of publishing an empty monitor.
    if not items:
        raise SystemExit("No public commits found")
    return [(item["repository"]["name"], item["commit"]["message"].split("\n")[0]) for item in items]


def commit_log(commits):
    """Render the commits as tiny text. Return the SVG and the height of one full loop."""
    line_height, max_length = 2.75, 51
    # The loop must be at least as tall as the screen, or a gap would show.
    loop = max(len(commits) * line_height, 44)
    lines = []
    for copy_top in (54, 54 - loop):
        for index, (repository, title) in enumerate(commits):
            # Control characters are not allowed in XML and would break the whole image.
            title = "".join(character for character in title if character.isprintable())
            room_left = max_length - len(repository) - 1
            if len(title) > room_left:
                title = title[: max(room_left - 1, 0)] + "…"
            lines.append(
                f'<text x="95.5" y="{copy_top + 2.2 + index * line_height:g}"><tspan fill="{PALETTE["t"]}">'
                f"{escape(repository)}</tspan> {escape(title)}</text>"
            )
    return f'<g class="scroll log">{"".join(lines)}</g>', loop


def build_room(commits, path):
    wall = Layer().rect(0, 0, 280, 118, "W").rect(0, 118, 280, 14, "F").rect(0, 117, 280, 1, "g")
    for x in range(0, 280, 20):
        wall.rect(x, 0, 1, 117, "X")
    wall.text("ALI KAAN TURAN", 12, 10, "w", 2).rect(12, 28, 24, 2, "t")
    wall.text("GAME DEVELOPER · MATH & CS STUDENT", 12, 34, "m")

    # Window
    wall.rect(226, 8, 44, 36, "b").rect(228, 10, 40, 32, "N")
    wall.rect(255, 14, 6, 6, "c").rect(254, 15, 8, 4, "c").rect(257, 15, 2, 1, "m").rect(259, 17, 1, 1, "m")
    for x, y, width, height in ((228, 34, 7, 8), (236, 30, 6, 12), (243, 36, 8, 6), (252, 32, 5, 10), (258, 35, 10, 7)):
        wall.rect(x, y, width, height, "k")
    for x, y in ((230, 37), (238, 33), (240, 37), (254, 35), (262, 38)):
        wall.rect(x, y, 1, 1, "y")
    wall.rect(247, 10, 2, 32, "b").rect(224, 44, 48, 2, "B")

    # Poster with a bell curve: Statistical Analysis Platform
    wall.rect(14, 52, 46, 32, "g").rect(15, 53, 44, 30, "k").rect(18, 79, 38, 1, "m")
    for x, top in bell(18, 79, 38, 20):
        if x >= 46:
            wall.rect(x, top, 1, 79 - top, "r")
        wall.rect(x, top - 1, 1, 2, "t")

    # Shelf: EsoesGameJam stone, TowerDefense-V tower, MatruskaJam dolls
    wall.rect(182, 74, 88, 3, "b").rect(182, 77, 88, 1, "B").rect(190, 78, 2, 4, "B").rect(260, 78, 2, 4, "B")
    wall.sprite(STONE, 186, 64).sprite(TOWER, 206, 62)
    wall.sprite(DOLL_LARGE, 224, 62).sprite(DOLL_MEDIUM, 238, 65).sprite(DOLL_SMALL, 250, 68)

    # Desk and the things on it
    wall.rect(12, 108, 256, 4, "b").rect(12, 112, 256, 2, "B").rect(20, 114, 5, 14, "B").rect(255, 114, 5, 14, "B")
    wall.sprite(LAMP, 22, 95).sprite(MUG, 50, 103)
    wall.sprite(SPEAKER, 76, 95).sprite(SPEAKER, 175, 95)
    wall.rect(92, 52, 76, 48, "g").rect(94, 54, 72, 44, "k").rect(125, 100, 10, 6, "d").rect(117, 106, 26, 2, "d")
    wall.sprite(POT, 224, 102).sprite(MUSHROOM, 222, 90)
    # Model ship on a stand: PlaneRaper
    wall.rect(252, 105, 1, 2, "m").rect(249, 107, 7, 1, "d").sprite(SHIP, 248, 97)

    stars = [
        Layer().rect(x, y, 1, 1, "w").svg("twinkle", delay(offset))
        for x, y, offset in ((231, 14, 0), (237, 22, 1), (243, 13, 2), (251, 24, 0.5), (264, 26, 1.5), (233, 28, 2.5))
    ]
    steam = [Layer().rect(52 + i * 3, 98, 1, 3, "m").svg("steam", delay(i * 1.1)) for i in range(2)]
    waves = [
        Layer().rect(x, 97 + i, 1, 9 - 2 * i, "t").svg("twinkle", delay(i * 0.5))
        for side in (-1, 1)
        for i, x in enumerate((72, 69) if side < 0 else (187, 190))
    ]

    # Monitor: the newest commits scroll down
    log, loop = commit_log(commits)
    screen = '<clipPath id="screen"><rect x="94" y="54" width="72" height="44"/></clipPath>'

    css = f"""
.scroll{{animation:scroll 60s linear infinite}}
.log{{font:2.2px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;fill:{PALETTE["m"]}}}
.steam{{animation:steam 3.3s steps(6) infinite}}
@keyframes scroll{{to{{transform:translateY({loop:g}px)}}}}
@keyframes steam{{from{{opacity:.7}}to{{transform:translateY(-6px);opacity:0}}}}
"""
    light = '<path d="M25 99h11l12 9H13z" fill="#FBBF24" opacity=".13"/>'
    write(
        path, 280, 132,
        "Ali Kaan Turan, game developer, math & CS student: a pixel-art room at night",
        css,
        [wall.svg(), light, *stars, *steam, *waves, screen, f'<g clip-path="url(#screen)">{log}</g>'],
    )


def build_planeraper():
    sky = Layer().rect(0, 0, 144, 72, "N")
    lines = Layer()
    for index in range(30):
        lines.rect(3 + index * 47 % 139, index * 29 % 72, 1, 2 + index % 4, "gdm"[index % 3])
    copy = Layer()
    copy.pixels = {(x, y - 72): color for (x, y), color in lines.pixels.items()}
    enemies = Layer().sprite(ENEMY, 24, 12).sprite(ENEMY_RED, 46, 20).sprite(ENEMY_RED, 92, 20).sprite(ENEMY, 113, 12)
    burst = Layer().rect(67, 10, 10, 10, "y").rect(69, 8, 6, 14, "o").rect(65, 12, 14, 6, "o").rect(69, 12, 6, 6, "w")
    for x, y in ((62, 6), (81, 6), (62, 23), (81, 23), (59, 14), (84, 14)):
        burst.rect(x, y, 2, 2, "y")
    shots = Layer().rect(71, 42, 2, 4, "y").rect(71, 32, 2, 4, "y").rect(71, 22, 2, 4, "y")
    # Equalizer: the shots play the chords of the music
    bars = [
        Layer().rect(x, 70 - height, 4, height, "t").svg("bar", delay(index * 0.37))
        for index, (x, height) in enumerate(
            zip((6, 12, 18, 24, 30, 36, 104, 110, 116, 122, 128, 134), (10, 16, 8, 13, 18, 9, 12, 17, 9, 15, 11, 7))
        )
    ]
    css = """
.scroll{animation:scroll 2.4s linear infinite}
.shoot{animation:shoot .8s steps(5) infinite}
.burst{animation:burst 1.6s steps(4) infinite;transform-origin:72px 15px}
@keyframes scroll{to{transform:translateY(72px)}}
@keyframes shoot{to{transform:translateY(-10px)}}
@keyframes burst{0%{transform:scale(.3)}60%{transform:scale(1);opacity:1}100%{transform:scale(1.2);opacity:0}}
"""
    write(
        ASSETS / "card-planeraper.svg", 144, 72, "Pixel spaceship firing at enemies in time with an equalizer", css,
        [
            sky.svg(), f'<g class="scroll">{lines.svg()}{copy.svg()}</g>', *bars, enemies.svg("bob"),
            shots.svg("shoot"), burst.svg("burst"), Layer().sprite(SHIP, 68, 50).svg(),
            Layer().sprite(NOTE, 48, 44).svg("bob"), Layer().sprite(NOTE, 90, 40).svg("bob", delay(1.5)),
        ],
    )


def build_esoes():
    def portal(x, y, outer, inner):
        return Layer().rect(x + 1, y, 4, 18, outer).rect(x, y + 2, 6, 14, outer).rect(x + 2, y + 2, 2, 14, inner)

    cave = Layer().rect(0, 0, 144, 72, "n")
    for x, y in ((8, 10), (34, 18), (60, 8), (84, 26), (20, 34), (126, 12), (104, 10), (52, 30)):
        cave.rect(x, y, 8, 3, "g")
    cave.rect(0, 58, 84, 14, "d").rect(0, 58, 84, 2, "G").rect(98, 44, 46, 28, "d").rect(98, 44, 46, 2, "G")
    for x, y in ((10, 64), (30, 67), (52, 63), (70, 67), (106, 52), (124, 60), (112, 66), (134, 50)):
        cave.rect(x, y, 5, 2, "g")
    css = """
.push{animation:push 6s steps(36) infinite}
.stone-in{animation:push 6s steps(36) infinite,enter 6s steps(1) infinite}
.stone-out{animation:launch 6s linear infinite}
@keyframes push{0%{transform:translateX(0)}50%,100%{transform:translateX(36px)}}
@keyframes enter{50%,100%{opacity:0}}
@keyframes launch{0%,50%{transform:translate(-22px,-20px);opacity:0}51%{transform:translate(-22px,-20px);opacity:1}58%{transform:translate(-13px,-21px)}65%{transform:translate(-5px,-14px)}72%,96%{transform:translate(0,0);opacity:1}100%{opacity:0}}
"""
    write(
        ASSETS / "card-esoes.svg", 144, 72, "Pixel hero pushing a stone into one portal and launching it out of another", css,
        [
            cave.svg(), portal(70, 40, "v", "w").svg("twinkle"), portal(96, 8, "t", "w").svg("twinkle", delay(1)),
            Layer().sprite(HERO, 14, 48).svg("push"), Layer().sprite(STONE, 22, 48).svg("stone-in"),
            Layer().sprite(STONE, 122, 34).svg("stone-out"),
        ],
    )


def build_statistics():
    grid = Layer().rect(0, 0, 144, 72, "k")
    for x in range(12, 144, 12):
        grid.rect(x, 0, 1, 72, "n")
    for y in range(12, 72, 12):
        grid.rect(0, y, 144, 1, "n")
    grid.rect(10, 62, 124, 1, "m")
    curve = Layer()
    tops = dict(bell(12, 61, 120, 46))
    for x, top in tops.items():
        # Fill the vertical gap to the previous column so the curve stays connected
        previous = tops.get(x - 1, top)
        curve.rect(x, min(top, previous), 1, abs(top - previous) + 2, "t")
    bars = []
    for index, wobble in enumerate((1, -1, 3, -3, 2, -2, 3, -2, 1, 2)):
        x = 13 + index * 12
        height = max(2, 62 - tops[x + 5] + wobble)
        color = "r" if index == 9 else "V"
        bars.append(Layer().rect(x, 62 - height, 10, height, color).svg("grow", delay(index * 0.15)))
    css = """
.grow{transform-box:fill-box;transform-origin:bottom;animation:grow 5s steps(12) infinite alternate}
@keyframes grow{0%{transform:scaleY(.55)}60%,100%{transform:scaleY(1)}}
"""
    write(
        ASSETS / "card-statistics.svg", 144, 72, "Pixel histogram with a fitted normal curve", css,
        [grid.svg(), *bars, curve.svg()],
    )


def build_mantar():
    forest = Layer().rect(0, 0, 144, 72, "N").rect(0, 56, 144, 16, "T").rect(0, 56, 144, 2, "G")
    for x, height in ((4, 40), (20, 30), (34, 36), (100, 34), (114, 42), (130, 32)):
        for row in range(height):
            half = row % 10 // 2 + row // 8
            forest.rect(x + 5 - half, 56 - height + row, 2 * half + 1, 1, "X")
        forest.rect(x + 4, 52, 3, 4, "B")
    big = Layer()
    for (x, y), color in Layer().sprite(MUSHROOM, 0, 0).pixels.items():
        big.rect(56 + 2 * x, 34 + 2 * y, 2, 2, color)
    small = Layer().sprite(MUSHROOM, 22, 48).sprite(MUSHROOM, 106, 48)
    spores = [
        Layer().rect(x, y, 1, 1, "c").svg("spore", delay(index * 0.7))
        for index, (x, y) in enumerate(((52, 50), (60, 54), (88, 52), (94, 48), (46, 44), (99, 55)))
    ]
    css = """
.spore{animation:spore 4.2s linear infinite}
@keyframes spore{from{opacity:0}30%{opacity:1}to{transform:translate(4px,-26px);opacity:0}}
"""
    write(
        ASSETS / "card-mantar.svg", 144, 72, "Pixel mushrooms in a night forest with map pins above them", css,
        [
            forest.svg(), small.svg(), big.svg(), *spores,
            Layer().sprite(PIN, 69, 22).svg("bob"), Layer().sprite(PIN, 27, 38).svg("bob", delay(1)),
            Layer().sprite(PIN, 111, 38).svg("bob", delay(2)),
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:2] == ["room"]:
        _, _, user, output = sys.argv
        build_room(fetch_commits(user, os.environ["GITHUB_TOKEN"]), output)
    else:
        build_planeraper()
        build_esoes()
        build_statistics()
        build_mantar()
