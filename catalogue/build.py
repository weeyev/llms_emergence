"""Render the static audit companion. Run with Python 3.9+ from any directory."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from html import escape
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEDGER = ROOT / "drafts/appendix_v2/included_72_metadata.tsv"
PROFILE = ROOT / "full_sweep/family_criteria_analysis/paper_evidence.tsv"
EVIDENCE = HERE / "criterion-evidence.tsv"
ROUTES = {
    "S": ("SCALING", "Scaling", "Changing training time, data, model size or another measured variable changes how the system computes and how it behaves."),
    "K": ("CRITICALITY", "Criticality", "An internal quantity changes rapidly at a reproducible threshold, alongside a change in behaviour."),
    "C": ("COMPRESSION", "Compression", "The model uses a simpler representation that preserves information needed for the task."),
    "N": ("NOVEL_BASIS", "Novel basis", "Training produces a characterisable representation that the system uses to infer, update or act."),
    "G": ("GENERALISATION", "Generalisation", "A learned mechanism is reused across distinct task families, with controls for shortcuts or familiar examples."),
}
LABEL = {"SUPPORTED": "Supported", "NOT_SUPPORTED": "Unsupported", "NOT_CLAIMED": "Unclaimed"}
FAMILIES = {
    "Learning dynamics, grokking and generalization": ("Learning dynamics", "learning"),
    "Attention mechanisms and learned computation": ("Attention mechanisms", "attention-family"),
    "Recurrent, predictive and biologically inspired neural systems": ("Recurrent & bio-inspired", "recurrent"),
}
FOCUS = {
    "P68": ("Nanda et al.", "A Fourier circuit develops during training before accuracy rises sharply on unseen addition problems."),
    "P19": ("Gibson et al.", "As training chains become more varied, the transformer shifts from retrieving familiar chains to inferring transitions."),
    "P86": ("Zhang et al.", "Attention patterns learned during language pretraining help BERT follow a chain of symbolic assignments."),
    "P23": ("Cueva et al.", "Lesions distinguish the recurrent units that maintain a heading from those that update it during a turn."),
}
EVIDENCE_FIELDS = ["paper_id", "criterion", "status", "source_url", "resolution", "relevant_controls", "pdf_pages"]


def read_rows(path, delimiter="\t"):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def evidence_index(papers, rows):
    decisions = {(row["paper_id"], row["criterion"]): row for row in rows}
    profiles = {row["paper_id"]: row for row in read_rows(PROFILE)}
    if set(profiles) != {p["paper_id"] for p in papers} or len(decisions) != len(rows) or len(rows) != 5 * len(papers):
        raise ValueError("Evidence and published corpus do not have matching paper IDs and five unique decisions per paper.")
    for p in papers:
        routes = p["supported_criteria"].split(",")
        for code, (key, _, _) in ROUTES.items():
            row = decisions[p["paper_id"], key]
            if row["status"] != profiles[p["paper_id"]][key] or (code in routes) != (row["status"] == "SUPPORTED"):
                raise ValueError(f"Conflicting decision for {p['paper_id']} / {key}")
    return decisions


def source_url(paper, decision):
    url = decision["source_url"]
    if not url or ".source.xml" in url or "BioC_json" in url:
        url = paper["primary_url"]
    if urlsplit(url).scheme not in ("https", "http") or not urlsplit(url).netloc:
        raise ValueError(f"Invalid source for {paper['paper_id']}")
    return escape(url, quote=True)


def add_page_locators(rows):
    """Translate audited line spans only where a matching archived PDF text records page breaks."""
    page_maps = {}
    for row in rows:
        url = row["source_url"]
        if row["status"] == "NOT_CLAIMED" or not ("/pdf/" in url or urlsplit(url).path.lower().endswith(".pdf")):
            continue
        work = row["work_id"]
        if work not in page_maps:
            page_maps[work] = []
            for path in (ROOT / "full_sweep/archive/text").glob(work + "__*.txt"):
                data = path.read_bytes()
                if hashlib.sha256(data).hexdigest() != row["source_sha256"]:
                    continue
                page = 0
                for line in data.decode("utf-8").splitlines():
                    match = re.fullmatch(r"===== PDF PAGE (\d+) =====", line.strip())
                    if match:
                        page = int(match[1])
                    page_maps[work].append(page)
                break
        pages = page_maps[work]
        relevant = set()
        for start, end in json.loads(row["source_spans"]):
            if 1 <= start <= end <= len(pages):
                relevant.update(pages[start-1:end])
        row["pdf_pages"] = ",".join(str(n) for n in sorted(relevant) if n)


def page_links(pages, url):
    values = [int(n) for n in pages.split(",") if n]
    if not values:
        return ""
    ranges = []
    for n in values:
        if ranges and ranges[-1][-1] + 1 == n:
            ranges[-1].append(n)
        else:
            ranges.append([n])
    links = []
    for group in ranges:
        label = str(group[0]) if len(group) == 1 else f"{group[0]}–{group[-1]}"
        links.append(f'<a href="{url}#page={group[0]}">{label}</a>')
    return '<p class="locators">PDF pages ' + ", ".join(links) + '</p>'


def shell(title, body, page):
    def nav(label, target):
        current = ' aria-current="page"' if label == page else ""
        return f'<a href="{target}"{current}>{label}</a>'
    links = "".join(nav(label, target) for label, target in [
        ("Home", "index.html"), ("Papers", "papers.html"), ("Explore", "explore.html"), ("Criteria", "index.html#criteria"), ("Method", "index.html#method")])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Browse the evidence for five routes to emergence in trained neural systems.">
  <title>{title} · Emergence Audit</title>
  <link rel="icon" href="catalogue/mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="catalogue/site.css">
  <script defer src="catalogue/catalogue.js"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header><div class="wrap mast">
  <a class="brand" href="index.html"><img src="catalogue/mark.svg" width="22" height="22" alt="">Emergence Audit</a>
  <nav aria-label="Main navigation">{links}</nav>
</div></header>
<main id="main" class="wrap">{body}</main>
<footer><div class="wrap foot"><span>Research materials</span>
  <div class="foot-links"><a href="drafts/appendix_v2/included_72_metadata.tsv" download>Paper catalogue <small>TSV ↓</small></a>
    <a href="catalogue/criterion-evidence.tsv" download>Criterion decisions <small>TSV ↓</small></a>
    <a href="EMERGENCE_AUDIT_DASHBOARD.html">Earlier audit history ↗</a></div></div></footer>
</body></html>
"""


