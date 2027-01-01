"""Rebuild the journal's performance figure and table from aggregate observations."""
from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from datetime import date
from itertools import groupby
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
SERIES = ("m8_plus", "m8", "qqq")
LABELS = ("Model 8+", "Model 8", "QQQ")
COLORS = ("#007767", "#87522a", "#4e648e")
FIELDS = ("through", "sessions", *SERIES, *("dd_" + key for key in SERIES))
BASE = (100.0,) * 3


@dataclass(frozen=True)
class Observation:
    through: date
    sessions: int
    index: tuple[float, ...]
    worst: tuple[float, ...]  # Minimum daily drawdown observed in this block.

    @classmethod
    def parse(cls, row: dict[str, str]) -> Observation:
        return cls(date.fromisoformat(row["through"]), int(row["sessions"]),
                   tuple(float(row[k]) for k in SERIES),
                   tuple(float(row["dd_" + k]) for k in SERIES))


def load(path: Path) -> list[Observation]:
    with path.open(encoding="ascii", newline="") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected checkpoint schema")
        rows = [Observation.parse(row) for row in reader]
    if not rows:
        raise ValueError("No checkpoints")
    highs = list(BASE)
    previous = None
    for row in rows:
        if previous is not None and row.through <= previous:
            raise ValueError("Dates must be unique and increasing")
        if row.sessions < 1 or (previous and (row.through - previous).days < row.sessions):
            raise ValueError("Impossible session count")
        for i, (value, dd) in enumerate(zip(row.index, row.worst)):
            if not math.isfinite(value) or value <= 0 or not -1 < dd <= 0:
                raise ValueError("Invalid index level or drawdown")
            # A sampled peak is only a lower bound on the true daily peak.
            highs[i] = max(highs[i], value)
            if dd > value / highs[i] - 1 + 0.000002:
                raise ValueError("Reported loss understates the checkpoint drawdown")
        previous = row.through
    return rows


def change(end: tuple[float, ...], start: tuple[float, ...] = BASE) -> tuple[float, ...]:
    return tuple(a / b - 1 for a, b in zip(end, start))


def minimum(block: list[Observation]) -> tuple[float, ...]:
    return tuple(min(series) for series in zip(*(row.worst for row in block)))


def months(rows: list[Observation]) -> list[Observation]:
    result = []
    for _, group in groupby(rows, key=lambda x: (x.through.year, x.through.month)):
        block = list(group)
        result.append(Observation(block[-1].through, sum(r.sessions for r in block),
                                  block[-1].index, minimum(block)))
    return result


def table(rows: list[Observation]) -> str:
    lines = ["| 2026 | Model 8+ | Model 8 | QQQ | 8+ minus QQQ |", "|:---|---:|---:|---:|---:|"]
    start = BASE
    for row in months(rows):
        a, b, q = change(row.index, start)
        lines.append(f"| {row.through:%b} | {a:+.2%} | {b:+.2%} | {q:+.2%} | {(a-q)*100:+.2f} pp |")
        start = row.index
    a, b, q = change(start)
    lines.append(f"| **Period** | **{a:+.2%}** | **{b:+.2%}** | **{q:+.2%}** | **{(a-q)*100:+.2f} pp** |")
    return "\n".join(lines)


