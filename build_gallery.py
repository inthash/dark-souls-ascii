"""
Builds the standalone Dark Souls ASCII Gallery (gallery/index.html),
CONTACT_SHEET.png, manifest.json, and README.md from meta/*.json.
"""
from __future__ import annotations

import html
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\New\dark_souls_ascii")
META_DIR = ROOT / "meta"
GALLERY_DIR = ROOT / "gallery"
OUT_HTML = GALLERY_DIR / "index.html"
OUT_SHEET = ROOT / "CONTACT_SHEET.png"
OUT_MANIFEST = ROOT / "manifest.json"
OUT_README = ROOT / "README.md"


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_contact_sheet(items: list[dict]) -> None:
    if not items:
        return
    cols = 4
    rows = (len(items) + cols - 1) // cols
    tw, th = 416, 285
    pad = 16
    cap_h = 34
    sheet_w = pad + cols * (tw + pad)
    sheet_h = 74 + rows * (th + cap_h + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 6, 6))
    dr = ImageDraw.Draw(sheet)
    f_title = load_font(28)
    f_cap = load_font(14)

    dr.text((pad, 18), "DARK SOULS // ASCII CRT GIF COLLECTION", fill=(255, 182, 68), font=f_title)
    dr.text((sheet_w - 300, 26), f"{len(items)} BONFIRE REELS  //  832x570", fill=(214, 78, 42), font=f_cap)

    frac_map = {
        "02_bonfire_lit": 0.62,
        "03_you_died": 0.72,
        "05_artorias_abysswalker": 0.56,
        "10_mimic_chest": 0.62,
    }
    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad + c * (tw + pad)
        y = 74 + r * (th + cap_h + pad)
        gif_path = ROOT / item["gif"]
        if gif_path.exists():
            with Image.open(gif_path) as im:
                n_frames = getattr(im, "n_frames", 1)
                pick = min(n_frames - 1, max(0, int(n_frames * frac_map.get(item["id"], 0.55))))
                im.seek(pick)
                frame = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                sheet.paste(frame, (x, y))
        dr.rectangle([x - 1, y - 1, x + tw, y + th], outline=(224, 152, 54), width=1)
        dr.rectangle([x, y + th, x + tw, y + th + cap_h - 4], fill=(18, 13, 10))
        label = f"{idx+1:02d}  {item['title']}"
        if len(label) > 46:
            label = label[:43] + "..."
        dr.text((x + 8, y + th + 6), label, fill=(246, 232, 206), font=f_cap)

    sheet.save(OUT_SHEET)
    print(f"Saved {OUT_SHEET} ({sheet.size})")