def evidence_matrix(papers, decisions):
    rows = []
    for code, (key, name, _) in ROUTES.items():
        cells = []
        counts = dict.fromkeys(LABEL, 0)
        for paper in papers:
            pid = paper["paper_id"]
            status = decisions[pid, key]["status"]
            counts[status] += 1
            cells.append(f'<i class="{status.lower()}" title="{pid} · {LABEL[status]}"></i>')
        summary = ", ".join(f"{counts[status]} {label.lower()}" for status, label in LABEL.items())
        rows.append(f'<a class="matrix-row" href="papers.html?route={code}" aria-label="{name}, {summary}. Browse supporting papers.">'
                    f'<span class="matrix-name">{name}</span><span class="cells" aria-hidden="true">{"".join(cells)}</span>'
                    f'<span class="matrix-count">{counts["SUPPORTED"]}<span aria-hidden="true"> ↗</span></span></a>')
    return "".join(rows)


def attention_figure():
    data = json.loads((HERE / "lego-figure.json").read_text())
    tokens, heads = data["tokens"], data["heads"]
    row = 14
    panels = []
    for i, (asset, title, head) in enumerate([
        ("local", "Local attention", "L0 · H3"), ("association", "Token association", "L1 · H11")
    ]):
        key = heads[i][row]
        panels.append(f"""<div class="head-panel">
          <div class="head-label"><b>{title}</b><span>{head}</span></div>
          <div class="head-map" style="--key:{key}" data-head="{i}">
            <img src="catalogue/lego-{asset}.png" width="62" height="62" draggable="false"
              alt="{title} in pretrained BERT. {'Rose cells cluster along the diagonal.' if i == 0 else 'Rose cells link repeated tokens across the sequence.'}">
            <i class="query-line" aria-hidden="true"></i><i class="key-cell" aria-hidden="true"></i>
          </div>
          <div class="key-label">Strongest key <strong>{escape(tokens[key])} [{key + 1}]</strong></div></div>""")
    return f"""<figure class="attention-figure" style="--row:{row}; --n:{len(tokens)}">
      <div class="attention-field"><div class="head-pair">{''.join(panels)}</div>
      <label class="query-control"><span>Query token <strong>{tokens[row]} [{row + 1}]</strong></span>
        <input type="range" min="1" max="{len(tokens)}" value="{row + 1}" aria-label="Query token position" disabled></label></div>
      <script type="application/json" class="head-data">{json.dumps(data)}</script>
      <figcaption>Pretrained BERT on LEGO, before fine-tuning. Deeper rose indicates stronger attention.
      <a href="https://arxiv.org/pdf/2206.04301#page=9">Zhang et al., Fig. 7</a>. <a href="papers.html#P86">Read the audit →</a></figcaption></figure>"""


