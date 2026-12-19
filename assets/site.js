"use strict";
const $ = selector => document.querySelector(selector);
const menu = $("#menu");
function toggleMenu(open) {
  menu.setAttribute("aria-expanded", String(open));
  menu.firstElementChild.src = "assets/garage/" + (open ? "x" : "menu") + ".svg";
}
menu.onclick = () => toggleMenu(menu.getAttribute("aria-expanded") !== "true");
document.addEventListener("click", event => {
  if (menu.getAttribute("aria-expanded") === "true" && !menu.contains(event.target)) toggleMenu(false);
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    toggleMenu(false);
    menu.focus();
  }
});

const list = $("#tutorial-list");
const count = $("#results-count");
const search = $("#search-input");
const filters = document.querySelectorAll("[data-filter]");
const normalize = text => text.toLowerCase().replaceAll("calliper","caliper")
  .replaceAll("tyre","tire").replaceAll("footpeg","foot peg").replaceAll("skidplate","skid plate");
const reader = (item, model) => "workshop.html?" + new URLSearchParams({
  guide: item.slug, step: 0, model: model && model !== "all" ? model : item.applicable_models[0]
});
const label = item => item.title.replace(/^remove and install (the |both )?/i,"");
const steps = item => (item.illustrated ? "Unverified · " : "") + item.guide.steps.length + " steps";
const covers = new Map([["front brake caliper", 2], ["foot pegs", 1], ["skid plate", 4],
  ["rear wheel", 6], ["Stark Phone", 2]]);
const priority = item => {
  const index = Array.from(covers.keys()).indexOf(label(item));
  return index < 0 ? covers.size : index;
};

function library(items) {
  const featured = items.find(item => item.slug === "remove-and-install-rear-wheel-stark-varg");
  if (featured) {
    $("#featured-info").textContent = featured.applicability_label + "  •  " + steps(featured);
    $("#open").href = reader(featured);
    $(".hero").hidden = false;
  }
  items.sort((a,b) => priority(a) - priority(b));
  function render() {
    const model = $('[data-filter][aria-pressed="true"]').dataset.filter;
    const words = normalize(search.value.trim()).split(/\s+/);
    list.replaceChildren();
    for (const item of items) {
      if (model !== "all" && !item.applicable_models.includes(model)) continue;
      const haystack = normalize([item.full_title, item.keywords, item.category,
        item.applicability_label, ...item.guide.preparation].join(" "));
      if (!words.every(word => haystack.includes(word))) continue;
      const row = $("#row").content.firstElementChild.cloneNode(true);
      const title = label(item);
      const images = item.guide.images;
      const image = images[(covers.get(title) || 1) - 1] || images[0];
      const suffix = "?revision=" + item.guide.revision;
      row.querySelector(".thumb").src = (item.illustrated ? "illustrated/" : "guides/") + item.slug + "/assets/screenshots/" + image + suffix;
      row.querySelector("h3").textContent = title;
      row.querySelector("small").textContent = item.applicability_label + "  ·  " + steps(item);
      row.querySelector(".reader-link").href = reader(item, model);
      const pdf = row.querySelector(".row-link-primary");
      pdf.href = item.pdf_url + suffix;
      pdf.setAttribute("aria-label", item.full_title + " PDF");
      const video = row.querySelector(".video");
      video.href = item.video_url;
      video.setAttribute("aria-label", item.full_title + " video");
      list.append(row);
    }
    const n = list.childElementCount;
    count.textContent = n + (n === 1 ? " guide" : " guides");
    if (!n) {
      const reset = document.createElement("button");
      reset.textContent = "No matches. Clear filters";
      reset.onclick = () => { search.value = ""; filters[0].click(); search.focus(); };
      list.append(reset);
    }
  }
  filters.forEach(button => button.onclick = () => {
    filters.forEach(b => b.setAttribute("aria-pressed", String(b === button)));
    render();
  });
  search.oninput = render;
  render();
}

fetch("data/library.json").then(response => response.json()).then(data => {
  const reviewed = data.tutorials.filter(item => item.pdf_url && item.guide?.draft === false &&
    !item.guide.limited && !item.blocked);
  library(reviewed.concat((data.illustrated || []).filter(item =>
    item.illustrated && item.guide?.limited && item.guide.draft && item.pdf_url)));
}).catch(() => {
  count.textContent = "";
  list.textContent = "Guides unavailable. Check your connection and refresh.";
});
