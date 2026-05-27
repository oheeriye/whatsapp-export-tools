import os, json, shutil, math
from pathlib import Path
from datetime import datetime

# --- CONFIGURE THIS ---
DOWNLOADS    = Path.home() / "Downloads"
PROJECT_NAME = f"whatsapp-archive-{datetime.now().strftime('%Y-%m')}"  # e.g. whatsapp-archive-2025-05
PARTS        = 4   # increase if you have more than 20,000 chats per part
COUNTRY_CODE = "91"  # used to format phone numbers in the index (91 = India)
SKIP         = set()  # filenames to exclude, e.g. {"huge-group.html"}
# ----------------------

result_dir = DOWNLOADS / "result"
out_base   = DOWNLOADS / PROJECT_NAME

BASE_URLS = [f"https://{PROJECT_NAME}-{i+1}.pages.dev" for i in range(PARTS)]
MAIN_URL  = f"https://{PROJECT_NAME}-main.pages.dev"

all_files  = sorted(os.listdir(result_dir))
html_files = [f for f in all_files if f.endswith(".html") and f != "index.html" and f not in SKIP]

named   = [f for f in html_files if not f[0].isdigit() and f != "status.html"]
calls   = [f for f in html_files if f.startswith("000000000000000")]
numeric = [f for f in html_files if f[0].isdigit() and f not in calls]

chunk_size = math.ceil(len(numeric) / PARTS)
chunks = [numeric[i:i+chunk_size] for i in range(0, len(numeric), chunk_size)]

def fmt_number(name):
    if COUNTRY_CODE and re.match(rf'^{COUNTRY_CODE}\d{{10}}$', name):
        n = name[len(COUNTRY_CODE):]
        return f"+{COUNTRY_CODE} {n[:5]} {n[5:]}"
    if re.match(r'^\d{10,15}$', name):
        return name
    return name

import re