def home(papers, decisions):
    by_id = {p["paper_id"]: p for p in papers}
    definitions = "".join(f"<div><dt>{name}</dt><dd>{desc}</dd></div>" for _, name, desc in ROUTES.values())
    features = []
    for pid, (author, finding) in FOCUS.items():
        p = by_id[pid]
        features.append(f'<li><span class="citation">{author} ({escape(p["year"])})</span><div>'
                        f'<a class="study" href="papers.html#{pid}">{escape(p["title"])}</a>'
                        f'<p>{finding}</p></div></li>')
    totals = Counter(len(p["supported_criteria"].split(",")) for p in papers)
    frequencies = "".join(
        f'<tr><th scope="row">{n} routes</th>'
        f'<td class="bar" aria-hidden="true"><i style="width:{count / len(papers):.2%}"></i></td>'
        f'<td class="number">{count}</td></tr>'
        for n, count in sorted(totals.items())
    )
    return shell("Home", f"""
<section class="opening">
  <div><h1>Emergence Audit</h1>
    <p>We reviewed 315 papers on emergent capabilities in trained neural systems.
    The {len(papers)} studies included here each supported at least two of the five routes.</p>
    <a class="primary" href="papers.html">Browse the {len(papers)} papers <span aria-hidden="true">→</span></a>
    <table class="distribution"><caption>Supported routes per paper</caption>
    <thead class="sr-only"><tr><th scope="col">Number of routes</th><th></th><th scope="col">Papers</th></tr></thead>
    <tbody>{frequencies}</tbody></table></div>
  {attention_figure()}
</section>
<section class="matrix-panel" id="criteria" aria-labelledby="matrix-title">
  <div class="matrix-heading"><h2 id="matrix-title">Evidence by criterion</h2>
  <ul class="legend" aria-label="Decision key"><li><i class="supported"></i>Supported</li>
    <li><i class="not_supported"></i>Unsupported</li><li><i class="not_claimed"></i>Unclaimed</li></ul></div>
  <div class="matrix">{evidence_matrix(papers, decisions)}</div>
  <p class="figure-note">Each column is one study, ordered by paper ID. Counts give the number supporting each criterion.</p>
  <details class="definitions"><summary>Criterion definitions</summary>
    <p>Supported claims met the criterion. Unsupported claims were assessed and fell short. Unclaimed means the audit found no claim for that route.</p><dl>{definitions}</dl></details>
</section>
<section class="home-section" id="studies" aria-labelledby="study-title">
  <h2 id="study-title">Studies discussed in the paper</h2><ul class="studies">{"".join(features)}</ul>
</section>
<section class="method home-section" id="method" aria-labelledby="method-title">
  <h2 id="method-title">Selection method</h2>
  <p>Keyword searches and citation tracing yielded 11,930 records. Of the 333 papers selected for full-text review, 315 were accessible.
    We assessed each of the five routes against the experiments reported in the paper version reviewed.</p>
  <a href="full_sweep/PROTOCOL.md">Read the audit protocol</a>
</section>""", "Home")


