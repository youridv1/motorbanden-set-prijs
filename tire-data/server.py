"""Dynamic backend for motorbanden.html.

Serves the site at http://localhost:8731/ and answers tyre-size lookups
only when the user searches:

  GET /api/size/<width>-<ratio>-<diameter>   e.g. /api/size/120-70-17

For each size it walks bandenleader.nl's size-listing pages (/motor-band-W-R-D/?p=N),
which list up to 50 tyres each with brand, model, position and price. If the live
site rate-limits (CrowdSec captcha page), it automatically falls back to the newest
Wayback Machine snapshot of the same page. Results are cached in memory and on
disk (size-cache.json) for 30 minutes, so repeated searches cost nothing.
"""
import json, os, re, threading, time, urllib.request, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PORT = 8731
TTL = 1800                      # cache lifetime, seconds
CACHE_FILE = os.path.join(HERE, 'size-cache.json')
PAUSE_FILE = os.path.join(HERE, 'PAUSE_LIVE')   # while this exists, the server never touches bandenleader
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
SLUG_RE = re.compile(r'^(\d{2,3})-(\d{1,3})-(\d{2})$')

ITEM_START = re.compile(r'<[^>]*product-list-item(?!__)[^>]*>')
LINK_RE = re.compile(r'href="/motor-band/([a-z0-9-]+)/([a-z0-9-]+(?:-[a-z0-9]+)*)/([0-9a-z-]+)-(\d+)[?"]')
PRICE_RE = re.compile(r'price__amount--value">\s*([\d.,]+)\s*<')
NAME_RE = re.compile(r'>\s*([A-Z][A-Za-z0-9+ .&/\'-]{2,80}?)\s+\d{2,3}/\d{2,3}')
SIZE_SLUG_RE = re.compile(r'^(\d+)-(\d+)-[a-z]{0,3}?(\d+)(?:-?(\d+[a-z]*))?')  # bandenleader marks radials with a "zr" prefix (e.g. 120-70-zr17-58w); allow 0-3 letters

VOWELS = set('aeiou')
SPECIAL = {'irc': 'IRC', 'nd-rubber': 'ND Rubber', 'x-grip': 'X-Grip', 'cst': 'CST'}

def brand_disp(b):
    return SPECIAL.get(b, ' '.join(w.capitalize() for w in b.split('-')))

def pretty_model(m):
    if m.lower() == m and ('-' in m or ' ' in m):
        out = []
        for t in re.split(r'[\s-]+', m):
            if len(t) <= 4 and t.isalpha() and not (set(t) & VOWELS):
                out.append(t.upper())
            else:
                out.append(t.capitalize())
        return ' '.join(out)
    return m

def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8', 'ignore')

def is_captcha(html):
    return 'CrowdSec' in html[:2000]

CAPTCHA_WAIT = 8       # quick re-check only: the captcha is a browser-only puzzle the server can't solve
CAPTCHA_POLL = 4       # seconds between retry attempts

def fetch_live(url, deadline):
    """Fetch a live page. bandenleader's captcha is a waiting-style challenge
    that lifts on its own (usually within a minute), so when we hit it we wait
    and retry instead of giving up immediately.
    Returns (html_or_None, seconds_waited)."""
    waited = 0
    while time.time() < deadline and waited < CAPTCHA_WAIT:
        try:
            html = fetch(url, timeout=25)
        except Exception:
            return None, waited            # network error, not a captcha -> don't wait
        if not is_captcha(html):
            return html, waited
        time.sleep(CAPTCHA_POLL)
        waited += CAPTCHA_POLL
    return None, waited

def parse_page(html):
    """Parse a bandenleader size-listing page into tyre entries."""
    starts = [m.end() for m in ITEM_START.finditer(html)]
    out = []
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else len(html)
        blk = html[s:e]
        m = LINK_RE.search(blk)
        if not m:
            continue
        brand, model_slug, size_slug, pid = m.groups()
        pm = PRICE_RE.search(blk)
        if not pm:
            continue
        price = float(pm.group(1).replace(',', '.'))
        if price <= 0 or price > 2000:
            continue
        pos = 'Achterband' if 'Achterband' in blk else 'Voorband'
        sm = SIZE_SLUG_RE.match(size_slug)
        if not sm:
            continue
        width, ratio, dia = int(float(sm.group(1))), int(float(sm.group(2))), int(float(sm.group(3)))
        speed = (sm.group(4) or '').upper()
        nm = NAME_RE.search(re.sub(r'<[^>]+>', ' ', blk))
        name = nm.group(1).strip() if nm else model_slug
        bp = r'^' + r'[-\s]?'.join(re.escape(p) for p in brand.split('-')) + r'\s+'
        model = re.sub(bp, '', name, flags=re.I).strip() or name
        model = pretty_model(model)
        out.append({
            'brand': brand_disp(brand), 'model': model,
            'width': width, 'ratio': ratio, 'diameter': dia, 'speed': speed,
            'position': pos, 'price': price,
            'url': f'https://www.bandenleader.nl/motor-band/{brand}/{model_slug}/{size_slug}-{pid}',
        })
    return out

def wayback_snapshot(url, tries=4):
    api = 'http://archive.org/wayback/available?url=' + urllib.parse.quote(url, safe='')
    for i in range(tries):
        try:
            info = json.loads(fetch(api, timeout=20))
            snap = info.get('archived_snapshots', {}).get('closest') or {}
            if snap.get('available'):
                return snap.get('timestamp')
            return None
        except Exception:
            time.sleep(2 + i * 2)
    return None

