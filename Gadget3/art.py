import hashlib
from xml.sax.saxutils import escape
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .models import Product

PALETTES = [("#1e3a8a", "#60a5fa"), ("#7c3aed", "#c4b5fd"), ("#be123c", "#fda4af"),
            ("#047857", "#6ee7b7"), ("#c2410c", "#fdba74"), ("#0f172a", "#94a3b8"),
            ("#a16207", "#fde047")]

COLOR_PAL = {"black": ("#111827", "#6b7280"), "blue": ("#1d4ed8", "#93c5fd"), "silver": ("#94a3b8", "#e2e8f0"),
             "gold": ("#b45309", "#fde68a"), "green": ("#047857", "#6ee7b7"), "red": ("#b91c1c", "#fca5a5"),
             "purple": ("#6d28d9", "#c4b5fd"), "white": ("#cbd5e1", "#f8fafc"), "pink": ("#be185d", "#f9a8d4"),
             "grey": ("#475569", "#cbd5e1"), "gray": ("#475569", "#cbd5e1"), "orange": ("#c2410c", "#fdba74"),
             "yellow": ("#a16207", "#fde047"), "titanium": ("#57534e", "#d6d3d1"), "midnight": ("#0f172a", "#475569")}

BGS = ["#fef3c7", "#e0f2fd", "#fce7f3", "#dcfce7", "#ede9fe", "#ffedd5"]


def _pal(name):
    h = int(hashlib.md5(name.encode()).hexdigest(), 16)
    return PALETTES[h % len(PALETTES)]


def _defs(c1, c2):
    return (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/>'
            f'</linearGradient></defs>')


def _phone(x, y, w, h, c1, c2, view):
    if view == 1:
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="url(#g)"/>'
                f'<rect x="{x+16}" y="{y+16}" width="62" height="62" rx="16" fill="#0008"/>'
                f'<circle cx="{x+35}" cy="{y+35}" r="12" fill="#111"/>'
                f'<circle cx="{x+60}" cy="{y+60}" r="12" fill="#111"/>'
                f'<circle cx="{x+w/2}" cy="{y+h/2}" r="16" fill="#fff5"/>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#111827"/>'
            f'<rect x="{x+8}" y="{y+8}" width="{w-16}" height="{h-16}" rx="20" fill="url(#g)"/>'
            f'<rect x="{x+w/2-22}" y="{y+14}" width="44" height="10" rx="5" fill="#111827"/>'
            f'<circle cx="{x+w/2}" cy="{y+h/2}" r="34" fill="#fff3"/>')


def _body(cat, c1, c2, view):
    if cat == "Mobiles":
        if view == 2:
            return '<rect x="185" y="40" width="30" height="320" rx="14" fill="url(#g)"/>'
        if view == 3:
            return _phone(90, 60, 130, 290, c1, c2, 0) + _phone(190, 40, 130, 290, c1, c2, 1)
        return _phone(130, 40, 140, 320, c1, c2, view)
    if cat == "Laptops":
        a = ('<rect x="70" y="90" width="260" height="170" rx="10" fill="#111827"/>'
             '<rect x="80" y="100" width="240" height="150" rx="4" fill="url(#g)"/>')
        if view == 1:
            a = ('<rect x="70" y="90" width="260" height="170" rx="10" fill="url(#g)"/>'
                 '<circle cx="200" cy="175" r="18" fill="#fff6"/>')
        return (a + '<polygon points="40,270 360,270 335,298 65,298" fill="#cbd5e1"/>'
                '<rect x="170" y="270" width="60" height="8" rx="4" fill="#94a3b8"/>')
    if cat == "Earphones":
        if view in (1, 3):
            return ('<ellipse cx="150" cy="210" rx="32" ry="48" fill="url(#g)"/>'
                    '<rect x="140" y="250" width="20" height="90" rx="10" fill="url(#g)"/>'
                    '<ellipse cx="250" cy="210" rx="32" ry="48" fill="url(#g)"/>'
                    '<rect x="240" y="250" width="20" height="90" rx="10" fill="url(#g)"/>')
        return ('<path d="M110 220 A90 110 0 0 1 290 220" fill="none" stroke="#1f2937" '
                'stroke-width="18" stroke-linecap="round"/>'
                '<rect x="80" y="205" width="55" height="95" rx="24" fill="url(#g)"/>'
                '<rect x="265" y="205" width="55" height="95" rx="24" fill="url(#g)"/>')
    if cat == "Smartwatches":
        return ('<rect x="160" y="30" width="80" height="340" rx="22" fill="#1f2937"/>'
                '<rect x="115" y="110" width="170" height="180" rx="42" fill="#111827"/>'
                '<rect x="124" y="119" width="152" height="162" rx="34" fill="url(#g)"/>'
                '<circle cx="200" cy="200" r="40" fill="#fff3"/>'
                '<rect x="284" y="170" width="10" height="40" rx="5" fill="#64748b"/>')
    if cat == "Power Banks":
        dots = "".join(f'<circle cx="{150+i*33}" cy="120" r="7" fill="#fff"/>' for i in range(4))
        return (f'<rect x="120" y="70" width="160" height="270" rx="26" fill="url(#g)"/>{dots}'
                '<rect x="170" y="330" width="60" height="10" rx="5" fill="#111"/>'
                '<text x="200" y="230" font-size="22" text-anchor="middle" fill="#fff" '
                'font-family="Arial" font-weight="bold">POWER</text>')
    if cat == "TVs":
        return ('<rect x="40" y="90" width="320" height="190" rx="8" fill="#111827"/>'
                '<rect x="48" y="98" width="304" height="174" fill="url(#g)"/>'
                '<polygon points="170,280 230,280 250,320 150,320" fill="#475569"/>'
                '<rect x="110" y="320" width="180" height="10" rx="5" fill="#334155"/>')
    if cat == "Speakers":
        dots = "".join(f'<circle cx="{150+i*25}" cy="{120+j*30}" r="5" fill="#fff6"/>'
                       for i in range(5) for j in range(6))
        return (f'<rect x="110" y="70" width="180" height="270" rx="60" fill="url(#g)"/>{dots}'
                '<circle cx="200" cy="300" r="14" fill="#fff"/>')
    return '<rect x="110" y="90" width="180" height="220" rx="30" fill="url(#g)"/>'


