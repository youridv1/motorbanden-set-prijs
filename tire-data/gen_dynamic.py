"""Build motorbanden.html (dynamic version).

Instead of embedding a full pre-scraped catalogue, the page looks up
bandenleader.nl size pages on demand via tire-data/server.py when the
user presses Search. A bundled snapshot of all data collected so far is
embedded as an offline fallback (used when the server isn't running or
the lookups fail).
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

# --- bundled fallback dataset (same merge as the static generator) ---
DATA = json.load(open(os.path.join(HERE, 'listings.json'), encoding='utf-8'))
DATA = [d for d in DATA if 60 <= d['width'] <= 300 and 30 <= d['ratio'] <= 200 and 10 <= d['diameter'] <= 25 and d['price'] > 0]

SPECIAL = {'irc': 'IRC', 'nd-rubber': 'ND Rubber', 'x-grip': 'X-Grip', 'cst': 'CST'}
def brand_disp(b):
    return SPECIAL.get(b, ' '.join(w.capitalize() for w in b.split('-')))

def model_clean(m):
    m = re.sub(r'\s*\d+(?:\.\d+)?\s*/\s*\d+.*$', '', m)
    m = re.sub(r'\b(Voorband|Achterband|DOT\s*\d{4}|RFID|HO)\b', '', m, flags=re.I)
    return re.sub(r'\s{2,}', ' ', m).strip(' -')

VOWELS = set('aeiou')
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

for d in DATA:
    d['brand'] = brand_disp(d['brand'])
    d['model'] = model_clean(d['model']) or d['model']
seen = set(); uniq = []
for d in DATA:
    k = (d['brand'], d['model'], d['width'], d['ratio'], d['diameter'], d['speed'], d['position'])
    if k not in seen:
        seen.add(k); uniq.append(d)
DATA = uniq

ARCH = os.path.join(HERE, 'archive-listings.json')
if os.path.exists(ARCH):
    arch = json.load(open(ARCH, encoding='utf-8'))
    arch = [d for d in arch if 60 <= d['width'] <= 300 and 30 <= d['ratio'] <= 200 and 10 <= d['diameter'] <= 25 and d['price'] > 0]
    for d in arch:
        d['brand'] = brand_disp(d['brand'])
        d['model'] = pretty_model(model_clean(d['model']) or d['model'])
    have = {(d['brand'], d['model'], d['width'], d['ratio'], d['diameter'], d['speed'], d['position']) for d in DATA}
    for d in arch:
        k = (d['brand'], d['model'], d['width'], d['ratio'], d['diameter'], d['speed'], d['position'])
        if k not in have:
            have.add(k); DATA.append(d)
print(f'bundled fallback dataset: {len(DATA)} listings')

PRESETS = [
    # (brand, name, fw, fr, fd, rw, rr, rd)
    ("Honda",    "Honda CB650R",       120, 70, 17, 180, 55, 17),   # stock rear 180/55-17 (user-corrected, verified)
    ("Honda",    "Honda CBR650R",      120, 70, 17, 180, 55, 17),
    ("Honda",    "Honda Africa Twin",  90, 90, 21, 150, 70, 18),    # stock 90/90-21 front (Adventure Sports ES DCT variant: 110/80-19 front)
    ("Honda",    "Honda CB1000R",      120, 70, 17, 190, 55, 17),   # 2018+ official specs (Dennis Kirk/RevZilla): 120/70-17 / 190/55-17
    ("Honda",    "Honda CBR1000RR",    120, 70, 17, 190, 50, 17),   # 2017+ Fireblade SC77 factory specs: 120/70ZR17 / 190/50ZR17
    ("Honda",    "Honda CB500X",       110, 80, 19, 160, 60, 17),   # 2019+ (twotyres): 110/80-19 front; older gen 120/70-17
    ("Honda",    "Honda NC750X",       120, 70, 17, 160, 60, 17),   # verified twotyres/2strokegoat/motorcycle-specs: 120/70-17 / 160/60-17
    ("Honda",    "Honda Rebel 500",    130, 90, 16, 150, 80, 16),   # 2strokegoat OE (2017-present): 130/90-16 / 150/80-16
    ("Honda",    "Honda CB125R",       110, 70, 17, 150, 60, 17),   # twotyres/MTC/2strokegoat: 110/70-17 / 150/60-17
    ("Honda",    "Honda Gold Wing",    130, 70, 18, 200, 55, 16),   # Dennis Kirk/ZigWheels: 130/70R18 / 200/55R16
    ("Honda",    "Honda CRF300L",       80, 100, 21, 120, 80, 18),  # motorcyclespecs (2021+): 80/100-21 / 120/80-18
    ("Honda",    "Honda CBR600RR",     120, 70, 17, 180, 55, 17),   # motorcyclespecs (2024)/twotyres: 120/70ZR17 / 180/55ZR17
    ("Honda",    "Honda CBR1000RR-R Fireblade", 120, 70, 17, 200, 55, 17),  # motorcyclespecs (2024): 120/70-17 / 200/55-17
    ("Honda",    "Honda CBR500R",      120, 70, 17, 160, 60, 17),   # twotyres/Dennis Kirk: 120/70-17 / 160/60-17
    ("Honda",    "Honda NT1100",       120, 70, 17, 180, 55, 17),   # twotyres: 120/70-17 / 180/55-17
    ("Honda",    "Honda XL750 Transalp", 90, 90, 21, 150, 70, 18),  # twotyres: 90/90-21 / 150/70-18
    ("Honda",    "Honda X-ADV",         120, 70, 17, 160, 60, 15),  # motorcyclespecs (2025)/twotyres: 120/70-17 / 160/60-15
    ("Honda",    "Honda CRF300 Rally",  80, 100, 21, 120, 80, 18),  # motorcyclespecs (2025): 80/100-21 / 120/80-18
    ("Honda",    "Honda CB1000 Hornet", 120, 70, 17, 180, 55, 17),  # twotyres: 120/70-17 / 180/55-17
    ("Honda",    "Honda CB750 Hornet",  120, 70, 17, 160, 60, 17),  # twotyres/MTC: 120/70-17 / 160/60-17
    ("Honda",    "Honda CB500 Hornet",  120, 70, 17, 160, 60, 17),  # motorcyclespecs (2024): 120/70ZR17 / 160/60ZR17
    ("Honda",    "Honda GB350S",        100, 90, 19, 150, 70, 17),  # motorcyclespecs (2025): 100/90-19 / 150/70-17
    ("Honda",    "Honda Rebel 1100",    130, 70, 18, 180, 65, 16),  # motorcyclespecs (2025)/twotyres: 130/70-18 / 180/65-16
    ("Honda",    "Honda ADV350",        120, 70, 15, 140, 70, 14),  # motorcyclespecs (2025): 120/70-15 / 140/70-14
    ("Honda",    "Honda SH125i",        100, 80, 16, 120, 80, 16),  # motorcyclespecs (2024): 100/80-16 / 120/80-16
    ("Honda",    "Honda Forza 750",     120, 70, 17, 160, 60, 15),  # motorcyclespecs (2025): 120/70-17 / 160/60-15
    ("Honda",    "Honda Forza 350",     120, 70, 15, 140, 70, 14),  # motorcyclespecs (2025 prose): 120/70-15 / 140/70-14
    ("Honda",    "Honda PCX125",        100, 80, 14, 120, 70, 14),  # twotyres (2018+): 100/80-14 / 120/70-14
    ("Honda",    "Honda MSX125",        120, 70, 12, 130, 70, 12),  # motorcyclespecs/twotyres: 120/70-12 / 130/70-12
    ("Honda",    "Honda CB125F",         80, 100, 18, 100, 80, 18), # motorcyclespecs: 80/100-18 / 100/80-18
    ("Yamaha",   "Yamaha MT-07",       120, 70, 17, 180, 55, 17),   # stock rear 180/55-17 (user-corrected, verified)
    ("Yamaha",   "Yamaha MT-09",       120, 70, 17, 180, 55, 17),   # Yamaha manual BS2 (2017+): 120/70ZR17 / 180/55ZR17
    ("Yamaha",   "Yamaha R1",          120, 70, 17, 190, 55, 17),   # Yamaha manual BX4: 120/70ZR17 / 190/55ZR17
    ("Yamaha",   "Yamaha MT-03",       110, 70, 17, 140, 70, 17),   # twotyres/Dennis Kirk/2strokegoat: 110/70-17 / 140/70-17 (same as R3)
    ("Yamaha",   "Yamaha MT-10",       120, 70, 17, 190, 55, 17),   # twotyres (2016-present)/Dennis Kirk/RevZilla: 120/70-17 / 190/55-17
    ("Yamaha",   "Yamaha XSR700",      120, 70, 17, 180, 55, 17),   # 2strokegoat OE (2017-present)/Dennis Kirk/Pirelli press: 120/70-17 / 180/55-17
    ("Yamaha",   "Yamaha XSR900",      120, 70, 17, 180, 55, 17),   # 2strokegoat OE (2016-present)/Dennis Kirk/manual: 120/70-17 / 180/55-17
    ("Yamaha",   "Yamaha Tracer 900",  120, 70, 17, 180, 55, 17),   # twotyres (Tracer 900 & 9): 120/70-17 / 180/55-17
    ("Yamaha",   "Yamaha R6",          120, 70, 17, 180, 55, 17),   # twotyres/Protyre: 120/70-17 / 180/55-17 (post-2005)
    ("Yamaha",   "Yamaha R125",        100, 80, 17, 140, 70, 17),   # 2020+ model (2025 manual/2strokegoat OE); older 130/70 rear
    ("Kawasaki", "Kawasaki Z900",      120, 70, 17, 180, 60, 17),
    ("Kawasaki", "Kawasaki Ninja 650", 120, 70, 17, 160, 60, 17),   # 2017-2024; 2025+ unchanged
    ("Kawasaki", "Kawasaki Z650",      120, 70, 17, 160, 60, 17),   # 2strokegoat OE (2025)/twotyres: 120/70-17 / 160/60-17
    ("Kawasaki", "Kawasaki Z900RS",    120, 70, 17, 180, 55, 17),   # 2strokegoat OE/motordatabook: 120/70-17 / 180/55-17
    ("Kawasaki", "Kawasaki Ninja 1000", 120, 70, 17, 190, 50, 17),  # Ninja 1000SX 2020+: 120/70-17 / 190/50-17 (Bridgestone OE)
    ("Kawasaki", "Kawasaki Ninja 500",  110, 70, 17, 150, 60, 17),  # 2024+ (RevZilla/motorcycle-specs): 110/70-17 / 150/60-17
    ("Kawasaki", "Kawasaki Versys 650", 120, 70, 17, 160, 60, 17),  # 2strokegoat OE/twotyres: 120/70-17 / 160/60-17 (all versions)
    ("Kawasaki", "Kawasaki Vulcan S",   120, 70, 18, 160, 60, 17),  # 2019+ (twotyres/Dennis Kirk): 120/70-18 / 160/60-17
    ("Kawasaki", "Kawasaki Eliminator", 130, 70, 18, 150, 80, 16),  # 2023+ (2strokegoat OE/MTC/RevZilla): 130/70-18 / 150/80-16
    ("Kawasaki", "Kawasaki Ninja 400",  110, 70, 17, 150, 60, 17),  # 2018+ (motorcycle-specs/motorcycletireco/tyrecompare/mototirehub): 110/70-17 / 150/60-17
    ("Suzuki",   "Suzuki GSX-S1000",   120, 70, 17, 190, 50, 17),
    ("Suzuki",   "Suzuki GSX-S750",     120, 70, 17, 180, 55, 17),  # Dennis Kirk/MOTOTEKER OE: 120/70-17 / 180/55-17
    ("Suzuki",   "Suzuki GSX-R1000",    120, 70, 17, 190, 55, 17),  # 2017+ (twotyres/motorcycle-specs/RevZilla): 120/70-17 / 190/55-17
    ("Suzuki",   "Suzuki GSX-800",      120, 70, 17, 180, 55, 17),  # 2023+ (twotyres/2strokegoat OE/ZigWheels): 120/70-17 / 180/55-17
    ("Suzuki",   "Suzuki V-Strom 1050", 110, 80, 19, 150, 70, 17),  # 2020+ (2strokegoat OE/Global Suzuki): 110/80R19 / 150/70R17
    ("Suzuki",   "Suzuki V-Strom 650",  110, 80, 19, 150, 70, 17),  # 2017+ (twotyres/Michelin/tyrecompare): 110/80-19 / 150/70-17
    ("Suzuki",   "Suzuki GSX-R750",     120, 70, 17, 180, 55, 17),  # 2020+ (RevZilla/motorcycle-specs/wowshopper): 120/70-17 / 180/55-17
    ("Suzuki",   "Suzuki GSX-R125",     90, 80, 17, 130, 70, 17),   # 2015-2025 (Michelin by-vehicle/minkara OE/hayana): 90/80-17 / 130/70-17
    ("Suzuki",   "Suzuki GSR750",       120, 70, 17, 180, 55, 17),  # 2011-2016 (myNETmoto OE specs; same sizes as GSX-R750 of that era): 120/70-17 / 180/55-17
    ("Suzuki",   "Suzuki Burgman 400",  120, 70, 15, 150, 70, 13),  # 2019+ (Dennis Kirk/2strokegoat OE): 120/70-15 / 150/70-13 (2007-2018 gen: 120/80-14 / 150/70-13)
    ("KTM",      "KTM Duke 390",       110, 70, 17, 150, 60, 17),
    ("KTM",      "KTM 125 Duke",        110, 70, 17, 150, 60, 17),  # 2011-2026 unchanged (2strokegoat OE/twotyres/sticky-stuff/fiche-technique/eurogrip): 110/70-17 / 150/60-17
    ("KTM",      "KTM 250 Duke",        110, 70, 17, 150, 60, 17),  # 2011+ (KTM India official/ZigWheels/2strokegoat OE/motorcycletireco): 110/70-17 / 150/60-17
    ("KTM",      "KTM 790 Duke",        120, 70, 17, 180, 55, 17),  # 2018+ (twotyres/Dennis Kirk/myNETmoto): 120/70-17 / 180/55-17
    ("KTM",      "KTM 890 Duke",        120, 70, 17, 180, 55, 17),  # 2020+ (twotyres/motorcycle-specs/motorcycletireco/myNETmoto): 120/70-17 / 180/55-17
    ("KTM",      "KTM RC 390",          110, 70, 17, 150, 60, 17),  # 2013+ (Dennis Kirk factory spec/twotyres/fiche-technique): 110/70-17 / 150/60-17
    ("KTM",      "KTM 390 Adventure",   100, 90, 19, 130, 80, 17),  # 2020+ (RevZilla/Rocky Mountain/motorcycletireco/1000ps): 100/90-19 / 130/80-17
    ("KTM",      "KTM 890 Adventure",   90, 90, 21, 150, 70, 18),   # 2020+ (Dennis Kirk/Rocky Mountain/2strokegoat OE/motorcycletireco): 90/90-21 / 150/70-18
    ("KTM",      "KTM 1290 Super Duke R", 120, 70, 17, 190, 55, 17), # 2014-2021 (twotyres/Dennis Kirk); 2022+ Evo runs 200/55-17 rear
    ("KTM",      "KTM 690 Duke",        120, 70, 17, 160, 60, 17),  # 2019+ (fiche-technique; 2strokegoat OE for same-platform 690 SMC R): 120/70-17 / 160/60-17
    ("Ducati",   "Ducati Scrambler",    110, 80, 18, 180, 55, 17),  # Icon 800 (Dennis Kirk/Protyre/owner's manual): 110/80-18 / 180/55-17 (Desert Sled: 120/70-19 / 170/60-17)
    ("Ducati",   "Ducati Monster 821",  120, 70, 17, 180, 55, 17),  # 2017-2021 (Total Motorcycle/motorcyclespecs OEM Pirelli; Dennis Kirk/fiche list 180/60-17 rear): 120/70-17 / 180/55-17
    ("Ducati",   "Ducati Monster 1200", 120, 70, 17, 190, 55, 17),  # 2014-2021 (fiche-technique/motorcycletireco/myNETmoto); 1200 R runs 200/55-17 rear
    ("Ducati",   "Ducati Panigale V2",  120, 70, 17, 180, 60, 17),  # 2019+ (Total Motorcycle OEM Pirelli/motospecdb/twotyres): 120/70-17 / 180/60-17 (2025+ listed as 190/55-17 by motorcycletireco/ZigWheels)
    ("Ducati",   "Ducati Panigale V4",  120, 70, 17, 200, 60, 17),  # 2018+ (twotyres/motorcycle-specs/motorcycletireco/Ducati-Pirelli OEM/motospecdb): 120/70-17 / 200/60-17
    ("Ducati",   "Ducati Panigale 1299", 120, 70, 17, 200, 55, 17), # 2015-2018 (fiche-technique/twotyres/motorbike-specs/myNETmoto): 120/70-17 / 200/55-17
    ("Ducati",   "Ducati Streetfighter V4", 120, 70, 17, 200, 60, 17), # 2020+ (motorcycle-specs/Dennis Kirk/twotyres OEM Pirelli Rosso Corsa 2): 120/70-17 / 200/60-17
    ("Ducati",   "Ducati Multistrada 1200", 120, 70, 17, 190, 55, 17), # 2010-2015 (Dennis Kirk 2015 S/twotyres/mototirefinder 2010): 120/70-17 / 190/55-17
    ("Ducati",   "Ducati Multistrada V4", 120, 70, 19, 170, 60, 17), # 2021+ (Ducati-Pirelli OEM article/motorcycle-specs/2strokegoat OE): 120/70-19 / 170/60-17 Scorpion Trail II
    ("Ducati",   "Ducati Diavel V4", 120, 70, 17, 240, 45, 17), # 2023+ (wowshopper factory specs/RevZilla/Cycle Gear/2strokegoat OE): 120/70-17 / 240/45-17 Diablo Rosso III
    ("BMW",      "BMW S 1000 RR",    120, 70, 17, 190, 55, 17), # 2016+ (Dennis Kirk/Rocky Mountain/2strokegoat OE/twotyres): 120/70-17 / 190/55-17 (M-package rear 200/55)
    ("BMW",      "BMW R 18",         120, 70, 19, 180, 65, 16), # 2020+ (fiche-technique/2strokegoat OE Classic/tyre guides): 120/70-19 / 180/65-16 (2025+ rear listed 180/55-18)
    ("BMW",      "BMW R 1250 GS",    120, 70, 19, 170, 60, 17), # 2013-2025 (TuningCalc/torqueblock/Rocky Mountain/usamotorcycling): 120/70-19 / 170/60-17
    ("BMW",      "BMW R 1250 RT",    120, 70, 17, 180, 55, 17), # 2017-2025 (fiche-technique/RevZilla/Dennis Kirk 2022/ZigWheels): 120/70-17 / 180/55-17
    ("BMW",      "BMW S 1000 XR",    120, 70, 17, 190, 55, 17), # 2015-2024 (twotyres/motorcycle-specs/2strokegoat OE): 120/70-17 / 190/55-17 (same since launch)
    ("BMW",      "BMW F 900 R",      120, 70, 17, 180, 55, 17), # 2020+ (Dennis Kirk/RevZilla/twotyres/fiche-technique): 120/70-17 / 180/55-17
    ("BMW",      "BMW F 850 GS",     90, 90, 21, 150, 70, 17), # 2018-2023 (Dennis Kirk/tyrecompare/mototirefinder): 90/90-21 / 150/70-17
    ("BMW",      "BMW F 800 GS",     90, 90, 21, 150, 70, 17), # 2013-2020 (Dennis Kirk/fiche-technique/RevZilla/motorcycle-specs): 90/90-21 / 150/70-17
    ("BMW",      "BMW G 310 R",      110, 70, 17, 150, 60, 17), # 2015+ (TuningCalc/eurogrip/ZigWheels/mototeker/2strokegoat OE): 110/70-17 / 150/60-17
    ("BMW",      "BMW R nineT",      120, 70, 17, 180, 55, 17), # 2013-2023 (twotyres/motorcycle-specs 2021/fiche/Michelin by-vehicle/TuningCalc): 120/70-17 / 180/55-17 (Scrambler variant 120/70-19 / 170/60-17)
    ("Triumph",  "Triumph Street Triple", 120, 70, 17, 180, 55, 17), # all gens S/R/RS (Dennis Kirk 2024 RS/Rocky Mountain/twotyres/torqueblock/myNETmoto): 120/70-17 / 180/55-17
    ("Triumph",  "Triumph Bonneville", 100, 90, 18, 150, 70, 17), # T120 2022+ (Dennis Kirk/twotyres/MTC); older TBS/800: 100/90-19 / 130/80-17
    ("Triumph",  "Triumph Speed 400", 110, 70, 17, 150, 60, 17), # 2023+ (torqueblock/superbikestore/twotyres guide); ZigWheels lists 110/80-17 / 150/70-17
    ("Triumph",  "Triumph Speed Triple 1200", 120, 70, 17, 190, 55, 17), # 2021+ RS/R/S (RevZilla/torqueblock/mototirefinder): 120/70-17 / 190/55-17
    ("Triumph",  "Triumph Speed Twin 1200", 120, 70, 17, 160, 60, 17), # 2021+ (Dennis Kirk/twotyres/Rocky Mountain/ZigWheels): 120/70-17 / 160/60-17
    ("Triumph",  "Triumph Tiger 800", 100, 90, 19, 150, 70, 17), # 2011-2019 XR/XRX/XRT (Dennis Kirk/MTC/twotyres); XC/XCA spoked: 90/90-21 / 150/70-17
    ("Triumph",  "Triumph Tiger 900", 100, 90, 19, 150, 70, 17), # 2020+ GT/GT Pro (Dennis Kirk/tyrecompare/fiche); Rally Pro/Rally: 90/90-21 front
    ("Triumph",  "Triumph Tiger Sport 660", 120, 70, 17, 180, 55, 17), # 2022+ (Dennis Kirk/motorcycle-specs/2strokegoat OE/RevZilla/MTC): 120/70-17 / 180/55-17
    ("Triumph",  "Triumph Tiger Sport 800", 120, 70, 17, 180, 55, 17), # 2024+ (twotyres/2strokegoat OE/eurogrip): 120/70-17 / 180/55-17
    ("Triumph",  "Triumph Tiger 1200", 120, 70, 19, 150, 70, 18), # 2022+ GT/GT Pro (motorcycle-specs/RevZilla/fiche); older XC: 170/60-17 rear
    ("Aprilia",  "Aprilia RS 660",     120, 70, 17, 180, 55, 17),
    ("Aprilia",  "Aprilia Tuono 660",  120, 70, 17, 180, 55, 17), # 2021+ (Dennis Kirk/RevZilla/twotyres/fiche-technique/Cycle Gear): 120/70-17 / 180/55-17
    ("Aprilia",  "Aprilia RSV4 1100",  120, 70, 17, 200, 55, 17), # 2015-2022 (Dennis Kirk/RevZilla/AF1 Racing OE): 120/70-17 / 200/55-17
    ("Aprilia",  "Aprilia Tuono V4",   120, 70, 17, 200, 55, 17), # 2017+ Factory/RR (RevZilla/MTC factory specs): 120/70-17 / 200/55-17 (some 2018-2026 variants: 180/55-17 rear)
    ("CFMoto",   "CFMoto 650NK",       120, 70, 17, 160, 60, 17), # 2021+ (Dennis Kirk/MotoTireHub OE): 120/70-17 / 160/60-17
    ("CFMoto",   "CFMoto 800NK",       120, 70, 17, 180, 55, 17), # 2024+ (RevZilla/fiche-technique OE): 120/70-17 / 180/55-17
    ("CFMoto",   "CFMoto 450NK",       110, 70, 17, 150, 60, 17), # 2022+ (Dennis Kirk/MotoTireHub/fiche OE): 110/70-17 / 150/60-17
    ("CFMoto",   "CFMoto 450CL-C",     130, 90, 16, 150, 80, 16), # 2024+ (MTC factory specs/NastyNils/CFMoto USA dealer): 130/90-16 / 150/80-16
    ("CFMoto",   "CFMoto 450MT",       90, 90, 21, 140, 70, 18),  # 2023+ (motowild/twotyres OE; TFX lists 140/80-18 rear): 90/90-21 / 140/70-18
    ("CFMoto",   "CFMoto 700MT Adventure", 110, 80, 19, 150, 70, 17), # 2025+ (fiche-technique/twotyres); 2024 model: 120/70-17 / 160/60-17
    ("CFMoto",   "CFMoto 800MT Sport", 110, 80, 19, 150, 70, 17), # 2022+ (1000ps/twotyres/TFX): 110/80-19 / 150/70-17
    ("CFMoto",   "CFMoto 800MTX",      90, 90, 21, 150, 70, 18),  # 2024+ (fiche-technique/twotyres OE): 90/90-21 / 150/70-18
    ("CFMoto",   "CFMoto 800MT Explore", 110, 80, 19, 150, 70, 17), # 2022+ (1000ps/twotyres): 110/80-19 / 150/70-17
    ("CFMoto",   "CFMoto 675SR-R",     120, 70, 17, 180, 55, 17), # 2025+ (CFMoto Benelux official/twotyres/Cycle World/fiche/MTC/myNETmoto): 120/70-17 / 180/55-17
]

html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Motor Tyre Set Price Calculator</title>
<style>
  /* bandenleader.nl-inspired theme: white header, orange accents, soft gray surfaces.
     Spacing scale: 8px (label/text ↔ control), 12px (control ↔ control), 16px (sections/cards). */
  :root { --orange:#fb8c00; --orange-dark:#f46f1f; --ink:#413f3c; --bg:#f8f6f7; --card:#fff; --line:#e6e6e6; --green:#00a650; --soft:#6d6a66; --gap-sm:8px; --gap-md:12px; --gap-lg:16px; --cheapest-bg:#fff6e8; --match-bg:#f2fbf5; }
  * { box-sizing:border-box; }
  body { font-family:'Human',Arial,Helvetica,sans-serif; margin:0; background:var(--bg); color:var(--ink); }
  header.main-header { background:var(--card); border-bottom:1px solid var(--line); padding:16px 24px; display:flex; flex-wrap:wrap; align-items:baseline; gap:14px; }
  header .logo { color:var(--orange); font-weight:800; font-size:1.4rem; letter-spacing:-.02em; }
  header .logo .sub { color:var(--ink); font-weight:400; font-size:.95rem; margin-left:8px; }
  .layout { display:flex; gap:var(--gap-lg); max-width:1240px; margin:0 auto; padding:var(--gap-lg); align-items:flex-start; }
  aside.filters { flex:none; width:240px; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:var(--gap-lg); position:sticky; top:var(--gap-lg); }
  aside.filters summary { font-size:1rem; font-weight:700; margin:0 0 var(--gap-sm); cursor:pointer; }
  aside.filters .group + .group { margin-top:var(--gap-lg); }
  .filter-actions { display:flex; justify-content:space-between; gap:var(--gap-sm); margin-bottom:var(--gap-md); }
  .filter-actions a { color:var(--orange); font-size:.78rem; font-weight:700; cursor:pointer; }
  .filter-actions a:hover { text-decoration:underline; }
  ul.brand-list { list-style:none; margin:0; padding:0; max-height:58vh; overflow:auto; }
  ul.brand-list li { padding:4px 0; }
  ul.brand-list label { display:flex; align-items:center; gap:8px; font-size:.85rem; cursor:pointer; text-transform:none; letter-spacing:0; font-weight:400; color:var(--ink); margin:0; }
  ul.brand-list input[type=checkbox] { width:15px; height:15px; accent-color:var(--orange); margin:0; }
  main.content { flex:1; min-width:0; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:var(--gap-lg); margin-bottom:var(--gap-lg); }
  label { display:block; font-weight:600; margin-bottom:var(--gap-sm); font-size:.85rem; text-transform:uppercase; letter-spacing:.04em; color:var(--soft); }
  select, input { width:100%; padding:9px 10px; border:1px solid var(--line); border-radius:6px; font-size:1rem; background:var(--card); color:var(--ink); font-family:inherit; }
  select:focus { outline:2px solid var(--orange); outline-offset:1px; }
  .row { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:var(--gap-md); margin-bottom:var(--gap-sm); }
  .cols { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:var(--gap-lg); margin-top:var(--gap-lg); }
  @media (max-width:760px){ .cols{grid-template-columns:minmax(0,1fr);} }
  .btn { background:var(--orange); color:#fff; border:none; border-radius:6px; padding:10px 18px; font-size:1rem; font-weight:700; cursor:pointer; font-family:inherit; margin-top:var(--gap-lg); }
  .btn:hover { background:var(--orange-dark); }
  .btn:disabled { opacity:.55; cursor:wait; }
  .setprice { display:flex; align-items:baseline; gap:var(--gap-md); }
  .setprice .big { font-size:2.4rem; font-weight:800; color:var(--orange); letter-spacing:-.02em; }
  table { width:100%; border-collapse:collapse; font-size:.9rem; }
  .table-wrap { overflow-x:auto; }  /* wide tables scroll inside their box, never the page */
  th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); }
  th { font-size:.72rem; text-transform:uppercase; letter-spacing:.05em; color:var(--soft); }
  tr.cheapest td { background:var(--cheapest-bg); font-weight:700; }
  tr.match td { background:var(--match-bg); }
  .badge { display:inline-block; background:var(--green); color:#fff; border-radius:4px; padding:2px 7px; font-size:.72rem; font-weight:700; margin-left:var(--gap-sm); }
  .controls { display:flex; flex-wrap:wrap; gap:var(--gap-md); align-items:center; margin-bottom:var(--gap-md); }
  .controls select { width:auto; }
  a { color:var(--orange); text-decoration:none; font-weight:600; }
  a:hover { text-decoration:underline; }
  .muted { color:var(--soft); }
  /* dark mode: follows the OS/browser setting automatically */
  @media (prefers-color-scheme:dark){
    :root { --bg:#151518; --card:#1f1f24; --ink:#e9e7e5; --line:#3a3a40; --soft:#a5a29d; --green:#1fce7d; --cheapest-bg:#3d2a10; --match-bg:#12331f; }
  }
  @media (max-width:860px){ .layout{flex-direction:column;} aside.filters{width:100%;position:static;} ul.brand-list{max-height:220px;} th,td{padding:6px 8px;} .setprice{flex-wrap:wrap;} }
  @media (max-width:480px){ .row{grid-template-columns:1fr;} .row select{font-size:1.05rem;} }
</style>
</head>
<body>
<header class="main-header">
  <div class="logo">Motorbanden<span class="sub">set price calculator</span></div>
</header>
<div class="layout">
  <aside class="filters">
    <details class="group" id="brandGroup" open>
      <summary>Brand</summary>
      <div class="filter-actions">
        <a id="selectAll">Select all</a>
        <a id="clearSel">Clear</a>
      </div>
      <ul class="brand-list" id="brandChecks"></ul>
      <div class="muted" id="brandCount" style="font-size:.75rem;margin-top:var(--gap-sm)"></div>
    </details>
    <details class="group" id="shopGroup" open>
      <summary>Shops</summary>
      <ul class="brand-list" id="shopChecks"></ul>
      <div class="muted" id="shopCount" style="font-size:.75rem;margin-top:var(--gap-sm)"></div>
    </details>
  </aside>
  <main class="content">
    <div class="card">
      <label>Pick a motorcycle (or customize sizes below)</label>
      <select id="preset">
        <option value="-1">Custom</option>
__PRESETS__
      </select>
      <div class="cols">
        <div>
          <label>Front tyre</label>
          <div class="row">
            <select id="fw"></select><select id="fr"></select><select id="fd"></select>
          </div>
          <div class="muted">Width / Aspect / Diameter (inches)</div>
        </div>
        <div>
          <label>Rear tyre</label>
          <div class="row">
            <select id="rw"></select><select id="rr"></select><select id="rd"></select>
          </div>
          <div class="muted">Width / Aspect / Diameter (inches)</div>
        </div>
      </div>
      <button id="searchBtn" class="btn">Search shops</button>
      <div class="muted" id="status" style="margin-top:var(--gap-sm)"></div>
    </div>

    <div class="card" id="results">
      <div class="setprice"><span>Set price:</span><span class="big" id="setTotal">—</span></div>
      <p class="muted" id="setDetail">Press Search to look up prices.</p>
      <div id="sameModelBox">
        <label style="margin-top:var(--gap-lg)">All same-model sets</label>
        <div class="controls">
          <select id="setSort">
            <option value="asc">Sort: price low → high</option>
            <option value="desc">Sort: price high → low</option>
          </select>
        </div>
        <div class="table-wrap"><table id="setTable"></table></div>
      </div>
    </div>

    <div class="cols">
      <div class="card"><h3>Front tyre options</h3><div class="table-wrap"><table id="frontTable"></table></div></div>
      <div class="card"><h3>Rear tyre options</h3><div class="table-wrap"><table id="rearTable"></table></div></div>
    </div>
  </main>
</div>
<script>
const DATA = __DATA__;            // bundled fallback dataset
const PRESETS = __PRESETSJS__;

const fmt = v => '\\u20ac' + v.toFixed(2).replace('.', ',');
const priceCell = d => fmt(d.price);
function uniqSorted(vals){ const s=[...new Set(vals)]; return s.sort((a,b)=>a-b); }

function fillSelect(id, vals){
  const sel=document.getElementById(id);
  const cur=sel.value;
  sel.innerHTML='';
  for(const v of vals){ const o=document.createElement('option'); o.value=v; o.textContent=v; sel.appendChild(o); }
  if([...sel.options].some(o=>o.value===cur)) sel.value=cur;
}

function allWidths(){ return uniqSorted([...DATA.map(d=>d.width), ...PRESETS.map(p=>p.fw), ...PRESETS.map(p=>p.rw)]); }
function allRatios(){ return uniqSorted([...DATA.map(d=>d.ratio), ...PRESETS.map(p=>p.fr), ...PRESETS.map(p=>p.rr)]); }
function allDiams(){ return uniqSorted([...DATA.map(d=>d.diameter), ...PRESETS.map(p=>p.fd), ...PRESETS.map(p=>p.rd)]); }

function sizeStr(d){ return d.width + '/' + d.ratio + '-' + d.diameter + (d.speed ? ' ' + d.speed : ''); }

function modelKey(d){ return d.brand + '||' + d.model; }

function renderTable(tableId, opts, otherKeys, otherLabel){
  const t=document.getElementById(tableId);
  if(!opts.length){ t.innerHTML='<tr><td class="muted">No tyres found for this size on the selected shops.</td></tr>'; return; }
  let rows='<tr><th>Brand & model</th><th>Size</th><th>Price</th><th>Shop</th></tr>';
  opts.forEach((d,i)=>{
    const match=otherKeys.has(modelKey(d));
    const cls=(i===0?'cheapest':'')+(match?' match':'');
    rows += '<tr'+(cls?' class="'+cls+'"':'')+'><td>'+d.brand+' '+d.model+(match?'<span class="badge">also fits '+otherLabel+'</span>':'')+'</td><td>'+sizeStr(d)+'</td><td><a href="'+d.url+'" target="_blank">'+priceCell(d)+'</a></td><td class="muted">'+(d.shop||'bandenleader')+'</td></tr>';
  });
  t.innerHTML=rows;
}

let sameSetsCache=[];
let lastFront=[], lastRear=[];
let brandSel={};   // brand -> checkbox state (default: checked)
const SHOPS=[{id:'bandenleader',label:'bandenleader.nl'},{id:'grip500',label:'grip500.nl'},{id:'tirendo',label:'tirendo.nl'},{id:'motorbandenmarkt',label:'motorbandenmarkt.nl'},{id:'autobandenmarkt',label:'autobandenmarkt.nl'}];
let shopSel={}; SHOPS.forEach(s=>shopSel[s.id]=true);   // shop -> checkbox state (default: checked)
let shopNote={};                                        // shop -> 'archive'/'offline' when the last lookup wasn't live

function renderShopChecks(){
  document.getElementById('shopChecks').innerHTML =
    SHOPS.map(s=>'<li><label><input type="checkbox" data-shop="'+s.id+'"'+(shopSel[s.id]?' checked':'')+'> '+s.label+(shopNote[s.id]?' <span class="muted">('+shopNote[s.id]+')</span>':'')+'</label></li>').join('');
  const n=SHOPS.filter(s=>shopSel[s.id]).length;
  document.getElementById('shopCount').textContent=n+' of '+SHOPS.length+' shops selected';
}

function updateHeadline(){
  const totalEl=document.getElementById('setTotal'), detEl=document.getElementById('setDetail');
  const shown=sameSetsCache.filter(s=>brandSel[s.brand]);
  const cheapest=shown.length ? shown.reduce((a,b)=>a.total<=b.total?a:b) : null;
  if(lastFront.length && lastRear.length){
    if(cheapest){
      totalEl.textContent=fmt(cheapest.total);
      detEl.textContent='Cheapest same-model set'+(shown.length<sameSetsCache.length?' matching your brand filter':'')+': '+cheapest.brand+' '+cheapest.model+' on both wheels ('+lastFront.length+' front and '+lastRear.length+' rear options available, '+shown.length+' same-model sets shown).';
    } else {
      const f=lastFront[0], r=lastRear[0];
      totalEl.textContent=fmt(f.price+r.price);
      detEl.innerHTML='No tyre model is available in both sizes, so this is the cheapest mixed set: '+f.brand+' '+f.model+' (front, <a href="'+f.url+'" target="_blank">'+fmt(f.price)+'</a>) + '+r.brand+' '+r.model+' (rear, <a href="'+r.url+'" target="_blank">'+fmt(r.price)+'</a>) = '+fmt(f.price+r.price)+'.';
    }
  } else {
    totalEl.textContent='—';
    detEl.textContent='No tyres found for the selected sizes.';
  }
}

function renderSameModelSet(){
  const brands=[...new Set(sameSetsCache.map(s=>s.brand))].sort();
  brands.forEach(b=>{ if(!(b in brandSel)) brandSel[b]=true; });
  document.getElementById('brandChecks').innerHTML =
    brands.map(b=>'<li><label><input type="checkbox" data-brand="'+b+'"'+(brandSel[b]?' checked':'')+'> '+b+'</label></li>').join('');
  const nSel=brands.filter(b=>brandSel[b]).length;
  document.getElementById('brandCount').textContent=nSel+' of '+brands.length+' brands selected';
  const dir=document.getElementById('setSort').value;
  const shown=sameSetsCache.filter(s=>brandSel[s.brand]);
  const sorted=shown.slice().sort((a,b)=>dir==='desc' ? b.total-a.total : a.total-b.total);
  const t=document.getElementById('setTable');
  if(!sorted.length){
    t.innerHTML='<tr><td class="muted">No same-model sets match the selected brands.</td></tr>';
  } else {
    let rows='<tr><th>Brand & model</th><th>Front</th><th>Rear</th><th>Set total</th></tr>';
    sorted.forEach(s=>{
      rows+='<tr><td>'+s.brand+' '+s.model+'</td><td><a href="'+s.f.url+'" target="_blank">'+priceCell(s.f)+'</a></td><td><a href="'+s.r.url+'" target="_blank">'+priceCell(s.r)+'</a></td><td><strong>'+fmt(s.total)+'</strong></td></tr>';
    });
    t.innerHTML=rows;
  }
  updateHeadline();
}

function renderAll(front, rear){
  front.sort((a,b)=>a.price-b.price);
  rear.sort((a,b)=>a.price-b.price);
  const fBest={}, rBest={};
  front.forEach(d=>{ const k=modelKey(d); if(!(k in fBest)) fBest[k]=d; });
  rear.forEach(d=>{ const k=modelKey(d); if(!(k in rBest)) rBest[k]=d; });
  const sameSets=Object.keys(fBest).filter(k=>k in rBest)
    .map(k=>({model:fBest[k].model, brand:fBest[k].brand, f:fBest[k], r:rBest[k], total:fBest[k].price+rBest[k].price}))
    .sort((a,b)=>a.total-b.total);
  const fKeys=new Set(Object.values(fBest).map(modelKey));
  const rKeys=new Set(Object.values(rBest).map(modelKey));
  renderTable('frontTable', front, rKeys, 'the rear');
  renderTable('rearTable', rear, fKeys, 'the front');
  sameSetsCache=sameSets;
  lastFront=front; lastRear=rear;
  renderSameModelSet();
}

async function apiGet(path){
  const opts={signal:AbortSignal.timeout(180000)};   // archive fetches can take a few seconds; the two sizes look up in parallel
  let r;
  try{ r=await fetch(path, opts); if(!r.ok) throw 0; }
  catch(e){ r=await fetch('http://localhost:8731'+path, opts); if(!r.ok) throw 0; }
  return await r.json();
}

let searching=false;
async function doSearch(){
  if(searching) return;
  const shops=SHOPS.filter(s=>shopSel[s.id]).map(s=>s.id);
  if(!shops.length){ document.getElementById('status').textContent='Select at least one shop to search.'; return; }
  searching=true;
  const btn=document.getElementById('searchBtn');
  const fw=+document.getElementById('fw').value, fr=+document.getElementById('fr').value, fd=+document.getElementById('fd').value;
  const rw=+document.getElementById('rw').value, rr=+document.getElementById('rr').value, rd=+document.getElementById('rd').value;
  btn.disabled=true;
  document.getElementById('status').textContent='Looking up '+fw+'/'+fr+'-'+fd+' and '+rw+'/'+rr+'-'+rd+' on '+shops.length+' shop(s)\\u2026';
  shops.forEach(id=>shopNote[id]='');
  const q='?shops='+shops.join(',');
  const [f, r] = await Promise.all([
    apiGet('/api/size/'+fw+'-'+fr+'-'+fd+q).catch(()=>null),
    apiGet('/api/size/'+rw+'-'+rr+'-'+rd+q).catch(()=>null),
  ]);
  btn.disabled=false; searching=false;
  const prep=(res,w,ra,di)=>{
    if(!res){
      shops.forEach(id=>shopNote[id]='offline');
      return DATA.filter(x=>x.width==w&&x.ratio==ra&&x.diameter==di).sort((a,b)=>a.price-b.price);
    }
    const items=[];
    for(const s of res.shops){
      const ps=res.per_shop[s];
      if(!ps){ shopNote[s]='offline'; continue; }
      if(ps.source!=='live') shopNote[s]='archive';
      items.push(...res.items.filter(x=>x.shop===s&&x.width==w&&x.ratio==ra&&x.diameter==di));
    }
    items.sort((a,b)=>a.price-b.price);
    return items;
  };
  const front=prep(f,fw,fr,fd), rear=prep(r,rw,rr,rd);
  document.getElementById('status').textContent='';
  renderShopChecks();
  renderAll(front, rear);
}

function applyPreset(i){
  if(i<0) return;
  const p=PRESETS[i];
  document.getElementById('fw').value=p.fw; document.getElementById('fr').value=p.fr; document.getElementById('fd').value=p.fd;
  document.getElementById('rw').value=p.rw; document.getElementById('rr').value=p.rr; document.getElementById('rd').value=p.rd;
  doSearch();
}

fillSelect('fw', allWidths()); fillSelect('fr', allRatios()); fillSelect('fd', allDiams());
fillSelect('rw', allWidths()); fillSelect('rr', allRatios()); fillSelect('rd', allDiams());
document.getElementById('setSort').addEventListener('change', renderSameModelSet);
document.getElementById('brandChecks').addEventListener('change', e=>{
  const cb=e.target; if(cb.dataset.brand){ brandSel[cb.dataset.brand]=cb.checked; renderSameModelSet(); }
});
document.getElementById('selectAll').addEventListener('click', ()=>{ Object.keys(brandSel).forEach(b=>brandSel[b]=true); renderSameModelSet(); });
document.getElementById('clearSel').addEventListener('click', ()=>{ Object.keys(brandSel).forEach(b=>brandSel[b]=false); renderSameModelSet(); });
document.getElementById('preset').addEventListener('change', e=>applyPreset(+e.target.value));
document.getElementById('searchBtn').addEventListener('click', doSearch);
renderShopChecks();
document.getElementById('shopChecks').addEventListener('change', e=>{
  const cb=e.target; if(cb.dataset.shop){ shopSel[cb.dataset.shop]=cb.checked; renderShopChecks(); }
});
document.getElementById('preset').value='0';
// on phones, fold the brand/shop pickers away so the bike and tyre selectors are the focus
const phoneMQ = window.matchMedia('(max-width:860px)');
const foldFilters = () => { if (phoneMQ.matches) { document.getElementById('brandGroup').open=false; document.getElementById('shopGroup').open=false; } };
foldFilters();
phoneMQ.addEventListener('change', foldFilters);
applyPreset(0);   // fills CB650R sizes and triggers the first search
</script>
</body>
</html>
"""

def build_preset_opts():
    # group by manufacturer in order of first appearance, optgroups in the dropdown
    groups = {}
    for i, (brand, name, *_) in enumerate(PRESETS):
        groups.setdefault(brand, []).append((i, name))
    lines = []
    for brand, items in groups.items():
        lines.append(f'      <optgroup label="{brand}">')
        for i, name in items:
            label = name[len(brand) + 1:] if name.startswith(brand + " ") else name
            lines.append(f'        <option value="{i}">{label}</option>')
        lines.append('      </optgroup>')
    return "\n".join(lines)

preset_opts = build_preset_opts()
preset_js = json.dumps([{"brand": b, "name": n, "fw": fw, "fr": fr, "fd": fd, "rw": rw, "rr": rr, "rd": rd}
                        for b, n, fw, fr, fd, rw, rr, rd in PRESETS])

out = (html
       .replace('__PRESETS__', preset_opts)
       .replace('__PRESETSJS__', preset_js)
       .replace('__DATA__', json.dumps(DATA)))

path = os.path.join(os.path.dirname(HERE), 'motorbanden.html')
open(path, 'w', encoding='utf-8').write(out)
print('wrote', path, len(out), 'bytes')
