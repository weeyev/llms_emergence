"use strict";

function highlightSection() {
  const links = [...document.querySelectorAll("nav a")];
  const active = links.find(link => link.hash && link.hash === location.hash);
  if (document.getElementById("criteria")) {
    links.forEach(link => link.removeAttribute("aria-current"));
    (active || links[0]).setAttribute("aria-current", active ? "location" : "page");
  }
}

function initialiseCatalogue(form) {
  const search = form.elements.q;
  const choices = [...form.querySelectorAll("input[type=checkbox]")];
  const counter = document.getElementById("found");
  const empty = document.getElementById("no-results");
  const normalise = value => value.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase();
  const papers = [...document.querySelectorAll(".paper")].map(element => ({
    element,
    routes: element.dataset.routes.split(","),
    family: element.dataset.family,
    text: normalise([element.id, element.querySelector("strong").textContent, element.dataset.authors].join(" "))
  }));

  function filter() {
    const values = new FormData(form);
    const routes = values.getAll("route");
    const families = values.getAll("family");
    const counts = values.getAll("count");
    const terms = normalise(search.value.trim()).split(/\s+/);
    let total = 0;
    for (const paper of papers) {
      const matches = terms.every(term => paper.text.includes(term)) &&
        routes.every(route => paper.routes.includes(route)) &&
        (!families.length || families.includes(paper.family)) &&
        (!counts.length || counts.includes(String(paper.routes.length)));
      paper.element.hidden = !matches;
      if (matches) total++;
    }
    counter.textContent = total === papers.length ? total + " papers" : total + " of " + papers.length + " papers";
    empty.hidden = total > 0;
  }

  function saveFilters() {
    const url = new URL(location.href);
    for (const name of ["q", "route", "family", "count"]) url.searchParams.delete(name);
    for (const [name, value] of new FormData(form)) {
      if (value) url.searchParams.append(name, value);
    }
    const target = document.getElementById(url.hash.slice(1));
    if (target && target.hidden) url.hash = "";
    if (url.href !== location.href) history.replaceState(null, "", url);
  }

  function restore() {
    const params = new URLSearchParams(location.search);
    search.value = params.get("q") || "";
    for (const choice of choices) choice.checked = params.getAll(choice.name).includes(choice.value);
    filter();
    const paper = document.getElementById(location.hash.slice(1));
    if (paper?.classList.contains("paper") && !paper.hidden) {
      paper.open = true;
      requestAnimationFrame(() => paper.scrollIntoView({ block: "start" }));
    }
  }

  form.hidden = false;
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("input", () => { filter(); saveFilters(); });
  form.addEventListener("reset", event => {
    event.preventDefault();
    search.value = "";
    for (const choice of choices) choice.checked = false;
    filter();
    saveFilters();
    search.focus();
  });
  empty.querySelector("button").addEventListener("click", () => form.reset());
  window.addEventListener("hashchange", restore);
  window.addEventListener("popstate", restore);
  restore();
}

highlightSection();
window.addEventListener("hashchange", highlightSection);
const filters = document.getElementById("filters");
if (filters) initialiseCatalogue(filters);

function initialiseHeads(figure) {
  const {tokens, heads} = JSON.parse(figure.querySelector(".head-data").textContent);
  const slider = figure.querySelector("input");
  const maps = [...figure.querySelectorAll(".head-map")];
  const queryLabel = figure.querySelector(".query-control strong");
  function selectRow(row) {
    const label = i => tokens[i] + " [" + (i + 1) + "]";
    figure.style.setProperty("--row", row);
    slider.value = row + 1;
    queryLabel.textContent = label(row);
    const keys = heads.map(head => head[row]);
    maps.forEach((map, i) => {
      map.style.setProperty("--key", keys[i]);
      map.parentElement.querySelector(".key-label strong").textContent = label(keys[i]);
    });
    slider.setAttribute("aria-valuetext", "Query " + label(row) + ", local head attends most to " +
      label(keys[0]) + ", association head to " + label(keys[1]));
  }
  for (const map of maps) {
    function pick(event) {
      const rect = map.getBoundingClientRect();
      const row = Math.floor((event.clientY - rect.top) / rect.height * tokens.length);
      selectRow(Math.max(0, Math.min(tokens.length - 1, row)));
    }
    map.addEventListener("pointerdown", pick);
    map.addEventListener("pointermove", event => { if (event.pointerType === "mouse") pick(event); });
  }
  selectRow(Number(slider.value) - 1);
  slider.disabled = false;
  slider.addEventListener("input", () => selectRow(Number(slider.value) - 1));
}

