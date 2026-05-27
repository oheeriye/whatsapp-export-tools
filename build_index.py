import os, json, re
from pathlib import Path

# --- CONFIGURE THIS ---
DOWNLOADS = Path.home() / "Downloads"
# ----------------------

result_dir = DOWNLOADS / "result"
files = sorted(os.listdir(result_dir))
html_files = [f for f in files if f.endswith(".html") and f != "index.html"]

named   = [f for f in html_files if not f[0].isdigit() and f != "status.html"]
calls   = [f for f in html_files if f.startswith("000000000000000")]
numeric = [f for f in html_files if f[0].isdigit() and f not in calls]

def label(f):
    name = f.replace(".html", "")
    if re.match(r'^91\d{10}$', name):
        return f"+91 {name[2:7]} {name[7:]}"
    if re.match(r'^\d{10,15}$', name):
        return name
    return name

contacts = [{"l": label(f), "f": f} for f in numeric]

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WhatsApp Archive</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background: #f5f5f0; color: #1a1a1a; min-height: 100vh; }}
  header {{ background: #1a1a1a; color: #fff; padding: 32px 40px 28px; }}
  header h1 {{ font-size: 22px; font-weight: 600; letter-spacing: -0.3px; }}
  header p {{ font-size: 13px; color: #999; margin-top: 4px; }}
  .container {{ max-width: 900px; margin: 0 auto; padding: 32px 24px; }}
  .section-label {{ font-size: 11px; font-weight: 600; letter-spacing: 0.8px;
                    text-transform: uppercase; color: #888; margin-bottom: 12px; }}
  .groups {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
             gap: 10px; margin-bottom: 36px; }}
  .group-card {{ background: #fff; border: 1px solid #e5e5e5; border-radius: 10px;
                 padding: 16px; text-decoration: none; color: #1a1a1a;
                 transition: border-color 0.15s, box-shadow 0.15s; }}
  .group-card:hover {{ border-color: #c8a97e; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }}
  .group-card .icon {{ font-size: 22px; margin-bottom: 8px; }}
  .group-card .name {{ font-size: 14px; font-weight: 500; }}
  .calls-link {{ display: inline-flex; align-items: center; gap: 8px; background: #fff;
                 border: 1px solid #e5e5e5; border-radius: 8px; padding: 10px 16px;
                 text-decoration: none; color: #555; font-size: 13px; margin-bottom: 32px; }}
  .calls-link:hover {{ border-color: #c8a97e; }}
  .search-wrap {{ position: relative; margin-bottom: 16px; }}
  .search-wrap input {{ width: 100%; padding: 12px 16px 12px 42px; font-size: 15px;
    border: 1.5px solid #e0e0e0; border-radius: 10px; background: #fff;
    outline: none; transition: border-color 0.15s; }}
  .search-wrap input:focus {{ border-color: #c8a97e; }}
  .search-wrap svg {{ position: absolute; left: 14px; top: 50%; transform: translateY(-50%);
                      color: #aaa; pointer-events: none; }}
  #count {{ font-size: 12px; color: #aaa; margin-bottom: 12px; }}
  #results {{ background: #fff; border: 1px solid #e5e5e5; border-radius: 10px;
              overflow: hidden; max-height: 60vh; overflow-y: auto; }}
  #results a {{ display: block; padding: 11px 16px; text-decoration: none; color: #333;
                font-size: 14px; border-bottom: 1px solid #f0f0f0; transition: background 0.1s; }}
  #results a:last-child {{ border-bottom: none; }}
  #results a:hover {{ background: #faf7f3; color: #1a1a1a; }}
  .empty {{ padding: 32px; text-align: center; color: #aaa; font-size: 14px; }}
</style>
</head>
<body>
<header>
  <h1>WhatsApp Archive</h1>
  <p>Exported {len(numeric) + len(named)} conversations</p>
</header>
<div class="container">
  <div class="section-label">Group Chats</div>
  <div class="groups">
    {''.join(f'<a class="group-card" href="{f}"><div class="icon">💬</div><div class="name">{f.replace(".html","")}</div></a>' for f in named)}
  </div>
  {'<a class="calls-link" href="' + calls[0] + '">📞 WhatsApp Call Log</a>' if calls else ''}
  <div class="section-label">Individual Chats</div>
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
let filtered = contacts;
let shown = 0;
function render(reset) {{
  if (reset) {{ resultsEl.innerHTML = ''; shown = 0; }}
  const slice = filtered.slice(shown, shown + PAGE);
  if (slice.length === 0 && shown === 0) {{
    resultsEl.innerHTML = '<div class="empty">No results</div>';
    return;
  }}
  slice.forEach(c => {{
    const a = document.createElement('a');
    a.href = c.f;
    a.innerHTML = c.l;
    resultsEl.appendChild(a);
  }});
  shown += slice.length;
  countEl.textContent = shown < filtered.length
    ? `Showing ${{shown}} of ${{filtered.length.toLocaleString()}} chats — scroll for more`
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

out = result_dir / "index.html"
with open(out, "w", encoding="utf-8") as f:
    f.write(html)

print(f"index.html written — {len(named)} groups, {len(calls)} call log, {len(numeric)} individual chats")
