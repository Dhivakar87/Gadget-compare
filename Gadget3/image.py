import json
import urllib.parse
import urllib.request

API = 'https://commons.wikimedia.org/w/api.php'
HEADERS = {'User-Agent': 'Gadget CompareStudentProject/1.0 (college project)'}

CATEGORY_TERMS = {
    'Mobiles': 'smartphone',
    'Laptops': 'laptop computer',
    'Earphones': 'wireless earphones',
    'Smartwatches': 'smartwatch',
    'Power Banks': 'power bank',
    'TVs': 'smart TV television',
    'Speakers': 'bluetooth speaker',
}


def _search(term):
    params = {
        'action': 'query', 'generator': 'search', 'gsrnamespace': 6,
        'gsrlimit': 10, 'gsrsearch': term, 'prop': 'imageinfo',
        'iiprop': 'url|mime', 'iiurlwidth': 600, 'format': 'json',
    }
    url = API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode('utf-8'))
    pages = (data.get('query') or {}).get('pages', {})
    found = []
    for page in sorted(pages.values(), key=lambda x: x.get('index', 0)):
        info = (page.get('imageinfo') or [{}])[0]
        if info.get('mime') in ('image/jpeg', 'image/png') and info.get('thumburl'):
            found.append(info['thumburl'])
    return found


def find_images(product, limit=4):
    cat = CATEGORY_TERMS.get(product.category, product.category)
    terms = [product.name, f'{product.brand} {cat}', cat]
    urls = []
    for t in terms:
        try:
            for u in _search(t):
                if u not in urls:
                    urls.append(u)
        except Exception:
            continue
        if len(urls) >= limit:
            break
    return urls[:limit]