def study_map(papers):
    routes = {p["paper_id"]: "".join(code for code in ROUTES if code in p["supported_criteria"].split(",")) for p in papers}
    counts = Counter(routes.values())
    profiles = sorted(counts, key=lambda k: (-counts[k], k))
    spacing, height = 2.6, 420

    def axis(groups, side):
        # Leave enough space for the labels of even the single-paper profiles.
        sizes = [max(24, len(members) * spacing) for key, label, full, members in groups]
        gap = (height - sum(sizes)) / len(groups)
        top = gap / 2
        buttons, positions = [], {}
        for (key, label, full, members), size in zip(groups, sizes):
            centre = top + size / 2
            for i, p in enumerate(members):
                positions[p["paper_id"]] = centre + (i - (len(members) - 1) / 2) * spacing
            buttons.append(f'<button type="button" class="map-node {key}" data-{side}="{key}" '
                           f'style="top:{centre/height:.4%}" aria-pressed="false" '
                           f'aria-label="{escape(full)}, {len(members)} papers" title="{escape(full)}">'
                           f'<span>{escape(label)}</span><small>{len(members)}</small></button>')
            top += size + gap
        return "".join(buttons), positions

    left_groups = [(key, label, family, sorted((p for p in papers if p["research_family"] == family),
                    key=lambda p: profiles.index(routes[p["paper_id"]])))
                   for family, (label, key) in FAMILIES.items()]
    right_groups = [(key, " + ".join(key), " + ".join(ROUTES[c][1] for c in key),
                     sorted((p for p in papers if routes[p["paper_id"]] == key),
                            key=lambda p: list(FAMILIES).index(p["research_family"]))) for key in profiles]
    left, starts = axis(left_groups, "family")
    right, ends = axis(right_groups, "profile")
    lines, records = [], []
    for p in papers:
        pid, title = p["paper_id"], escape(p["title"])
        family, profile = FAMILIES[p["research_family"]][1], routes[pid]
        attributes = f'data-family="{family}" data-profile="{profile}"'
        start, end = starts[pid], ends[pid]
        lines.append(f'<a href="papers.html#{pid}" tabindex="-1" {attributes} class="map-line {family}">'
                     f'<title>{pid} · {title}</title><path d="M0 {start:.2f} C46 {start:.2f} 54 {end:.2f} 100 {end:.2f}"/></a>')
        records.append(f'<li {attributes}><a href="papers.html#{pid}"><small>{pid}</small> {title}</a></li>')
    return f"""<section class="home-section" id="study-map"><h2>Study map</h2>
      <p class="explore-intro">select a family or an exact combination of supported routes to trace back the selected papers</p>
      <div class="map-axis-labels"><span>Research family</span><span>Supported routes</span></div>
      <div class="study-map"><div class="map-axis map-left">{left}</div>
        <svg viewBox="0 0 100 {height}" preserveAspectRatio="none" aria-hidden="true">{''.join(lines)}</svg>
        <div class="map-axis map-right">{right}</div></div>
      <p class="figure-note">S · Scaling &nbsp; K · Criticality &nbsp; C · Compression &nbsp; N · Novel basis &nbsp; G · Generalisation</p>
      <div class="map-tools"><details class="map-records"><summary><span role="status">{len(papers)} matching papers</span></summary>
      <ul>{''.join(records)}</ul></details><button type="button" class="map-clear" hidden>Clear selection</button></div></section>"""


def paper_list(members):
    return "<ul>" + "".join(
        f'<li><a href="papers.html#{p["paper_id"]}"><small>{p["paper_id"]}</small> {escape(p["title"])}</a></li>'
        for p in members) + "</ul>"