def chart(rows: list[Observation]) -> str:
    """Draw a static, self-contained SVG. No remote fonts or scripts."""
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox="0 0 1120 714",
                     width="1120", height="714", role="img")
    ET.SubElement(svg, "title").text = "Model 8+ and Model 8 vs QQQ | Historical simulation"
    ET.SubElement(svg, "desc").text = (
        "Growth from 100 in July to December 2026. Four samples per month. "
        "Lower bars show the worst daily drawdown in each month, measured from the running peak."
    )
    dark, muted, grid = "#162d3d", "#516979", "#dbe4eb"
    ET.SubElement(svg, "rect", width="1120", height="714", fill="#ffffff")
    g = ET.SubElement(svg, "g", {"font-family": "Arial, Helvetica, sans-serif",
                                "style": "font-variant-numeric:tabular-nums"})

    def line(x1, y1, x2, y2, color=grid, width=1, dash="none"):
        ET.SubElement(g, "line", x1=f"{x1:.2f}", y1=f"{y1:.2f}", x2=f"{x2:.2f}", y2=f"{y2:.2f}",
                      stroke=color, **{"stroke-width": str(width), "stroke-dasharray": dash})

    def text(x, y, value, size=17, color=muted, weight=400, anchor="start"):
        t = ET.SubElement(g, "text", x=f"{x:.2f}", y=f"{y:.2f}", fill=color,
                          **{"font-weight": str(weight), "font-size": str(size), "text-anchor": anchor})
        t.text = value

    text(32, 41, "Growth of 100", 26, dark, 700)
    text(1086, 40, "HISTORICAL SIMULATION   /   JUL - DEC 2026", 16, muted, 700, "end")
    text(32, 74, "Net of modeled costs", 17)
    for i, pos in enumerate((614, 800, 982)):
        line(pos, 68, pos+34, 68, COLORS[i], 4 if i == 0 else 3, "7 4" if i == 2 else "none")
        text(pos+44, 74, LABELS[i], 17, COLORS[i], 700)
    left, right = 86, 922
    total = sum(r.sessions for r in rows)
    def x(n):
        return left + (right-left)*n/total
    levels = [level for r in rows for level in r.index] + [100]
    bottom, top = math.floor(min(levels)/10)*10, math.ceil(max(levels)/10)*10
    def y(level):
        return 382 - 265 * (level-bottom) / max(10, top-bottom)
    grouped = months(rows)
    n = 0
    for r in grouped:
        line(x(n), 103, x(n), 390, "#eff3f6")
        text(x(n+r.sessions/2), 417, r.through.strftime("%b"), 17, muted, 600, "middle")
        n += r.sessions
    for v in range(bottom, top+1, 10):
        line(left, y(v), right, y(v), "#a2b2bd" if v == 100 else grid, 1.4 if v == 100 else 1)
        text(left-16, y(v)+6, str(v), anchor="end")

    for i in (2, 1, 0):
        n = 0
        points = [(x(0), y(100))]
        for row in rows:
            n += row.sessions
            points.append((x(n), y(row.index[i])))
        ET.SubElement(g, "polyline", points=" ".join(f"{a:.2f},{b:.2f}" for a, b in points),
                      fill="none", stroke=COLORS[i], **{"stroke-width": "4.2" if i == 0 else "3",
                      "stroke-dasharray": "9 6" if i == 2 else "none", "stroke-linejoin": "round"})
        end = points[-1][1]
        ET.SubElement(g, "circle", cx=str(right), cy=f"{end:.2f}", r="5.5", fill=COLORS[i])
        text(940, end+6, LABELS[i], 16, COLORS[i], 600)
        text(1086, end+6, f"{change(rows[-1].index)[i]:+.2%}", 18, COLORS[i], 700, "end")

    line(32, 445, 1088, 445)
    text(32, 484, "Drawdown from peak", 23, dark, 700)
    text(1086, 483, "Worst daily close in each month", 17, muted, 400, "end")
    scale = max(0.1, math.ceil(-min(minimum(rows))*10)/10)
    for j in range(3):
        v = j*scale/2
        h = 513 + v/scale*135
        line(left, h, right, h)
        text(left-16, h+5, f"{-v:.0%}" if j else "0%", 16, anchor="end")
    n = 0
    for row in grouped:
        center = x(n+row.sessions/2)
        for i, dd in enumerate(row.worst):
            ET.SubElement(g, "rect", x=f"{center+(i-1)*26-10:.2f}", y="513",
                          width="20", height=f"{-dd/scale*135:.2f}", fill=COLORS[i])
        text(center, 681, row.through.strftime("%b"), 17, muted, 600, "middle")
        n += row.sessions
    text(944, 519, "Period low", 16, dark, 700)
    for i, low in enumerate(minimum(rows)):
        text(944, 552+32*i, LABELS[i], 16, COLORS[i], 600)
        text(1086, 552+32*i, f"{low:.2%}", 17, COLORS[i], 700, "end")
    ET.indent(svg)
    return ET.tostring(svg, encoding="unicode") + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Rebuild the SVG from checkpoints")
    args = parser.parse_args()
    rows = load(ROOT / "data/checkpoints.csv")
    figure = ROOT / "assets/performance.svg"
    if args.write:
        figure.parent.mkdir(exist_ok=True)
        figure.write_text(chart(rows), encoding="utf-8")
    print(table(rows))
    print("\nWorst daily drawdown:", ", ".join(
        f"{name}: {dd:.2%}" for name, dd in zip(LABELS, minimum(rows))))


if __name__ == "__main__":
    main()
