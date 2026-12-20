"use strict";
const app = document.querySelector("#app");
const panel = document.querySelector("#panel");
const message = document.querySelector("#message");
let catalog, active, step, lock, keepAwake = false, noticeTimer;
const portable = Boolean(window.preview);
const prefix = portable ? "#" : "?";
const params = () => new URLSearchParams(portable ? location.hash.slice(1) : location.search);
const storage = {
  get(key) {
    try { return JSON.parse(localStorage.getItem("workshop:" + key)); }
    catch { return null; }
  },
  set(key, value) {
    try { localStorage.setItem("workshop:" + key, JSON.stringify(value)); }
    catch { notify("Storage unavailable. Progress will not be saved."); }
  }
};
function notify(text) {
  clearTimeout(noticeTimer);
  message.textContent = text;
  noticeTimer = setTimeout(() => message.textContent = "", 5000);
}
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function box(cls, ...children) {
  const div = el("div", "", cls);
  div.append(...children);
  return div;
}
function button(text, action, cls, label) {
  const b = el("button", text, cls);
  b.onclick = action;
  if (label) b.setAttribute("aria-label", label);
  return b;
}
function link(text, url, cls) {
  const a = el("a", text, cls);
  a.href = url;
  return a;
}
function show(title, ...children) {
  panel.className = "";
  panel.replaceChildren(box("flex", el("h2", title), button("Close", () => panel.close(), "plain")), ...children);
  if (!panel.open) panel.showModal();
  panel.scrollTop = 0;
}
function go(query, replace = false) {
  history[replace ? "replaceState" : "pushState"](null, "", prefix + query);
  route();
}
function select(label, values, current) {
  const s = el("select");
  s.setAttribute("aria-label", label);
  for (const v of values) s.add(new Option(v, v));
  if (values.includes(current)) s.value = current;
  return s;
}
function normalize(text) {
  return text.toLowerCase().replaceAll("calliper", "caliper").replaceAll("tyre", "tire")
    .replaceAll("skidplate", "skid plate").replaceAll("footpeg", "foot peg")
    .replaceAll("sump plug", "drain plug").replace(/[^a-z0-9.]+/g, " ").trim();
}
function openGuide(item, index) {
  const q = params();
  q.set("guide", item.slug);
  q.set("step", index);
  go(q);
}
const progressKey = item => item.slug + ":" + item.guide.revision;
function versionedPath(item, path) {
  if (portable) {
    const files = window.preview.files;
    if (!files[path].startsWith("blob:")) {
      const bytes = Uint8Array.from(atob(files[path]), c => c.charCodeAt(0));
      const type = path.endsWith(".pdf") ? "application/pdf" : "image/jpeg";
      files[path] = URL.createObjectURL(new Blob([bytes], {type}));
    }
    return files[path];
  }
  return path + "?revision=" + item.guide.revision;
}
function masthead(action, label) {
  const title = el("div", "", "brand");
  title.append(el("b","VARG"),el("em","/"),"Workshop");
  return box("masthead", title, button("",action,"menu",label));
}
function library() {
  const q = params();
  const model = select("Bike model", ["All models", ...new Set(catalog.flatMap(i=>i.applicable_models))], q.get("model") || storage.get("model"));
  const category = select("System", ["All systems", ...new Set(catalog.map(i => i.category))], q.get("system"));
  const modes = {"Workshop":"Workshop","Torque Finder":"Torque Finder",Favorites:"Saved",Offline:"Offline"};
  let mode = Object.keys(modes).includes(q.get("view")) ? q.get("view") : "Workshop";
  const tabs = box("views");
  for (const [value,label] of Object.entries(modes)) {
    const tab = button(label, () => {mode=value;render();});
    tab.value = value;
    tabs.append(tab);
  }
  const search = el("input");
  search.type = "search";
  search.placeholder = "Search parts, actions or tools";
  search.setAttribute("aria-label", search.placeholder);
  search.value = q.get("q") || "";
  const results = el("div");
  const count = el("p");
  count.setAttribute("aria-live","polite");
  const save = button("Save model offline", async () => {
    const items = catalog.filter(i => i.guide && i.applicable_models.includes(model.value));
    if (!items.length) return notify("Choose a model with Workshop guides first.");
    save.disabled = true;
    try {
      for (const item of items) await download(item);
      notify("Saved " + items.length + " Workshop guides.");
    } catch (e) { notify(e.message); }
    finally { save.disabled = false; render(); }
  });
  const mainMenu = () => show("Workshop", ...(portable ? [] : [link("Guide library","index.html#library")]),
    ...Array.from(tabs.children,tab=>button(tab.textContent,()=>{panel.close();tab.click();})));
  const notice = el("p","","notice");
  const page = box("library",box("flex",el("h1","Workshop"),portable ? el("small","Review copy") : link("Library","index.html#library","plain")),
    search, box("filters", model, category), tabs, box("flex wrap status",count,save), notice, results);
  app.replaceChildren(masthead(mainMenu,"Workshop menu"), page);
  function render() {
    for (const tab of tabs.children) tab.setAttribute("aria-pressed", String(mode===tab.value));
    notice.hidden = !portable && mode !== "Torque Finder";
    notice.textContent = portable ? "Drafts for review only. Do not use for service." : "Manual settings only. Confirm the model and hardware before work.";
    storage.set("model", model.value);
    const state = new URLSearchParams({model:model.value, system:category.value, view:mode, q:search.value});
    history.replaceState(null, "", prefix + state);
    results.replaceChildren();
    const words = normalize(search.value).split(" ");
    const match = text => words.every(w => normalize(text).includes(w));
    const filtered = catalog.filter(i => (!model.selectedIndex || i.applicable_models.includes(model.value)) &&
      (!category.selectedIndex || category.value === i.category));
    save.hidden = mode!=="Workshop" || portable || !model.selectedIndex || !filtered.some(i => i.guide);
    for (const i of filtered) {
      const g = i.guide;
      const favorite = storage.get("fav:" + i.slug);
      const saved = portable || g && storage.get("offline:" + progressKey(i));
      if ((mode === "Workshop" && !g) || (mode === "Favorites" && !favorite) ||
          (mode === "Offline" && !saved)) continue;
      if (mode === "Torque Finder") {
        g?.steps.forEach((s, n) => {
          if (i.illustrated || g.limited || s.disputed || s.torque_source !== "manual" || !s.torque_nm || !match([i.title,s.component,s.title].join(" "))) return;
          let preview;
          if (s.reference_view) {
            preview = el("p","Partial view. Open the step to identify the correct fastener.","notice");
          } else {
            preview = el("img");
            preview.src = imagePath(i, n);
            preview.alt = s.component;
            preview.width = 140;
          }
          results.append(box("card",el("small",i.applicability_label+" · "+i.title+(i.illustrated?" · Unverified":g.draft?" · Draft":"")),
            preview,el("h2",s.component+" · "+s.torque_nm+" Nm"),el("p",sourceText(s)),
            button("View step "+(n+1),()=>openGuide(i,n+1))));
        });
        continue;
      }
      if (!match([i.full_title,i.category,i.keywords,g?.preparation.join(" ")].join(" "))) continue;
      const star = button(favorite ? "★" : "☆", () => {storage.set("fav:"+i.slug,!favorite);render();},"plain","Favorite "+i.title);
      star.setAttribute("aria-pressed", Boolean(favorite));
      const card = box("card guide");
      if (g) {
        const index = storage.get(progressKey(i)) || 0;
        const cover = el("img");
        cover.loading = "lazy";
        cover.onerror = () => {cover.hidden = true;};
        if (navigator.onLine || saved) cover.src = imagePath(i, Math.max(0,index-1));
        else cover.hidden = true;
        cover.alt = "";
        const open = button("",()=>openGuide(i,index),"primary");
        const name = i.title.replace(/^remove and install (the |both )?/i,"");
        open.append(cover,box("summary",el("strong",name),el("small",i.applicability_label+" · "+g.steps.length+" steps"+(i.illustrated?" · Unverified":g.draft?" · Draft":"")),
          el("span",index?"Resume "+index:"Prepare","action")));
        const actions = box("row-actions",star);
        if (!portable) actions.append(button(saved?"Refresh offline":"Save offline",async e=>{
          e.currentTarget.disabled = true;
          try {await download(i);notify("Saved on this device.");}
          catch (err) {notify(err.message);}
          render();
        },"save"));
        actions.append(link("PDF",versionedPath(i,i.pdf_url),"pdf"));
        card.append(open, actions);
        if (index) card.append(button("Prepare",()=>openGuide(i,0),"plain prepare"));
      } else card.append(el("small",i.blocked?"Conflicting instructions · blocked":i.video_only?"New · video only":"Legacy · review pending"));
      if (!i.blocked && !g) card.append(link("Stark video",i.video_url,"plain film"));
      results.append(card);
    }
    count.textContent = results.childElementCount + (mode==="Torque Finder"?" torque entries":" guides");
    if (!results.childElementCount) results.append(el("p","No matches. Try another model, system or search term."));
  }
  search.oninput = model.onchange = category.onchange = render;
  render();
}
function imagePath(item, n) {
  return versionedPath(item, (portable ? "videos/" : item.illustrated ? "illustrated/" : "guides/")+item.slug+"/assets/screenshots/"+item.guide.images[n]);
}
function sourceText(s) {
  if (s.torque_source==="part") return "Stark parts · "+s.torque_reference;
  return (s.torque_source==="manual"?"Manual-matched · ":"Video-sourced · ")+s.torque_reference;
}
function photoFor(item, n, large=false) {
  const s = item.guide.steps[n];
  const img = el("img");
  img.src = imagePath(item,n);
  img.alt = s.reference_view ? "Reference view only. See the step for identification." : s.title;
  img.onerror = () => notify("Image unavailable. Check your connection before continuing.");
  const frame = button("", () => {
    if (large) frame.classList.toggle("magnify");
    else {
      const title = item.illustrated ? "Unverified · "+s.title : s.reference_view ? "Reference view only" : s.title;
      const warning = s.uncertainty ? (s.notice_label || "Unresolved specification")+" · "+s.uncertainty : s.body;
      const notes = [];
      if (item.illustrated) {
        notes.push(el("p",warning,s.uncertainty ? "notice" : "source"));
        if (s.safety_check) notes.push(el("p","Safety check · "+s.safety_check,"source"));
        if (s.uncertainty) notes.push(el("p",s.body,"source"));
        if (s.catalog_reference) notes.push(el("strong","Stark parts catalog only · "+s.catalog_reference,"source"));
        if (s.verified_instruction) notes.push(el("strong","Verified instruction · "+s.verified_instruction,"source"));
        const crop = item.source_family === "MX" ? "Cropped frame" : "";
        const partial = s.reference_view ? "Action not fully visible" : "";
        if (crop || partial) notes.push(el("small",[crop,partial].filter(Boolean).join(" · ")));
      }
      show(title, ...notes, box("zoom-wrap",photoFor(item,n,true)));
      panel.className="large";
    }
  }, "photo", "Zoom image");
  frame.append(img);
  const a = s.annotation;
  if (a) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 640 360");
    const x = a.x*640, y = a.y*360, dx = x>320?-1:1, dy = y>180?-1:1;
    const path = document.createElementNS(svg.namespaceURI,"path");
    path.setAttribute("d","M"+(x+dx*78)+" "+(y+dy*78)+" L"+(x+dx*12)+" "+(y+dy*12)+" m0 "+dy*25+" v"+(-dy*25)+" h"+dx*25);
    path.setAttribute("fill","none");
    path.setAttribute("stroke","#ffde53");
    path.setAttribute("stroke-width","7");
    svg.append(path);
    const text = document.createElementNS(svg.namespaceURI,"text");
    text.setAttribute("x",Math.max(115,Math.min(525,x+dx*85)));
    text.setAttribute("y",y+dy*93+6);
    text.setAttribute("text-anchor","middle");
    text.setAttribute("style","font:bold 21px sans-serif;stroke:#141414;stroke-width:6;paint-order:stroke;fill:white");
    text.textContent = a.label;
    svg.append(text);
    frame.append(svg);
  }
  if (!large) frame.append(el("span","⤢","expand"));
  return frame;
}
async function wake() {
  if (!keepAwake || document.hidden || lock) return;
  try {
    const acquired = await navigator.wakeLock.request("screen");
    if (!keepAwake) return acquired.release();
    lock = acquired;
    lock.onrelease = () => {if (lock === acquired) lock = null;};
  } catch {
    keepAwake = false;
    if (panel.open) panel.prepend(el("p","Screen lock unavailable or denied.","notice"));
    else notify("Could not keep the screen on.");
  }
}
function release() {
  keepAwake = false;
  lock?.release();
  lock = null;
}
document.addEventListener("visibilitychange",wake);
window.addEventListener("pagehide",release);
function menu() {
  const toggle = button(keepAwake?"Allow screen sleep":"Keep screen on",async()=>{
    if (keepAwake) release();
    else {keepAwake=true;await wake();}
    toggle.textContent=keepAwake?"Allow screen sleep":"Keep screen on";
  });
  show("Guide contents",toggle,button("Preparation",()=>jump(0)),
    ...active.guide.steps.map((s,i)=>button((storage.get(progressKey(active)+":"+i)?"✓ ":"")+(i+1)+". "+s.title,()=>jump(i+1))));
}
function jump(n) {
  const q = params();
  q.set("step",n);
  go(q,true);
}
function closeGuide() {
  const q = params();
  q.delete("guide");q.delete("step");
  go(q,true);
}
function reader() {
  const g = active.guide;
  const n = g.steps.length;
  const header = el("header");
  const name = el("strong");
  name.append(el("small","VARG "+active.applicability_label+(active.illustrated?" · Unverified":g.draft?" · Draft":" · Independent reference")),step ? active.title.replace(/^remove and install (the |both )?/i,"") : active.title);
  header.append(button("‹",closeGuide,"plain","Close guide"), name);
  const view=box("reader",header);
  app.replaceChildren(masthead(menu,"Guide contents"),view);
  if (g.draft) {
    header.title = "Draft for visual review only";
  }
  if (!step) {
    app.className="prep";
    view.className="";
    view.append(box("detail",el("h1","Before you start"),el("p",active.illustrated?"Unverified guide. Use for visual reference only. Follow the matching Stark service or owner manual over the video.":g.draft?"Draft for review. Confirm the model and official procedure before service.":"Independent reference. Not physically tested. Match your model and hardware. Follow the Stark service or owner manual over the video.","notice"),...g.preparation.map(t=>el("p",t)),
      button("Start · "+n+" steps",()=>jump(1),"primary"),link("Stark video",active.video_url,"plain"),...(portable ? [] : [link("PDF",versionedPath(active,active.pdf_url),"plain")])));
    return;
  }
  storage.set(progressKey(active),step);
  const s=g.steps[step-1];
  const progress=el("div");
  progress.style.width=(100*step/n)+"%";
  const doneKey=progressKey(active)+":"+(step-1);
  const doneLabel = active.illustrated ? "✓ Viewed" : "✓ Done";
  const markLabel = active.illustrated ? "Mark viewed" : "Mark done";
  const tick=button(storage.get(doneKey)?doneLabel:markLabel,()=>{
    storage.set(doneKey,!storage.get(doneKey));tick.textContent=storage.get(doneKey)?doneLabel:markLabel;
  },"plain");
  const status=box("progress",box("flex",el("strong",step+" / "+n+" · "+(s.section || "Procedure")),tick),box("line",progress));
  const detail=box("detail",el("h1",s.title));
  if (s.safety_check) detail.append(el("p","Safety check · "+s.safety_check,"source"));
  if (s.uncertainty) detail.append(el("p",(s.notice_label || "Unresolved specification")+" · "+s.uncertainty,"notice"));
  if (s.reference_view) detail.append(el("p","Reference view · action not fully visible","notice"));
  if (s.body && s.body!==s.title+".") detail.append(el("p",s.body.replaceAll("**","")));
  if (s.catalog_reference) detail.append(el("strong","Stark parts catalog only · "+s.catalog_reference,"source"));
  if (s.verified_instruction) detail.append(el("strong","Verified instruction · "+s.verified_instruction));
  if (s.torque_nm) detail.append(box("spec",el("span",s.component),el("strong",s.torque_nm+" Nm")),el("p",sourceText(s),"source"));
  const time=Math.floor(s.timestamp);
  const url=new URL(active.video_url);
  url.searchParams.set("t",time+"s");
  const video=link("▶  Stark video  "+Math.floor(time/60)+":"+String(time%60).padStart(2,"0"),url,"plain");
  video.target="_blank";video.rel="noopener";
  const references=box("flex wrap source",video);
  if (active.illustrated && active.source_family==="MX") references.append(el("span","Cropped frame"));
  if (s.torque_source==="manual") {
    const doc = s.torque_url || g.references?.find(url=>url.includes(s.torque_reference.split(" ")[0]+"_EN.pdf"));
    if (doc) references.append(link("Manual",doc));
  }
  if (s.part_url) references.append(link("Stark part",s.part_url));
  for (const r of s.related || []) {
    if (r.slug && catalog.some(i=>i.slug===r.slug && i.guide)) {
      references.append(button(r.title,()=>openGuide(catalog.find(i=>i.slug===r.slug),0)));
    } else if (r.url?.startsWith("https://")) references.append(link(r.title,r.url));
  }
  references.classList.add("under-photo");
  if (step === n && g.checks.length) detail.append(el("h2",active.illustrated?"Verification needed":"Final checks"),...g.checks.map(t=>el("p",t)));
  const foot=el("footer");
  foot.append(button("‹",()=>jump(step-1),"","Previous step"),button(step<n?"Next step   →":"Return to guides",()=>step<n?jump(step+1):closeGuide(),"primary"));
  view.append(status,photoFor(active,step-1),detail,references,foot);
}
function route() {
  panel.close();
  const q=params();
  if (active && active.slug !== q.get("guide")) release();
  active=catalog.find(i=>i.slug===q.get("guide") && i.guide);
  step=Number(q.get("step"));
  app.className="";
  if (!active) {release();library();}
  else {
    if (!Number.isInteger(step)||step<0||step>active.guide.steps.length) step=0;
    reader();
  }
  window.scrollTo(0,0);
}
async function download(item) {
  if (!registration || !navigator.serviceWorker || !window.caches || !navigator.onLine) throw Error("Offline storage needs a secure online connection.");
  if (!await registration) throw Error("Offline storage unavailable.");
  await navigator.serviceWorker.ready;
  const cache=await caches.open("guide-"+progressKey(item));
  await cache.addAll([versionedPath(item,item.pdf_url),...item.guide.steps.map((_,i)=>imagePath(item,i))]);
  storage.set("offline:"+progressKey(item),true);
}
const registration = !portable && "serviceWorker" in navigator && location.protocol !== "file:" && navigator.serviceWorker.register("workshop-sw.js").catch(()=>{notify("Offline support unavailable.");return null;});
const dataset = portable ? Promise.resolve(window.preview) : fetch("data/library.json").then(r=>r.json());
dataset.then(data=>{
  catalog=portable ? data.tutorials : data.tutorials.filter(i=>i.guide?.draft===false && !i.guide.limited && !i.blocked);
  if (!portable) catalog.push(...(data.illustrated || []).filter(i =>
    i.illustrated && i.guide?.limited && i.guide.draft && i.pdf_url));
  window.addEventListener("popstate",route);
  route();
}).catch(()=>app.textContent="Workshop data unavailable. Reconnect to load the library.");
