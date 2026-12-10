"""Render a GitHub contribution calendar as an SVG card matching assets/banner.svg."""
import json
import os
import sys
import urllib.request
from datetime import date
from xml.sax.saxutils import escape

COLORS = {
    "NONE": "#161B22",
    "FIRST_QUARTILE": "#0F3D3A",
    "SECOND_QUARTILE": "#14756B",
    "THIRD_QUARTILE": "#1FA896",
    "FOURTH_QUARTILE": "#2DD4BF",
}
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date weekday contributionCount contributionLevel } } } } } }"""
STEP, CELL, LEFT, TOP = 21, 17, 44, 80


def fetch(login, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    # Fail the job instead of publishing an empty card.
    if body.get("errors") or not body.get("data", {}).get("user"):
        raise SystemExit(f"GraphQL error: {body.get('errors') or 'user not found'}")
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def render(calendar):
    weeks = calendar["weeks"]
    total = calendar["totalContributions"]
    width = LEFT * 2 + len(weeks) * STEP - (STEP - CELL)
    height = TOP + 7 * STEP + 24
    title = f"{total} contributions in the last year"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{title}">',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="16" fill="#0D1117" stroke="#30363D"/>',
        '<g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, \'DejaVu Sans Mono\', monospace" fill="#8B949E" font-size="16">',
        f'<text x="{LEFT}" y="36" font-size="20" fill="#E6EDF3">{title}</text>',
    ]
    month, label_column = None, -3
    for column, week in enumerate(weeks):
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != month:
            month = first.month
            # A partial first month would collide with the next label.
            if column - label_column >= 3 and column < len(weeks) - 1 and (column or first.day <= 14):
                parts.append(f'<text x="{LEFT + column * STEP}" y="68">{first:%b}</text>')
                label_column = column
        for day in week["contributionDays"]:
            tooltip = escape(f"{day['contributionCount']} on {day['date']}")
            parts.append(
                f'<rect x="{LEFT + column * STEP}" y="{TOP + day["weekday"] * STEP}" width="{CELL}" height="{CELL}" '
                f'rx="3" fill="{COLORS[day["contributionLevel"]]}"><title>{tooltip}</title></rect>'
            )
    parts.append("</g></svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    login, output = sys.argv[1], sys.argv[2]
    svg = render(fetch(login, os.environ["GITHUB_TOKEN"]))
    with open(output, "w", encoding="utf-8") as file:
        file.write(svg)
