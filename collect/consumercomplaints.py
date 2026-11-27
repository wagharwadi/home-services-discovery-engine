"""Urban Company complaints from consumercomplaints.in (robots.txt allows these pages; checked 26 Nov 2026).

Privacy: complainants' names, profile links and the "Address" field are NEVER saved. From the address we keep only
the city name, and only when it matches a known city (needed for the city split; not identifying).
Polite: one request at a time, ~1 s apart. Run: python collect/consumercomplaints.py [max_pages]
"""
import html
import re
import sys
import time

import requests

from common import save

BASE = "https://www.consumercomplaints.in"
COMPANY = "/urban-company-b115885"
MAX_PAGES = int(sys.argv[1]) if len(sys.argv) > 1 else 100
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/130 Safari/537.36 (student research)"}
CITIES = {  # name in text -> canonical city (top metros first, then Tier 2)
    "bangalore": "Bengaluru", "bengaluru": "Bengaluru", "mumbai": "Mumbai", "navi mumbai": "Mumbai",
    "thane": "Mumbai", "delhi": "Delhi NCR", "new delhi": "Delhi NCR", "noida": "Delhi NCR", "gurgaon": "Delhi NCR",
    "gurugram": "Delhi NCR", "ghaziabad": "Delhi NCR", "faridabad": "Delhi NCR", "hyderabad": "Hyderabad",
    "secunderabad": "Hyderabad", "chennai": "Chennai", "pune": "Pune", "kolkata": "Kolkata", "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur", "lucknow": "Lucknow", "chandigarh": "Chandigarh", "mohali": "Chandigarh", "indore": "Indore",
    "bhopal": "Bhopal", "nagpur": "Nagpur", "surat": "Surat", "vadodara": "Vadodara", "kochi": "Kochi",
    "coimbatore": "Coimbatore", "visakhapatnam": "Visakhapatnam", "vizag": "Visakhapatnam", "patna": "Patna",
    "bhubaneswar": "Bhubaneswar", "dehradun": "Dehradun", "ludhiana": "Ludhiana", "mysore": "Mysuru",
    "mysuru": "Mysuru", "nashik": "Nashik", "goa": "Goa", "kanpur": "Kanpur", "agra": "Agra", "raipur": "Raipur",
}
sess = requests.Session()
sess.headers.update(H)


def get(path):
    for attempt in range(3):
        try:
            r = sess.get(BASE + path, timeout=40)
            if r.status_code == 200:
                return r.text
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(4 * (attempt + 1))
    return None


def clean(fragment):
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    text = html.unescape(re.sub(r"<[^>]+>", " ", fragment))
    return re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*\n+", "\n", text)).strip()


def city_from(fields_html):
    low = clean(fields_html).lower()
    for k in sorted(CITIES, key=len, reverse=True):
        if re.search(r"\b" + re.escape(k) + r"\b", low):
            return CITIES[k]
    return ""


links = []
for page in range(1, MAX_PAGES + 1):
    t = get(COMPANY if page == 1 else f"{COMPANY}/page/{page}")
    if not t:
        break
    new = [l for l in dict.fromkeys(re.findall(r'href="(/urban-company-[a-z0-9-]+-c\d+)"', t)) if l not in links]
    if not new:
        break
    links += new
    print(f"  listing page {page}: {len(links)} complaint links", flush=True)
    time.sleep(1)

rows = []
for i, path in enumerate(links, 1):
    d = get(path)
    time.sleep(1)
    if not d:
        continue
    title = re.search(r"<h1[^>]*>(.*?)</h1>", d, re.S)
    title = clean(title.group(1)).replace("[Resolved]", "").replace("Urban Company —", "").strip() if title else ""
    date = re.search(r'itemprop="datePublished" content="(\d{4}-\d{2}-\d{2})', d)
    body = re.search(r'itemprop="reviewBody">(.*?)<div class="ads-compl-after-text"', d, re.S) or \
        re.search(r'itemprop="reviewBody">(.*?)</td>', d, re.S)
    if not body:
        continue
    raw = body.group(1)
    fields = "".join(re.findall(r'<table class="custom-fields".*?</table>', raw, re.S))
    text = clean(re.sub(r'<table class="custom-fields".*?</table>', " ", raw, flags=re.S))
    rows.append({"source": "consumercomplaints", "item_id": path.rsplit("-c", 1)[-1],
                 "date": date.group(1) if date else "", "url": BASE + path, "rating": "",
                 "context": f"title: {title} | city: {city_from(fields)}", "text": text})
    if i % 50 == 0:
        print(f"  complaints fetched: {i}/{len(links)}", flush=True)

save(rows, "consumercomplaints")
