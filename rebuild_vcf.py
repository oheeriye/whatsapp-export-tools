import re
from pathlib import Path

# --- CONFIGURE THIS ---
DOWNLOADS = Path.home() / "Downloads"
# ----------------------

input_path  = DOWNLOADS / "contacts.vcf"
output_path = DOWNLOADS / "contacts_rebuilt.vcf"

with open(input_path, "r", encoding="utf-8", errors="replace") as f:
    raw = f.read()

cards = re.split(r'(?=BEGIN:VCARD)', raw)
cards = [c for c in cards if "BEGIN:VCARD" in c]

output = []
for card in cards:
    tels = re.findall(r'^TEL[^:]*:(.+)$', card, re.MULTILINE)
    tels = [t.strip() for t in tels if t.strip()]

    fn_match = re.search(r'^FN:(.+)$', card, re.MULTILINE)
    name = fn_match.group(1).strip() if fn_match else ""

    for tel in tels:
        lines = ["BEGIN:VCARD", "VERSION:3.0"]
        lines.append(f"FN:{name}" if name else f"FN:{tel}")
        lines.append(f"TEL:{tel}")
        lines.append("END:VCARD")
        output.append("\n".join(lines))

with open(output_path, "w", encoding="utf-8") as f:
    f.write("\n\n".join(output) + "\n")

print(f"Done: {len(output)} contacts written to {output_path}")