def build_html(items: list[dict]) -> None:
    GALLERY_DIR.mkdir(parents=True, exist_ok=True)
    categories = ["ALL"] + sorted(list({it["category"] for it in items}))
    payload = []
    for idx, it in enumerate(items, 1):
        txt_path = ROOT / it["ascii"]
        raw_ascii = txt_path.read_text(encoding="utf-8") if txt_path.exists() else ""
        payload.append({
            **it,
            "num": f"{idx:02d}",
            "gif_rel": "../" + it["gif"].replace("\\", "/"),
            "ascii_rel": "../" + it["ascii"].replace("\\", "/"),
            "raw_ascii": raw_ascii,
        })

    data_json = json.dumps(payload, ensure_ascii=True).replace("</", "<\\/")
    tabs_html = "\n".join(
        f'<button class="tab{" active" if i == 0 else ""}" data-cat="{html.escape(cat)}">{html.escape(cat)}</button>'
        for i, cat in enumerate(categories)
    )
    total_kb = sum(float(it.get("size_kb", 0)) for it in items)
    total_frames = sum(int(it.get("frames", 0)) for it in items)

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Dark Souls // ASCII Bonfire Archive</title>
<style>
  :root {{
    --bg: #080607;
    --panel: #130e0c;
    --panel-2: #1c130f;
    --ember: #ff9c2a;
    --gold: #f5c96a;
    --crimson: #c92a2a;
    --moon: #9cc6ff;
    --ink: #f4ead8;
    --muted: #a69580;
    --border: rgba(245,201,106,0.28);
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    background: radial-gradient(circle at 50% 0%, #2a1409 0%, var(--bg) 52%, #040304 100%);
    color: var(--ink);
    font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
    min-height: 100vh;
  }}
  body::after {{
    content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 999;
    background: repeating-linear-gradient(to bottom, rgba(255,255,255,0) 0px, rgba(255,255,255,0) 2px, rgba(0,0,0,0.16) 3px);
    opacity: 0.42;
  }}
  header {{
    max-width: 1480px; margin: 0 auto; padding: 34px 28px 18px;
    border-bottom: 1px solid var(--border);
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 18px;
  }}
  .brand h1 {{
    margin: 0; font-size: clamp(1.8rem, 3.4vw, 2.9rem); letter-spacing: 0.14em;
    color: var(--gold); text-shadow: 0 0 18px rgba(255,140,36,0.6), 0 2px 0 rgba(120,24,12,0.8);
  }}
  .brand h1 span {{ color: var(--ember); }}
  .brand p {{
    margin: 8px 0 0; color: var(--muted); font-size: 0.86rem; letter-spacing: 0.16em; text-transform: uppercase;
  }}
  .stats {{ display: flex; gap: 14px; flex-wrap: wrap; font-size: 0.8rem; color: var(--muted); }}
  .stat {{ background: rgba(24,16,12,0.88); border: 1px solid rgba(255,156,42,0.35); padding: 8px 12px; letter-spacing: 0.08em; }}
  .stat strong {{ color: var(--gold); }}
  nav.tabs {{
    max-width: 1480px; margin: 18px auto 0; padding: 0 28px;
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  }}
  .tab {{
    background: var(--panel); color: var(--muted); border: 1px solid rgba(166,149,128,0.28);
    padding: 7px 14px; cursor: pointer; font: inherit; font-size: 0.8rem; letter-spacing: 0.08em; text-transform: uppercase;
  }}
  .tab:hover {{ color: var(--gold); border-color: var(--ember); }}
  .tab.active {{ color: #0b0705; background: var(--gold); border-color: var(--gold); font-weight: bold; box-shadow: 0 0 16px rgba(255,156,42,0.45); }}
  .search-wrap {{ margin-left: auto; }}
  #search {{ background: var(--panel); color: var(--ink); border: 1px solid var(--border); padding: 7px 12px; font: inherit; font-size: 0.82rem; width: 220px; outline: none; }}
  main {{ max-width: 1480px; margin: 22px auto 64px; padding: 0 28px; display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; }}
  .card {{ background: var(--panel); border: 1px solid rgba(245,201,106,0.22); overflow: hidden; cursor: pointer; display: flex; flex-direction: column; transition: transform .16s ease, border-color .16s ease, box-shadow .16s ease; }}
  .card:hover {{ transform: translateY(-4px); border-color: var(--ember); box-shadow: 0 0 24px rgba(255,120,24,0.28); }}
  .thumb-box {{ background: #040304; position: relative; aspect-ratio: 832 / 570; overflow: hidden; border-bottom: 1px solid rgba(245,201,106,0.16); }}
  .thumb-box img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .badge-l {{ position: absolute; top: 8px; left: 8px; background: rgba(8,6,5,0.86); border: 1px solid var(--gold); color: var(--gold); font-size: 0.7rem; padding: 2px 7px; letter-spacing: 0.1em; }}
  .badge-r {{ position: absolute; top: 8px; right: 8px; background: rgba(201,42,42,0.24); border: 1px solid rgba(255,156,42,0.65); color: #ffe0b5; font-size: 0.66rem; padding: 2px 6px; letter-spacing: 0.06em; text-transform: uppercase; }}
  .meta {{ padding: 12px 14px 14px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
  .meta h3 {{ margin: 0; font-size: 0.94rem; color: var(--gold); line-height: 1.3; }}
  .meta p {{ margin: 0; font-size: 0.76rem; color: var(--muted); line-height: 1.45; flex: 1; }}
  .meta-row {{ display: flex; justify-content: space-between; font-size: 0.7rem; color: var(--ember); border-top: 1px dashed rgba(245,201,106,0.16); padding-top: 7px; margin-top: 4px; }}
  .modal-back {{ position: fixed; inset: 0; background: rgba(4,3,3,0.92); backdrop-filter: blur(6px); display: none; align-items: center; justify-content: center; z-index: 1000; padding: 20px; }}
  .modal-back.open {{ display: flex; }}
  .modal {{ width: min(1060px, 100%); max-height: 94vh; overflow: auto; background: var(--panel-2); border: 1px solid var(--gold); box-shadow: 0 0 40px rgba(255,130,32,0.26); padding: 18px 20px 22px; }}
  .modal-head {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; border-bottom: 1px solid rgba(245,201,106,0.18); padding-bottom: 12px; margin-bottom: 14px; }}
  .modal-head h2 {{ margin: 0; font-size: 1.15rem; color: var(--gold); }}
  .modal-head .sub {{ font-size: 0.75rem; color: var(--ember); margin-top: 3px; }}
  .btn {{ background: var(--panel); color: var(--ink); border: 1px solid var(--gold); padding: 6px 12px; font: inherit; font-size: 0.78rem; cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 6px; }}
  .btn:hover {{ background: var(--gold); color: #0a0705; font-weight: bold; }}
  .btn.alt {{ border-color: var(--ember); }}
  .btn.alt:hover {{ background: var(--ember); color: #0a0705; }}
  .view-tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; align-items: center; }}
  .stage-img {{ width: 100%; border: 1px solid rgba(255,156,42,0.45); display: block; background: #000; }}
  pre.ascii-dump {{ display: none; margin: 0; padding: 14px; background: #060404; border: 1px solid rgba(245,201,106,0.45); color: #ffd99a; font-size: 10.5px; line-height: 1.18; overflow-x: auto; white-space: pre; }}
  .modal-desc {{ margin: 12px 0 0; font-size: 0.82rem; color: #e2d5c0; line-height: 1.5; }}
  .nav-arrows {{ display: flex; justify-content: space-between; margin-top: 14px; }}
  .empty {{ grid-column: 1 / -1; text-align: center; padding: 60px 20px; color: var(--muted); }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>DARK <span>SOULS</span> // ASCII ARCHIVE</h1>
    <p>LORDRAN &nbsp;//&nbsp; BONFIRE CHRONICLES &nbsp;//&nbsp; PURE ASCII CRT GIFs</p>
  </div>
  <div class="stats">
    <div class="stat">REELS: <strong>{len(items)}</strong></div>
    <div class="stat">FRAMES: <strong>{total_frames}</strong></div>
    <div class="stat">RESOLUTION: <strong>832&times;570</strong></div>
    <div class="stat">TOTAL: <strong>{total_kb/1024:.1f} MB</strong></div>
  </div>
</header>
<nav class="tabs">
  {tabs_html}
  <div class="search-wrap"><input id="search" placeholder="Search bosses, relics, Solaire..." /></div>
</nav>
<main id="grid"></main>

<div class="modal-back" id="modalBack">
  <div class="modal">
    <div class="modal-head">
      <div><h2 id="mTitle"></h2><div class="sub" id="mSub"></div></div>
      <div style="display:flex;gap:8px;">
        <a class="btn alt" id="mDownload" download>DOWNLOAD GIF</a>
        <button class="btn" id="mClose">ESC [X]</button>
      </div>
    </div>
    <div class="view-tabs">
      <button class="btn" id="vGif">&gt; ANIMATED GIF</button>
      <button class="btn" id="vAscii"># RAW ASCII (.TXT)</button>
      <button class="btn alt" id="vCopy" style="display:none;">COPY ASCII</button>
    </div>
    <img id="mImg" class="stage-img" alt=""/>
    <pre id="mAscii" class="ascii-dump"></pre>
    <p id="mDesc" class="modal-desc"></p>
    <div class="nav-arrows">
      <button class="btn" id="mPrev">&lt;&lt; PREV</button>
      <button class="btn" id="mNext">NEXT &gt;&gt;</button>
    </div>
  </div>
</div>

<script>
const ITEMS = {data_json};
let activeCat = "ALL", filtered = [...ITEMS], currentIdx = 0;
const grid = document.getElementById("grid"), search = document.getElementById("search");
const modalBack = document.getElementById("modalBack"), mImg = document.getElementById("mImg"), mAscii = document.getElementById("mAscii"), vCopy = document.getElementById("vCopy");
function renderGrid() {{
  const q = search.value.trim().toLowerCase();
  filtered = ITEMS.filter(it => {{
    if (activeCat !== "ALL" && it.category !== activeCat) return false;
    if (!q) return true;
    return (it.title + " " + it.description + " " + it.category + " " + (it.tags||[]).join(" ")).toLowerCase().includes(q);
  }});
  if (!filtered.length) {{ grid.innerHTML = '<div class="empty">NO MATCHING REELS FOUND.</div>'; return; }}
  grid.innerHTML = filtered.map((it, i) => `
    <article class="card" data-i="${{i}}">
      <div class="thumb-box"><img src="${{it.gif_rel}}" alt="${{it.title}}" loading="lazy"/><span class="badge-l">REEL ${{it.num}}</span><span class="badge-r">${{it.category}}</span></div>
      <div class="meta"><h3>${{it.title}}</h3><p>${{it.description}}</p><div class="meta-row"><span>${{it.frames}}f &bull; ${{(it.duration_total_ms/1000).toFixed(1)}}s</span><span>${{it.size_kb}} KB</span></div></div>
    </article>`).join("");
  grid.querySelectorAll(".card").forEach(el => el.addEventListener("click", () => openModal(Number(el.dataset.i))));
}}
function showMode(mode) {{
  mImg.style.display = mode === "ascii" ? "none" : "block";
  mAscii.style.display = mode === "ascii" ? "block" : "none";
  vCopy.style.display = mode === "ascii" ? "inline-flex" : "none";
}}
function openModal(idx) {{
  currentIdx = (idx + filtered.length) % filtered.length;
  const it = filtered[currentIdx];
  document.getElementById("mTitle").textContent = `REEL ${{it.num}} // ${{it.title}}`;
  document.getElementById("mSub").textContent = `${{it.category.toUpperCase()}}  |  ${{it.cols}}x${{it.rows}} ASCII  |  ${{it.frames}} FRAMES  |  ${{(it.duration_total_ms/1000).toFixed(2)}}s  |  ${{it.size_kb}} KB`;
  document.getElementById("mDesc").textContent = it.description;
  mImg.src = it.gif_rel; mAscii.textContent = it.raw_ascii;
  document.getElementById("mDownload").href = it.gif_rel;
  document.getElementById("mDownload").setAttribute("download", it.id + ".gif");
  showMode("gif"); modalBack.classList.add("open");
}}
document.querySelectorAll(".tab").forEach(btn => btn.addEventListener("click", () => {{
  document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
  btn.classList.add("active"); activeCat = btn.dataset.cat; renderGrid();
}}));
search.addEventListener("input", renderGrid);
document.getElementById("mClose").addEventListener("click", () => modalBack.classList.remove("open"));
modalBack.addEventListener("click", e => {{ if (e.target === modalBack) modalBack.classList.remove("open"); }});
document.getElementById("vGif").addEventListener("click", () => showMode("gif"));
document.getElementById("vAscii").addEventListener("click", () => showMode("ascii"));
document.getElementById("mPrev").addEventListener("click", () => openModal(currentIdx - 1));
document.getElementById("mNext").addEventListener("click", () => openModal(currentIdx + 1));
vCopy.addEventListener("click", async () => {{
  try {{ await navigator.clipboard.writeText(mAscii.textContent); vCopy.textContent = "COPIED!"; }}
  catch {{ vCopy.textContent = "SELECT & COPY"; }}
  setTimeout(() => vCopy.textContent = "COPY ASCII", 1400);
}});
document.addEventListener("keydown", e => {{
  if (!modalBack.classList.contains("open")) return;
  if (e.key === "Escape") modalBack.classList.remove("open");
  if (e.key === "ArrowLeft") openModal(currentIdx - 1);
  if (e.key === "ArrowRight") openModal(currentIdx + 1);
}});
renderGrid();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"Saved {OUT_HTML} ({len(items)} items)")


def build_readme(items: list[dict]) -> None:
    lines = [
        "# Dark Souls — Animated ASCII CRT GIF Collection",
        "",
        "![Dark Souls ASCII CRT GIF Collection](CONTACT_SHEET.png)",
        "",
        f"A collection of **{len(items)} animated ASCII art GIFs** (`832×570`, `104×38` pure printable ASCII cells with amber phosphor bloom, CRT scanlines, and ash/ember VFX) celebrating *Dark Souls*.",
        "",
        "- **Interactive Gallery**: Open [`gallery/index.html`](gallery/index.html)",
        "- **Engine**: [`engine.py`](engine.py) · **Packs**: [`packs/`](packs/)",
        "",
        "```bash",
        "pip install -r requirements.txt",
        "python packs/ds_pack_01_icons_and_bonfire.py",
        "python build_gallery.py",
        "```",
        "",
        "| # | Title | Category | Frames | Duration | Size | GIF | ASCII |",
        "|---:|---|---|---:|---:|---:|---|---|",
    ]
    for i, it in enumerate(items, 1):
        lines.append(
            f"| {i:02d} | {it['title']} | {it['category']} | {it['frames']} | {it['duration_total_ms']/1000:.2f}s | {it['size_kb']} KB | [`{it['id']}.gif`]({it['gif']}) | [`{it['id']}.txt`]({it['ascii']}) |"
        )
    lines.append("")
    OUT_README.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved {OUT_README}")


def main() -> None:
    metas = sorted((json.loads(p.read_text(encoding="utf-8")) for p in META_DIR.glob("*.json")), key=lambda x: x["id"])
    OUT_MANIFEST.write_text(json.dumps(metas, indent=2), encoding="utf-8")
    build_contact_sheet(metas)
    build_html(metas)
    build_readme(metas)
    print(f"DONE: {len(metas)} Dark Souls pieces indexed.")


if __name__ == "__main__":
    main()