def product_art(request, pk, n=0):
    p = get_object_or_404(Product, pk=pk)
    c1, c2 = _pal(p.name)
    c1, c2 = COLOR_PAL.get(request.GET.get('c', '').strip().lower(), (c1, c2))
    view = int(n) % 6
    body = _body(p.category, c1, c2, view % 4)
    if view == 4:
        body = f'<g transform="translate(200 200) scale(1.3) translate(-200 -200)">{body}</g>'
    elif view == 5:
        body = f'<g transform="rotate(-10 200 200)">{body}</g>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{_defs(c1, c2)}'
           f'<rect width="400" height="400" fill="{BGS[view]}"/>'
           f'<ellipse cx="200" cy="372" rx="110" ry="9" fill="#0002"/>{body}'
           f'<text x="200" y="394" font-size="15" text-anchor="middle" fill="#334155" '
           f'font-family="Arial" font-weight="bold">{escape(p.name[:34])}</text></svg>')
    return HttpResponse(svg, content_type="image/svg+xml")


def brand_art(request, name):
    c1, c2 = _pal(name)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 80">{_defs(c1, c2)}'
           f'<rect width="200" height="80" rx="14" fill="url(#g)"/>'
           f'<text x="100" y="50" font-size="28" text-anchor="middle" fill="#fff" '
           f'font-family="Arial" font-weight="bold">{escape(name[:12])}</text></svg>')
    return HttpResponse(svg, content_type="image/svg+xml")


def cat_art(request, name):
    c1, c2 = _pal(name)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{_defs(c1, c2)}'
           f'<circle cx="200" cy="200" r="195" fill="{c2}" fill-opacity=".35"/>'
           f'<g transform="translate(200 205) scale(.72) translate(-200 -200)">'
           f'{_body(name, c1, c2, 0)}</g></svg>')
    return HttpResponse(svg, content_type="image/svg+xml")


def banner_art(request, name):
    c1, c2 = _pal(name)
    offers = ["Up to 30% off", "Best price in 4 stores", "Free delivery", "Top brands, low prices"]
    offer = offers[len(name) % len(offers)]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" '
           f'preserveAspectRatio="xMidYMid slice">'
           f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="0">'
           f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
           f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
           f'<stop offset="0" stop-color="#ffe500"/><stop offset="1" stop-color="#fb641b"/>'
           f'</linearGradient></defs>'
           f'<rect width="1200" height="400" fill="url(#bg)"/>'
           f'<circle cx="930" cy="200" r="230" fill="#fff" fill-opacity=".18"/>'
           f'<circle cx="1100" cy="40" r="90" fill="#fff" fill-opacity=".12"/>'
           f'<g transform="translate(730 0)">{_body(name, "#ffe500", "#fb641b", 0)}</g>'
           f'<text x="70" y="160" font-size="68" fill="#fff" font-family="Arial" '
           f'font-weight="800">{escape(name)} Fest</text>'
           f'<text x="70" y="220" font-size="30" fill="#fff" font-family="Arial">{escape(offer)}</text>'
           f'<rect x="70" y="256" width="200" height="56" rx="28" fill="#ffe500"/>'
           f'<text x="170" y="293" font-size="24" text-anchor="middle" fill="#222" '
           f'font-family="Arial" font-weight="800">SHOP NOW</text></svg>')
    return HttpResponse(svg, content_type="image/svg+xml")