def publication_timeline(papers):
    columns, year_lists = [], []
    years = [int(p["year"]) for p in papers]
    for year in range(min(years), max(years) + 1):
        group = sorted((p for p in papers if int(p["year"]) == year),
                       key=lambda p: list(FAMILIES).index(p["research_family"]))
        dots = "".join(
            f'<a href="papers.html#{p["paper_id"]}" class="year-dot {FAMILIES[p["research_family"]][1]}" '
            f'aria-label="{p["paper_id"]}, {escape(p["title"])}" title="{p["paper_id"]} · {escape(p["title"])}"></a>'
            for p in group)
        columns.append(f'<div class="year-column"><span class="year-count">{len(group)}</span>'
                       f'<div class="year-stack">{dots}</div><a class="year-tick" href="#year-{year}">{year}</a></div>')
        year_lists.append(f'<details class="year-record" id="year-{year}"><summary>{year} · {len(group)} papers</summary>{paper_list(group)}</details>')
    legend = "".join(f'<li><i class="{slug}"></i>{escape(label)}</li>' for label, slug in FAMILIES.values())
    return f"""<section class="home-section" id="timeline"><h2>Publication timeline</h2>
      <p class="explore-intro">Each dot opens one included study. Select a year to see its titles.</p>
      <ul class="legend year-legend" aria-label="Research families">{legend}</ul>
      <div class="year-chart">{''.join(columns)}</div>
      <details class="years-index"><summary>Browse papers by year</summary>{''.join(year_lists)}</details></section>"""


def route_overlap(papers):
    positions = {"S": (165, 43, 24), "K": (259, 111, 91), "C": (223, 221, 249),
                 "N": (107, 221, 249), "G": (71, 111, 91)}
    members = {code: {p["paper_id"] for p in papers if code in p["supported_criteria"].split(",")} for code in ROUTES}
    edges, nodes, panels = [], [], []
    for a, b in combinations(ROUTES, 2):
        count = len(members[a] & members[b])
        if count:
            ax, ay, _ = positions[a]
            bx, by, _ = positions[b]
            edges.append(f'<path data-pair="{a}{b}" d="M {ax},{ay} Q 165,141 {bx},{by}" stroke-width="{count * .65:.2f}" />')
    for code, (_, name, _) in ROUTES.items():
        x, y, label_y = positions[code]
        nodes.append(f'<a href="#overlap-{code}" data-node="{code}" aria-label="Explore {name} overlaps">'
                     f'<circle class="hit" cx="{x}" cy="{y}" r="16"/><circle class="node" cx="{x}" cy="{y}" r="6"/>'
                     f'<text x="{x}" y="{label_y}">{name}</text></a>')
        details = []
        for other in sorted((c for c in ROUTES if c != code), key=lambda c: -len(members[code] & members[c])):
            matches = [p for p in papers if p["paper_id"] in members[code] and p["paper_id"] in members[other]]
            content = paper_list(matches) if matches else "<p>No included study supported both routes.</p>"
            details.append(f'<details class="pair-record" data-partner="{other}"><summary>{ROUTES[other][1]}'
                           f'<b>{len(matches)}</b></summary>{content}</details>')
        panels.append(f'<div class="overlap-group" id="overlap-{code}"><h3>{name} with other routes</h3>{"".join(details)}</div>')
    return f"""<section class="home-section" id="overlap"><h2>Pairwise route overlap</h2>
      <p class="explore-intro">Thicker links mean more studies supported both routes. A study can appear in several pairs. Choose a route to inspect the papers.</p>
      <div class="overlap-layout"><svg class="overlap-wheel" viewBox="0 0 330 268" aria-label="Overlap between the five evidence routes">
      <g class="overlap-edges" aria-hidden="true">{''.join(edges)}</g>{''.join(nodes)}</svg>
      <div class="overlap-groups">{''.join(panels)}</div></div></section>"""


