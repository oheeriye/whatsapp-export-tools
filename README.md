# WhatsApp Export Tools

Three Python scripts to turn a WhatsApp Business chat database into a searchable, self-hosted web archive.

Built and tested on a 1.3GB database with 44,000 conversations on Android 16 (Pixel 8). Full context and step-by-step walkthrough: **[Breaking Up With WhatsApp](https://heerbuilds.substack.com/p/breaking-up-with-whatsapp-without)**

---

## What's in the box

### `rebuild_vcf.py`
Android's contact export is broken — saved contacts come out as internal JIDs (`123456789@s.whatsapp.net`) instead of names. This script strips everything except the name and phone number from each vCard and rebuilds a clean file `wtsexporter` can actually use.

If your contacts haven't changed since your last export, skip this — reuse the existing `contacts_rebuilt.vcf`.

### `build_index.py`
`wtsexporter` gives you thousands of individual HTML files with no way to navigate them. This script generates an `index.html` dashboard with:
- Group chats pinned as visual cards at the top
- Call logs separated out
- A real-time search over all individual chats
- Lazy loading (renders 100 at a time) so it stays fast even with 50,000+ files

### `split_archive.py`
Cloudflare Pages has a hard limit of 20,000 files per project. If your archive exceeds that, this script splits it into parts, generates a linked index page per part, and prints the exact deploy commands. Each part gets its own Cloudflare project; a main landing page ties them together.

Only use this if you need Cloudflare. Small archives (<1,000 files) can go straight to Netlify Drop.

---

## Choosing your hosting path

| Your situation | What to do |
|---|---|
| Fewer than ~1,000 chat files | Netlify Drop — drag and drop, done |
| 1,000–20,000 files | Cloudflare Pages via Wrangler, single project |
| 20,000+ files (or 1GB+ database) | `split_archive.py` → multiple Cloudflare projects |
| Sensitive data, single user | Keep it offline on a local drive |

We hit ~55,000 files on a 1.3GB database, which is why `split_archive.py` exists.

---

## Setup

```bash
python3 -m pip install whatsapp-chat-exporter vobject
npm install -g wrangler   # only if using Cloudflare
```

Place your files in `~/Downloads/` before running anything.

> **Windows:** Open PowerShell instead of Terminal, replace `python3` with `python`. File paths in the scripts resolve automatically.

---

## Usage

**Step 1 — Clean contacts (skip if unchanged)**
```bash
python3 ~/Downloads/rebuild_vcf.py
```

**Step 2 — Decrypt and export**
```bash
python3 -m wtsexporter -a \
  -k "YOUR_64_DIGIT_KEY_HERE" \
  -b ~/Downloads/msgstore.db.crypt15 \
  --enrich-from-vcards ~/Downloads/contacts_rebuilt.vcf \
  --default-country-code 91
```
Change `91` to your country code. Output goes to `~/Downloads/result/`.

**Step 3 — Build the index**
```bash
python3 ~/Downloads/build_index.py
```

**Step 4 — Host it**

*Small archive:* drag `result/` onto [Netlify Drop](https://app.netlify.com/drop).

*Large archive:* open `split_archive.py`, set `PARTS` and `COUNTRY_CODE` at the top, then:
```bash
python3 ~/Downloads/split_archive.py
```
The script prints your exact deploy commands when it finishes.

---

## Troubleshooting

**Contacts still showing as numbers**
Check that `--enrich-from-vcards` is in your Step 2 command and that `--default-country-code` matches the phone's region.

**Decryption failed**
The key must be exactly 64 characters. On newer Android versions you may also need:
```bash
pip install javaobj-py3
```

**Cloudflare: too many files**
You need `split_archive.py` — don't upload the full `result/` folder directly.

**Media not loading**
The `Media` folder must sit inside `result/`, named exactly `Media`.

---

## Notes
- `.crypt14` works too — see [wtsexporter docs](https://github.com/KnugiHK/WhatsApp-Chat-Exporter) for version flags
- For regular WhatsApp (not Business), the database path on the phone is `com.whatsapp` instead of `com.whatsapp.w4b`
- Nothing leaves your machine except what you explicitly deploy