def cdx_snapshots(url, min_ts='20240601', tries=3):
    """Snapshot timestamps for a page, newest first, only parseable-era ones."""
    api = ('http://web.archive.org/cdx/search/cdx?url='
           + urllib.parse.quote(url, safe='') + '&output=json&limit=200')
    for i in range(tries):
        try:
            rows = json.loads(fetch(api, timeout=30))
        except Exception:
            time.sleep(2 + i * 2)
            continue
        ts = sorted((r[1] for r in rows if len(r) > 1 and r[1] >= min_ts), reverse=True)
        return ts[:8]
    return []

def fetch_archived(url, ts, tries=2):
    aurl = f'https://web.archive.org/web/{ts}id_/{url}'
    for i in range(tries):
        try:
            return fetch(aurl, timeout=45)
        except Exception:
            time.sleep(1 + i)
    return None

def fetch_size(slug):
    """Return (source, snapshot_ts, items, captcha_wait) for one tyre size."""
    deadline = time.time() + 60 + CAPTCHA_WAIT   # fetch budget + possible captcha wait
    items, source, ts, cw = [], None, None, 0
    p = 1
    live_ok = not os.path.exists(PAUSE_FILE)   # paused (bandenleader cooldown) -> serve archive only, never touch it
    while p <= 12 and time.time() < deadline:
        url = f'https://www.bandenleader.nl/motor-band-{slug}' if p == 1 else f'https://www.bandenleader.nl/motor-band-{slug}?p={p}'
        html, waited = fetch_live(url, deadline) if live_ok else (None, 0)
        cw += waited
        if html is None and waited:
            live_ok = False   # captcha didn't lift; stop wasting time on live for this size
        if html:
            entries = parse_page(html)
            if source is None:
                source = 'live'
            items.extend(entries)
            # paginate on the RAW item-block count: when the parser dropped items
            # (e.g. zr-prefixed radial slugs), a full page looked short and the
            # walk stopped after page 1, silently truncating big size lists
            if len(ITEM_START.findall(html)) < 50:
                break
            p += 1
            continue
        # live site unavailable -> try Wayback snapshots, newest parseable first
        snaps = cdx_snapshots(url)
        if not snaps:
            snap = wayback_snapshot(url)
            if snap and snap >= '20240601':
                snaps = [snap]
        if not snaps:
            break
        got = False
        short = False
        for snap in snaps:
            if time.time() >= deadline:
                break
            html2 = fetch_archived(url, snap)
            if html2 is None:
                continue
            entries = parse_page(html2)
            if entries:
                if source is None:
                    source = 'archive'
                if ts is None:
                    ts = snap
                items.extend(entries)
                got = True
                short = len(ITEM_START.findall(html2)) < 50
                break
            # this snapshot is empty/unparseable -> try an older one
        if not got or short:
            break
    # de-dup by url, sort by price
    seen = set(); uniq = []
    for d in items:
        if d['url'] not in seen:
            seen.add(d['url']); uniq.append(d)
    uniq.sort(key=lambda d: d['price'])
    return source, ts, uniq, cw

_lock = threading.Lock()
_mem = {}

def load_disk():
    global _disk
    try:
        _disk = json.load(open(CACHE_FILE, encoding='utf-8'))
    except Exception:
        _disk = {}

def save_disk():
    try:
        json.dump(_disk, open(CACHE_FILE, 'w', encoding='utf-8'))
    except Exception:
        pass

def get_size(slug, fresh=False):
    now = time.time()
    with _lock:
        if not fresh and slug in _mem and now - _mem[slug]['t'] < TTL:
            return _mem[slug]
        if not fresh and slug in _disk and now - _disk[slug]['t'] < TTL:
            _mem[slug] = _disk[slug]
            return _disk[slug]
        source, ts, items, cw = fetch_size(slug)
        rec = {'t': now, 'source': source, 'snapshot': ts, 'items': items, 'captcha_wait': cw}
        _mem[slug] = rec; _disk[slug] = rec
        save_disk()
        return rec

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype='application/json'):
        data = body if isinstance(body, bytes) else body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype + ('; charset=utf-8' if ctype.startswith('text') or ctype == 'application/json' else ''))
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        if path in ('/', '/index.html', '/motorbanden.html'):
            try:
                self._send(200, open(os.path.join(ROOT, 'motorbanden.html'), encoding='utf-8').read(), 'text/html')
            except Exception:
                self._send(500, 'motorbanden.html not found — run tire-data/gen_dynamic.py first', 'text/html')
            return
        if path.startswith('/api/size/'):
            slug = path[len('/api/size/'):]
            if not SLUG_RE.match(slug):
                self._send(400, json.dumps({'error': 'bad size slug'}))
                return
            fresh = bool(qs.get('fresh'))
            rec = get_size(slug, fresh=fresh)
            self._send(200, json.dumps({
                'size': slug, 'source': rec['source'], 'snapshot': rec['snapshot'],
                'items': rec['items'], 'captcha_wait': rec.get('captcha_wait', 0),
                'paused': os.path.exists(PAUSE_FILE),
            }))
            return
        self._send(404, json.dumps({'error': 'not found'}))

def main():
    load_disk()
    srv = ThreadingHTTPServer(('0.0.0.0', PORT), Handler)
    print(f'Motor tyre set server on http://localhost:{PORT}/  (Ctrl+C to stop)')
    srv.serve_forever()

if __name__ == '__main__':
    main()