def make_part_index(files, part_num, total_parts):
    contacts = [{"l": fmt_number(f.replace(".html", "")), "f": f} for f in files]
    parts_nav = []
    for i in range(total_parts):
        style = 'style="font-weight:700;color:#c8a97e"' if i+1==part_num else ""
        parts_nav.append(f'<a href="{BASE_URLS[i]}" {style}>Part {i+1}</a>')
    nav_links = " · ".join(parts_nav)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WhatsApp Archive — Part {part_num}</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background: #f5f5f0; color: #1a1a1a; min-height: 100vh; }}
  header {{ background: #1a1a1a; color: #fff; padding: 28px 40px; display: flex;
            align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; }}
  header h1 {{ font-size: 18px; font-weight: 600; }}
  header nav {{ font-size: 13px; color: #888; }}
  header nav a {{ color: #888; text-decoration: none; }}
  header nav a:hover {{ color: #fff; }}
  .back {{ display: inline-block; margin: 24px 24px 0; font-size: 13px;
           color: #888; text-decoration: none; }}
  .back:hover {{ color: #1a1a1a; }}
  .container {{ max-width: 860px; margin: 0 auto; padding: 24px; }}
  .search-wrap {{ position: relative; margin-bottom: 12px; }}
  .search-wrap input {{ width: 100%; padding: 12px 16px 12px 42px; font-size: 15px;
    border: 1.5px solid #e0e0e0; border-radius: 10px; background: #fff; outline: none;
    transition: border-color 0.15s; }}
  .search-wrap input:focus {{ border-color: #c8a97e; }}
  .search-wrap svg {{ position: absolute; left: 14px; top: 50%; transform: translateY(-50%);
                      color: #aaa; pointer-events: none; }}
  #count {{ font-size: 12px; color: #aaa; margin-bottom: 12px; }}
  #results {{ background: #fff; border: 1px solid #e5e5e5; border-radius: 10px;
              overflow: hidden; max-height: 65vh; overflow-y: auto; }}
  #results a {{ display: block; padding: 11px 16px; text-decoration: none; color: #333;
                font-size: 14px; border-bottom: 1px solid #f0f0f0; transition: background 0.1s; }}
  #results a:last-child {{ border-bottom: none; }}
  #results a:hover {{ background: #faf7f3; }}
  .empty {{ padding: 32px; text-align: center; color: #aaa; font-size: 14px; }}
</style>
</head>
<body>
<header>
  <h1>WhatsApp Archive · Part {part_num} of {total_parts}</h1>
  <nav>{nav_links} · <a href="{MAIN_URL}" style="color:#c8a97e">Home</a></nav>
</header>
<a class="back" href="{MAIN_URL}">← Back to main page</a>
<div class="container">
  <div class="search-wrap">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
    </svg>
    <input type="text" id="search" placeholder="Search by number or name…" autofocus autocomplete="off">
  </div>
  <div id="count"></div>
  <div id="results"></div>
</div>
<script>
const contacts = {json.dumps(contacts)};
const resultsEl = document.getElementById('results');
const countEl = document.getElementById('count');
const PAGE = 100;
let filtered = contacts, shown = 0;
function render(reset) {{
  if (reset) {{ resultsEl.innerHTML = ''; shown = 0; }}
  const slice = filtered.slice(shown, shown + PAGE);
  if (!slice.length && !shown) {{ resultsEl.innerHTML = '<div class="empty">No results</div>'; return; }}
  slice.forEach(c => {{
    const a = document.createElement('a');
    a.href = c.f; a.textContent = c.l;
    resultsEl.appendChild(a);
  }});
  shown += slice.length;
  countEl.textContent = shown < filtered.length
    ? `Showing ${{shown}} of ${{filtered.length.toLocaleString()}} — scroll for more`
    : `${{filtered.length.toLocaleString()}} chats`;
}}
document.getElementById('search').addEventListener('input', e => {{
  const q = e.target.value.trim().toLowerCase();
  filtered = q ? contacts.filter(c => c.l.toLowerCase().includes(q)) : contacts;
  render(true);
}});
resultsEl.addEventListener('scroll', () => {{
  if (resultsEl.scrollTop + resultsEl.clientHeight >= resultsEl.scrollHeight - 100) render(false);
}});
render(true);
</script>
</body>
</html>"""

def make_main_index():
    group_cards = "".join(
        f'<a class="card" href="{BASE_URLS[0]}/{f}"><div class="icon">💬</div><div>{f.replace(".html","")}</div></a>'
        for f in named
    )
    calls_link = f'<a class="calls" href="{BASE_URLS[0]}/{calls[0]}">📞 WhatsApp Call Log</a>' if calls else ""
    part_cards = "".join(
        f'<a class="part-card" href="{BASE_URLS[i]}"><div class="num">Part {i+1}</div><div class="sub">{len(chunks[i]):,} chats</div></a>'
        for i in range(PARTS)
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WhatsApp Archive</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background: #f5f5f0; color: #1a1a1a; }}
  header {{ background: #1a1a1a; color: #fff; padding: 40px; }}
  header h1 {{ font-size: 26px; font-weight: 600; }}
  header p {{ color: #999; font-size: 14px; margin-top: 6px; }}
  .container {{ max-width: 860px; margin: 0 auto; padding: 40px 24px; }}
  .label {{ font-size: 11px; font-weight: 600; letter-spacing: 0.8px;
            text-transform: uppercase; color: #888; margin-bottom: 14px; }}
  .groups {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px,1fr));
             gap: 10px; margin-bottom: 32px; }}
  .card {{ background:#fff; border:1px solid #e5e5e5; border-radius:10px; padding:16px;
           text-decoration:none; color:#1a1a1a; font-size:14px; font-weight:500;
           transition: border-color 0.15s; }}
  .card .icon {{ font-size:20px; margin-bottom:8px; }}
  .card:hover {{ border-color:#c8a97e; }}
  .calls {{ display:inline-flex; align-items:center; gap:8px; background:#fff;
            border:1px solid #e5e5e5; border-radius:8px; padding:10px 16px;
            text-decoration:none; color:#555; font-size:13px; margin-bottom:36px; }}
  .calls:hover {{ border-color:#c8a97e; }}
  .parts {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(160px,1fr)); gap:10px; }}
  .part-card {{ background:#fff; border:1px solid #e5e5e5; border-radius:10px;
                padding:20px; text-decoration:none; color:#1a1a1a; text-align:center;
                transition: border-color 0.15s, box-shadow 0.15s; }}
  .part-card:hover {{ border-color:#c8a97e; box-shadow:0 2px 8px rgba(0,0,0,0.06); }}
  .part-card .num {{ font-size:16px; font-weight:600; }}
  .part-card .sub {{ font-size:12px; color:#999; margin-top:4px; }}
</style>
</head>
<body>
<header>
  <h1>WhatsApp Archive</h1>
  <p>{len(numeric):,} conversations exported</p>
</header>
<div class="container">
  <div class="label">Group Chats</div>
  <div class="groups">{group_cards}</div>
  {calls_link}
  <div class="label" style="margin-top:8px">Individual Chats</div>
  <div class="parts">{part_cards}</div>
</div>
</body>
</html>"""

# Build folders
print(f"Project name: {PROJECT_NAME}")
print("Creating folders and copying files...\n")

main_dir = f"{out_base}-main"
os.makedirs(main_dir, exist_ok=True)
with open(f"{main_dir}/index.html", "w", encoding="utf-8") as f:
    f.write(make_main_index())
print(f"  {PROJECT_NAME}-main/ — landing page")

for i, chunk in enumerate(chunks):
    part_num = i + 1
    part_dir = f"{out_base}-{part_num}"
    os.makedirs(part_dir, exist_ok=True)
    for fname in chunk:
        shutil.copy2(result_dir / fname, os.path.join(part_dir, fname))
    if part_num == 1:
        for fname in named + calls:
            shutil.copy2(result_dir / fname, os.path.join(part_dir, fname))
    with open(f"{part_dir}/index.html", "w", encoding="utf-8") as f:
        f.write(make_part_index(chunk, part_num, PARTS))
    print(f"  {PROJECT_NAME}-{part_num}/ — {len(chunk):,} chats")

print(f"\nDone. Deploy with:")
print(f"  wrangler pages deploy {out_base}-main --project-name {PROJECT_NAME}-main")
for i in range(PARTS):
    print(f"  wrangler pages deploy {out_base}-{i+1} --project-name {PROJECT_NAME}-{i+1}")
