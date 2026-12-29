# Motorbanden — motorcycle tyre finder

A single-page website for finding motorcycle tyres by size. Bikes are picked
from a built-in preset list (grouped by manufacturer in the dropdown); each
preset's front/rear tyre size is looked up live on bandenleader.nl through a
small local Python server, with an offline fallback so the page also works
without the server.

## Screenshot

![Motorbanden — set price calculator](screenshot.png)

*The site in dark mode: a CB650R preset, live set price (€146,90) and the
same-model set table. The front and rear prices link straight to the shop
listing.*

## Requirements

- Python 3 (no third-party packages — everything uses the standard library)
- No build step needed to *use* the site; Python is only needed to run the
  server or regenerate the page

## Launch the website

### Option 1 — full site with live tyre lookups (recommended)

```powershell
# from the repository root
python tire-data\server.py
```

Then open <http://localhost:8731/> in your browser.

The server does two things:

1. serves `motorbanden.html` at `/`
2. answers size searches at `GET /api/size/<width>-<ratio>-<diameter>`
   (e.g. `/api/size/120-70-17`) by walking bandenleader.nl's listing pages.
   If bandenleader rate-limits, it automatically falls back to the newest
   Wayback Machine snapshot of the same page. Results are cached in memory
   and on disk (`tire-data/size-cache.json`) for 30 minutes.

### Option 2 — open the page directly (offline mode)

Just open `motorbanden.html` in a browser. All bike presets and a bundled
snapshot of previously collected tyre listings are embedded in the file.
Searches still work, but results come from the offline dataset (the page
labels them "bundled offline dataset") instead of live prices.

## Regenerating the page

`motorbanden.html` is generated — don't edit it by hand. To rebuild it after
changing presets or the page template:

```powershell
python tire-data\gen_dynamic.py
```

This reads `tire-data/listings.json` and `tire-data/archive-listings.json`
(the bundled offline dataset), injects the bike presets defined at the top of
`tire-data/gen_dynamic.py`, and writes `motorbanden.html` to the repo root.

### Adding a bike preset

Open `tire-data/gen_dynamic.py` and append one tuple to the `PRESETS` list:

```python
("Brand", "Brand Model", fw, fr, fd, rw, rr, rd),
```

where `f*` = front tyre (width, aspect ratio, rim diameter) and `r*` = rear
tyre, e.g. `("Honda", "Honda CB650R", 120, 70, 17, 180, 55, 17)` is a
120/70-17 front and 180/55-17 rear. The dropdown groups bikes into an
optgroup per manufacturer automatically. `tire-data/regroup_presets.py`
re-sorts the list so each manufacturer's bikes stay together.

## Notes

- `tire-data/size-cache.json` is a runtime cache; it is git-ignored and
  regenerated automatically.
- Create an empty `tire-data/PAUSE_LIVE` file to make the server refuse all
  live lookups (useful if you want to avoid touching bandenleader.nl at all).