document.querySelectorAll(".attention-figure").forEach(initialiseHeads);
const routeFamily = document.getElementById("route-family");
if (routeFamily) {
  function selectCohort() {
    for (const cohort of document.querySelectorAll(".cohort")) {
      cohort.hidden = cohort.dataset.cohort !== routeFamily.value;
    }
  }
  routeFamily.parentElement.hidden = false;
  routeFamily.addEventListener("change", selectCohort);
  selectCohort();
}

const studyMap = document.getElementById("study-map");
if (studyMap) {
  const selected = {family: "", profile: ""};
  const nodes = [...studyMap.querySelectorAll(".map-node")];
  const lines = [...studyMap.querySelectorAll(".map-line")];
  const records = [...studyMap.querySelectorAll(".map-records li")];
  const count = studyMap.querySelector("[role=status]");
  const clear = studyMap.querySelector(".map-clear");

  function matches(data) {
    return (!selected.family || data.family === selected.family) &&
      (!selected.profile || data.profile === selected.profile);
  }

  function paintMap() {
    let total = 0;
    records.forEach(record => {
      record.hidden = !matches(record.dataset);
      if (!record.hidden) total++;
    });
    lines.forEach(line => line.classList.toggle("is-muted", !matches(line.dataset)));
    for (const node of nodes) {
      const axis = node.hasAttribute("data-family") ? "family" : "profile";
      node.setAttribute("aria-pressed", String(selected[axis] === node.dataset[axis]));
    }
    count.textContent = total + (total === 1 ? " matching paper" : " matching papers");
    clear.hidden = !selected.family && !selected.profile;
  }
  nodes.forEach(node => node.addEventListener("click", () => {
    const axis = node.hasAttribute("data-family") ? "family" : "profile";
    selected[axis] = selected[axis] === node.dataset[axis] ? "" : node.dataset[axis];
    paintMap();
  }));
  clear.addEventListener("click", () => {
    selected.family = selected.profile = "";
    paintMap();
    nodes[0].focus();
  });
}

const outcomeRoute = document.getElementById("outcome-route");
if (outcomeRoute) {
  function showOutcome() {
    for (const panel of document.querySelectorAll(".route-outcomes")) panel.hidden = panel.dataset.route !== outcomeRoute.value;
  }
  outcomeRoute.parentElement.hidden = false;
  outcomeRoute.addEventListener("change", showOutcome);
  showOutcome();
}

const timeline = document.getElementById("timeline");
if (timeline) {
  function openYear(hash) {
    const year = document.getElementById(hash.slice(1));
    if (year && year.classList.contains("year-record")) {
      timeline.querySelector(".years-index").open = true;
      year.open = true;
    }
  }
  timeline.querySelectorAll(".year-tick").forEach(link =>
    link.addEventListener("click", () => openYear(link.hash)));
  window.addEventListener("hashchange", () => openYear(location.hash));
  openYear(location.hash);
}

const overlap = document.getElementById("overlap");
if (overlap) {
  const nodes = [...overlap.querySelectorAll("[data-node]")];
  function choose(code) {
    for (const node of nodes) {
      if (node.dataset.node === code) node.setAttribute("aria-current", "true");
      else node.removeAttribute("aria-current");
    }
    const edges = [...overlap.querySelectorAll("[data-pair]")];
    // Draw the selected links last, leaving the narrowest ones visible.
    edges.sort((a, b) => Number(b.getAttribute("stroke-width")) - Number(a.getAttribute("stroke-width")));
    for (const edge of edges) {
      const active = edge.dataset.pair.includes(code);
      edge.classList.toggle("active", active);
      if (active) edge.parentNode.appendChild(edge);
    }
    for (const group of overlap.querySelectorAll(".overlap-group")) {
      group.hidden = group.id !== "overlap-" + code;
    }
  }
  function restoreRoute() {
    const node = nodes.find(el => el.getAttribute("href") === location.hash);
    if (node) choose(node.dataset.node);
  }
  for (const node of nodes) {
    node.addEventListener("click", event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      choose(node.dataset.node);
    });
  }
  choose("K");
  restoreRoute();
  window.addEventListener("hashchange", restoreRoute);
}
