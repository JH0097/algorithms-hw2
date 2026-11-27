"""Run from the repository root with python -m experiments.probe_experiment."""
import csv
import math
import random
from pathlib import Path
from statistics import mean
from src.hash_table import HashTable

OUT = Path(__file__).resolve().parent
CAPACITY = 4093
SEED = 20261120
TRIALS = 5
MISS_COUNT = 2500
COLORS = ["#086b74", "#bc431c", "#57439b", "#3866a8"]


def sample_keys(rng, n, group):
    # The index guarantees uniqueness; a random suffix mixes neighboring keys.
    return [f"https://ex.org/{group}/{i}/{rng.getrandbits(64):016x}" for i in range(n)]


def measure(loads, implementations):
    rows = []
    for target in loads:
        n = round(CAPACITY * target)
        alpha = n / CAPACITY
        sums = [0.0] * (2 * len(implementations))
        for trial in range(TRIALS):
            rng = random.Random(SEED + trial)
            inserted = sample_keys(rng, n, "in")
            absent = sample_keys(rng, MISS_COUNT, "out")
            for i, table_type in enumerate(implementations):
                table = table_type(CAPACITY, max_load=None)
                for key in inserted:
                    table.put(key, "v")
                for j, queries in enumerate((inserted, absent)):
                    sums[2*i+j] += mean(table.find(key)[1] for key in queries)
        theory = [1 + alpha/2, alpha]
        if len(implementations) == 2:
            theory.extend([(1 + 1/(1-alpha))/2, (1 + 1/(1-alpha)**2)/2])
        rows.append([target, n, alpha] + [v / TRIALS for v in sums] + theory)
    return rows


def save(rows, name, labels):
    names = [s.lower().replace(" ", "_") for s in labels]
    header = ["target", "keys", "alpha"] + names + [s+"_theory" for s in names]
    with (OUT / (name + ".csv")).open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(header)
        for row in rows:
            writer.writerow([round(v, 6) for v in row])
    graph(rows, name, labels)


def graph(rows, name, labels):
    width, height = 800, 450
    left, right, top, bottom = 75, 765, 30, 325
    xmax = rows[-1][0]
    large = len(labels) == 4
    ticks = [0, 1, 2, 5, 10, 20, 50, 100] if large else [0, 1, 2, 3, 4, 5]
    scale = math.log1p if large else float
    def x(value):
        return left + (right - left) * value / xmax
    def y(value):
        return bottom - (bottom-top) * scale(value) / scale(ticks[-1])
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="sans-serif" font-size="14" fill="#243744">']
    for tick in ticks:
        svg.append(f'<path d="M{left} {y(tick):.2f} H{right}" stroke="#d7e0df"/>')
        svg.append(f'<text x="{left-10}" y="{y(tick)+4:.2f}" text-anchor="end">{tick}</text>')
    for row in rows:
        svg.append(f'<text x="{x(row[0])}" y="{bottom+22}" text-anchor="middle">{row[0]:g}</text>')
    svg.extend(['<text x="400" y="370" text-anchor="middle">Load factor (n / M)</text>',
                '<text transform="translate(20 180) rotate(-90)" text-anchor="middle">Mean search cost</text>'])
    for i, label in enumerate(labels):
        color = COLORS[i]
        for theory in (True, False):
            column = 3 + i + (len(labels) if theory else 0)
            points = [(x(row[0]), y(row[column])) for row in rows]
            coords = " ".join(f"{a:.2f},{b:.2f}" for a,b in points)
            style = 'stroke-dasharray="6 4" stroke-width="2.4"' if theory else 'stroke-width="1"'
            svg.append(f'<polyline fill="none" stroke="{color}" {style} points="{coords}"/>')
            if not theory:
                for a,b in points:
                    svg.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="3.2" fill="{color}"/>')
        svg.append(f'<text x="{left+i*174}" y="398" fill="{color}">{label}</text>')
    note = "Points = measured    |    Dashes = theory"
    if large:
        note += "    |    Vertical scale = log(1 + cost)"
    svg.append(f'<text x="{left}" y="426">{note}</text></g></svg>')
    (OUT / (name+".svg")).write_text("\n".join(svg), encoding="utf-8")


if __name__ == "__main__":
    loads = [0.25, 0.5, 1, 2, 3, 4]
    save(measure(loads, [HashTable]), "results", ["Chain hit", "Chain miss"])