def explore(papers, decisions):
    groups = {"All families": papers}
    for p in papers:
        groups.setdefault(p["research_family"], []).append(p)
    panels, options = [], []
    headers = "".join(f'<abbr title="{name}">{code}</abbr>' for code, (_, name, _) in ROUTES.items())
    for index, (family, members) in enumerate(groups.items()):
        profiles = {}
        for p in members:
            profile = tuple(code for code in ROUTES if code in p["supported_criteria"].split(","))
            profiles.setdefault(profile, []).append(p)
        rows = []
        for profile, matching in sorted(profiles.items(), key=lambda item: (-len(item[1]), item[0])):
            names = ", ".join(ROUTES[code][1] for code in profile)
            marks = "".join('<i class="on">●</i>' if code in profile else '<i>·</i>' for code in ROUTES)
            count = len(matching)
            rows.append(f"""<details class="profile"><summary aria-label="{escape(names)} only, {count} {'paper' if count == 1 else 'papers'}">
              <span class="route-grid" aria-hidden="true">{marks}</span>
              <span class="profile-bar" aria-hidden="true"><i style="width:{count/len(papers):.3%}"></i></span>
              <span class="profile-total">{count}</span></summary>{paper_list(matching)}</details>""")
        name = escape(family)
        options.append(f'<option value="{index}">{name} ({len(members)})</option>')
        panels.append(f"""<div class="cohort" data-cohort="{index}"{'' if index == 0 else ' hidden'}>
          <div class="profile-key"><span class="route-grid">{headers}</span><span>Papers</span></div>
          {''.join(rows)}</div>""")
    outcomes = []
    for code, (key, name, _) in ROUTES.items():
        marks, lists = [], []
        for status, label in LABEL.items():
            matching = [p for p in papers if decisions[p["paper_id"], key]["status"] == status]
            for p in matching:
                pid = p["paper_id"]
                marks.append(f'<a class="outcome-dot {status.lower()}" href="papers.html#{pid}" tabindex="-1" '
                             f'title="{pid} · {label}" aria-label="{pid}, {label}"></a>')
            lists.append(f'<details class="verdict-list"><summary>{label} <span>{len(matching)}</span></summary>{paper_list(matching)}</details>')
        outcomes.append(f'<div class="route-outcomes" data-route="{code}"{"" if code == "G" else " hidden"}>'
                        f'<div class="outcome-field" aria-hidden="true">{"".join(marks)}</div>{"".join(lists)}</div>')
    route_options = "".join(f'<option value="{c}"{" selected" if c == "G" else ""}>{name}</option>' for c, (_, name, _) in ROUTES.items())
    return shell("Explore", f"""
<div class="page-title"><h1>Visual exploration</h1>
  <nav class="explore-index" aria-label="On this page"><a href="#study-map">Study map</a><a href="#timeline">Timeline</a><a href="#overlap">Route overlap</a><a href="#combinations">Exact combinations</a><a href="#outcomes">Claim outcomes</a></nav></div>
{study_map(papers)}
{publication_timeline(papers)}
{route_overlap(papers)}
<section class="home-section" id="combinations"><h2>Which routes occur together?</h2>
  <p class="explore-intro">Each row is one exact combination of supported routes. Select a row to see its papers.</p>
  <label class="cohort-control" hidden>Research family <select id="route-family">{''.join(options)}</select></label>
  <div class="profile-table">{''.join(panels)}</div>
  <p class="figure-note">S · Scaling &nbsp; K · Criticality &nbsp; C · Compression &nbsp; N · Novel basis &nbsp; G · Generalisation</p></section>
<section class="home-section" id="outcomes"><h2>What happened to each claim?</h2>
  <p class="explore-intro">Each square is one of the {len(papers)} included papers. Open a group to see how its claims were assessed.</p>
  <label class="cohort-control" hidden>Criterion <select id="outcome-route">{route_options}</select></label>
  <noscript><p>Generalisation</p></noscript>{''.join(outcomes)}</section>""", "Explore")


def paper_record(p, decisions):
    pid = p["paper_id"]
    supported = p["supported_criteria"].split(",")
    evidence = []
    for code, (key, name, _) in ROUTES.items():
        row = decisions[pid, key]
        status = LABEL[row["status"]]
        locators = page_links(row["pdf_pages"], source_url(p, row))
        verdict = row["status"].lower()
        evidence.append(f'<details class="decision" data-verdict="{verdict}"><summary><span>{name}</span><span class="status">{status}</span></summary>'
                        f'<p>{escape(row["resolution"])}</p><p><b>Controls examined.</b> {escape(row["relevant_controls"])}</p>{locators}</details>')
    authors = escape(p["authors_as_recorded"].replace("; ", ", "))
    metadata = " · ".join(escape(p[k]) for k in ("year", "venue_as_recorded") if p[k])
    names = " ".join(f'<span class="route-tag">{name}</span>' for code, (_, name, _) in ROUTES.items() if code in supported)
    url = source_url(p, decisions[pid, "SCALING"])
    return f"""
<details class="paper" id="{pid}" data-routes="{','.join(supported)}" data-family="{escape(p['research_family'])}" data-authors="{authors}">
  <summary><span class="paper-reference">{pid}</span>
    <strong class="paper-title">{escape(p['title'])}</strong>
    <span class="tags"><span class="sr-only">Evidence supports </span>{names}</span>
    <span class="year">{escape(p['year'])}</span><span class="toggle" aria-hidden="true"></span></summary>
  <div class="record"><div class="byline">{authors}<br>{metadata}</div>
    <p class="paper-family">{escape(p['research_family'])}</p>
    <h3>Why it qualified</h3><p>{escape(p['concise_inclusion_reason'])}</p>
    <h3>Criterion decisions</h3>{''.join(evidence)}
    <p class="paper-links"><a href="{url}">Read the paper ↗</a> <a class="permalink" href="#{pid}">Link to {pid}</a></p>
  </div>
</details>"""


def catalogue(papers, decisions):
    def facet(name, title, hint, options):
        choices = "".join(
            f'<label class="facet-choice"><input type="checkbox" name="{name}" value="{escape(value)}">'
            f'<span>{escape(label)}</span></label>' for value, label in options)
        return f"""<div class="facet-row" role="group" aria-labelledby="{name}-label">
          <span class="facet-name" id="{name}-label">{title} <small>{hint}</small></span>
          <div class="facet-choices">{choices}</div></div>"""

    routes = facet("route", "Supported routes", "match all", [(code, name) for code, (_, name, _) in ROUTES.items()])
    families = facet("family", "Research family", "match any", [(full, label) for full, (label, _) in FAMILIES.items()])
    sizes = sorted({len(p["supported_criteria"].split(",")) for p in papers})
    counts = facet("count", "Number of routes", "match any", [(str(n), f"Exactly {n}") for n in sizes])
    records = "".join(paper_record(p, decisions) for p in papers)
    return shell("Papers", f"""
<div class="page-title"><h1>Included papers</h1><p>Select a title to read its audit record.</p></div>
<div class="library"><form class="filters" id="filters" aria-label="Filter papers" hidden>
  <div class="facet-row search-row"><label class="facet-name" for="paper-search">Search</label>
    <div class="search-actions"><input id="paper-search" type="search" name="q" placeholder="Title, author or paper ID">
    <button type="reset">Clear filters</button></div></div>
  {routes}{families}{counts}</form>
<section class="library-results" aria-label="Included papers"><div class="result-bar"><span id="found" role="status">{len(papers)} papers</span>
  <a href="drafts/appendix_v2/included_72_metadata.tsv" download>Download TSV ↓</a></div>
  <div id="papers">{records}</div>
  <p id="no-results" hidden>No papers match these filters. <button type="button">Clear filters</button></p>
</section></div>""", "Papers")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reconciliation", type=Path, help="Refresh the public evidence extract from the final criterion reconciliation CSV")
    args = parser.parse_args()
    papers = sorted(read_rows(LEDGER), key=lambda p: int(p["paper_id"][1:]))
    if len(papers) != 72 or len({p["paper_id"] for p in papers}) != 72:
        raise ValueError("Expected 72 unique papers in the final published ledger.")
    if args.reconciliation:
        raw = [row for row in read_rows(args.reconciliation, ",") if row["verdict"] == "INCLUDE"]
        evidence_index(papers, raw)
        add_page_locators(raw)
        with EVIDENCE.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=EVIDENCE_FIELDS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
            writer.writeheader()
            writer.writerows(raw)
    decisions = evidence_index(papers, read_rows(EVIDENCE))
    (ROOT / "index.html").write_text(home(papers, decisions), encoding="utf-8")
    (ROOT / "papers.html").write_text(catalogue(papers, decisions), encoding="utf-8")
    (ROOT / "explore.html").write_text(explore(papers, decisions), encoding="utf-8")


if __name__ == "__main__":
    main()
