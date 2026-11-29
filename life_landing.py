"""Life & Arts landing body for dist/la/index.html.

The layout matches the Life & Arts design in app/index.html (carnival and festival circuit, the sound of the
region, style and screen, the fashion lookbook, the Caribbean art wall, beach and island, taste, the lime, and the
desk list). Each card links to its own story page. Pictures come from the story's own image in dist/images/.
Stories with no picture show a gradient placeholder, never a broken image.

Visible copy here follows the house style: no em dashes.
"""
import html as _html
import re

def esc(s):
    return _html.escape(str(s or ""), quote=True)

GENRES = [
    ("Soca", "#E0643A", re.compile(r"\bsoca\b", re.I)),
    ("Calypso", "#F2B134", re.compile(r"calypso|sparrow", re.I)),
    ("Zouk and Kassav", "#C2185B", re.compile(r"kassav|zouk", re.I)),
    ("Bouyon", "#2BB394", re.compile(r"bouyon", re.I)),
    ("Reggae", "#7CB342", re.compile(r"reggae|sumfest|dancehall", re.I)),
    ("Steelpan", "#B89849", re.compile(r"steel ?pan", re.I)),
    ("Lyrics", "#7E57C2", re.compile(r"lyric", re.I)),
]

LOOKBOOK = [
    ("01", "Carnival, the head wrap and the bodysuit"), ("02", "The sheer and the feather"),
    ("03", "Green, feathers and the crystal line"), ("04", "Purple fringe and the Carnival headdress"),
    ("05", "Blue and pink, on the street"), ("06", "Feathers, pearls and the white line"),
    ("07", "Steps, colour and the group look"), ("08", "Orange star, the full headdress"),
    ("09", "The costume walk, in the street"), ("10", "Pattern and the long line"),
    ("11", "Six looks on the runway"), ("12", "Palm leaf and print"), ("13", "Caribbean style, in colour"),
]

# The ten artists, spelled as the Ledger has confirmed them.
ARTISTS = [
    ("Edna Manley", "Jamaica"), ("Edouard Duval-Carrié", "Haiti"), ("Amelia Peláez", "Cuba"),
    ("John Dunkley", "Jamaica"), ("Michel-Jean Cazabon", "Trinidad and Tobago"), ("Ebony G. Patterson", "Jamaica"),
    ("Nari Ward", "Jamaica"), ("Hulda Guzmán", "Dominican Republic"), ("Daniel Lind-Ramos", "Puerto Rico"),
    ("Vaughn Anslyn", "Nevis"),
]
ART_GRADIENTS = [
    "linear-gradient(135deg,#0F83A6,#4FC3A1)", "linear-gradient(135deg,#E0643A,#F2B134)",
    "linear-gradient(135deg,#C2185B,#E0643A)", "linear-gradient(135deg,#2BB394,#0B2545)",
    "linear-gradient(135deg,#F2B134,#7CB342)", "linear-gradient(135deg,#7E57C2,#0F83A6)",
    "linear-gradient(135deg,#0B2545,#E0643A)", "linear-gradient(135deg,#4FC3A1,#C2185B)",
    "linear-gradient(135deg,#B89849,#0F83A6)", "linear-gradient(135deg,#E0643A,#7E57C2)",
]

FAVICON = '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20viewBox%3D%270%200%20200%20200%27%3E%3Ccircle%20cx%3D%27100%27%20cy%3D%27100%27%20r%3D%2796%27%20fill%3D%27%23000000%27%2F%3E%3Ctext%20x%3D%27100%27%20y%3D%27129%27%20fill%3D%27%23FFFFFF%27%20font-family%3D%27Georgia%2Cserif%27%20font-weight%3D%27900%27%20font-size%3D%2778%27%20text-anchor%3D%27middle%27%20letter-spacing%3D%27-4%27%3ETCL%3C%2Ftext%3E%3C%2Fsvg%3E">'

CSS = """.lav-page{max-width:1280px;margin:0 auto}.lav-sec{margin:52px 0 0;padding:0}.lav-hd{margin:0 0 20px}.lav-bar{display:block;width:72px;height:7px;background:linear-gradient(90deg,#E0643A,#F2B134,#2BB394,#0F83A6);margin-bottom:14px;border-radius:2px}.lav-t{font-family:'Fraunces',Georgia,serif;font-size:34px;font-weight:700;line-height:1.08;color:#1b1a17;margin:0;letter-spacing:-.01em}.lav-t a{color:#E0643A;text-decoration:none;cursor:pointer;margin-left:6px}.lav-sub{font-family:'Inter',system-ui,sans-serif;font-size:16px;line-height:1.5;color:#4a463d;margin:10px 0 0;max-width:720px}.lav-hd-dark .lav-t{color:#FBF6E9}.lav-hd-dark .lav-sub{color:#cfe3ea}.lav-k{display:block;font-family:'JetBrains Mono',ui-monospace,monospace;font-size:10.5px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#E0643A;margin-bottom:6px}.lav-chip{display:inline-block;font-family:'JetBrains Mono',ui-monospace,monospace;font-size:10.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#fff;padding:5px 10px;border-radius:2px;margin:0 0 10px}.lav-by{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;color:#6b6558;letter-spacing:.03em}.lav-carn{background:linear-gradient(118deg,#0B2545 0%,#0F83A6 52%,#E0643A 100%);border-radius:6px;padding:36px 30px 30px;position:relative;overflow:hidden;color:#fff}.lav-carn:before{content:"";position:absolute;right:-80px;top:-80px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle,rgba(242,177,52,.55),rgba(242,177,52,0) 70%)}.lav-carn .lav-t{color:#fff}.lav-carn .lav-t a{color:#F2B134}.lav-carn .lav-sub{color:#e6f4f8}.lav-festrow{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:24px;position:relative}.lav-fest{display:block;background:rgba(11,37,69,.42);border-radius:4px;overflow:hidden;cursor:pointer;color:#fff}.lav-festimg{position:relative;aspect-ratio:4/5;overflow:hidden}.lav-festtx{padding:14px 16px 18px}.lav-festtx .lav-chip{margin-bottom:8px}.lav-festtx h4{font-family:'Fraunces',Georgia,serif;font-size:18px;line-height:1.25;font-weight:600;margin:0 0 8px;color:#fff}.lav-festtx .lav-by{color:#dbeff5}.lav-dark{background:#0B2545;border-radius:6px;padding:36px 30px 32px;margin-top:52px;color:#FBF6E9}.lav-dark .lav-sec-in{margin:0}.lav-genres{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 26px}.lav-gchip{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#fff;padding:8px 14px;border-radius:99px;cursor:default}.lav-gchip.off{background:transparent!important;border:1px dashed #6f8aa3;color:#a9bfcf}.lav-musicgrid{display:grid;grid-template-columns:1.25fr 1fr;gap:34px;align-items:start}.lav-dark .lav-ov{background:#081a33}.lav-num{display:flex;gap:16px;padding:18px 0;border-bottom:1px solid rgba(251,246,233,.16);cursor:pointer;color:#FBF6E9}.lav-no{font-family:'Fraunces',Georgia,serif;font-size:38px;font-weight:700;line-height:1;min-width:58px}.lav-num h4{font-family:'Fraunces',Georgia,serif;font-size:20px;line-height:1.25;font-weight:600;margin:0}.lav-num .lav-k{margin-bottom:6px}.lav-open{padding:20px 22px;border:1px dashed #6f8aa3;border-radius:4px;color:#dbe7ef}.lav-open h4{font-family:'Fraunces',Georgia,serif;font-size:20px;margin:0 0 8px;color:#fff}.lav-open p{font-family:'Inter',system-ui,sans-serif;font-size:15px;line-height:1.5;margin:0}.lav-ph{position:absolute;inset:0;background:linear-gradient(135deg,#0F83A6 0%,#2BB394 45%,#E0643A 100%)}.lav-ov{position:relative;display:block;aspect-ratio:16/10;overflow:hidden;cursor:pointer;color:#fff;border-radius:4px;background:#1b1a17}.lav-ovimg{position:absolute;inset:0}.lav-ov:after{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(11,37,69,0) 25%,rgba(11,37,69,.92) 100%)}.lav-ovtx{position:absolute;left:0;right:0;bottom:0;padding:22px 26px;z-index:2}.lav-ovtx .lav-k{color:#4FC3A1}.lav-ovtx h3{font-family:'Fraunces',Georgia,serif;font-size:32px;line-height:1.12;font-weight:600;color:#fff;margin:4px 0 0}.lav-ovtx p{font-family:'Inter',system-ui,sans-serif;font-size:16px;line-height:1.5;color:#f3ead6;margin:10px 0 0;max-width:640px}.lav-style{display:grid;grid-template-columns:1.6fr 1fr;gap:30px;align-items:start}.lav-si{display:block;padding:0 0 18px;margin-bottom:18px;border-bottom:1px solid #E6DCC6;cursor:pointer;color:#1b1a17}.lav-si h4{font-family:'Fraunces',Georgia,serif;font-size:22px;line-height:1.25;font-weight:600;margin:8px 0 8px}.lav-rail{display:flex;gap:18px;overflow-x:auto;padding:4px 2px 18px;scroll-snap-type:x mandatory}.lav-t8{flex:0 0 268px;scroll-snap-align:start;cursor:pointer;color:#1b1a17}.lav-t8img{position:relative;aspect-ratio:3/4;overflow:hidden;border-radius:4px;margin-bottom:12px;border-bottom:5px solid #2BB394}.lav-t8 h4{font-family:'Fraunces',Georgia,serif;font-size:19px;line-height:1.25;font-weight:600;margin:4px 0 0}.lav-grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.lav-c{display:flex;flex-direction:column;height:100%;box-sizing:border-box;cursor:pointer;color:#1b1a17}.lav-c .lav-by{margin-top:auto;padding-top:8px}.lav-cimg{position:relative;aspect-ratio:4/3;overflow:hidden;border-radius:3px;margin-bottom:12px;border-top:5px solid #E0643A}.lav-c h4{font-family:'Fraunces',Georgia,serif;font-size:20px;line-height:1.25;font-weight:600;margin:6px 0}.lav-c p{font-family:'Inter',system-ui,sans-serif;font-size:14.5px;line-height:1.5;color:#4a463d;margin:0 0 8px}.lav-lime{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.lav-lime .lav-c{background:#fff;padding:0 0 18px;border:1px solid #E6DCC6;border-radius:4px;overflow:hidden}.lav-lime .lav-cimg{margin:0 0 14px;border-radius:0;border-top:0;border-bottom:5px solid #F2B134}.lav-lime .lav-k,.lav-lime h4,.lav-lime p,.lav-lime .lav-by{padding-left:18px;padding-right:18px}.lav-mini{display:grid;grid-template-columns:1fr 1fr;gap:0 40px;margin-top:6px}.lav-m{display:grid;grid-template-columns:132px 1fr;gap:18px;padding:16px 0;border-bottom:1px solid #E6DCC6;cursor:pointer;color:#1b1a17}.lav-mi{position:relative;aspect-ratio:1/1;overflow:hidden;border-radius:3px}.lav-m h4{font-family:'Fraunces',Georgia,serif;font-size:19px;line-height:1.25;font-weight:600;margin:6px 0 8px}.lav-look{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:20px}.lav-lk{margin:0}.lav-lkimg{position:relative;aspect-ratio:4/5;overflow:hidden;border-radius:4px;background:#0B2545}.lav-lkimg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.lav-lk figcaption{font-family:'Inter',system-ui,sans-serif;font-size:14px;line-height:1.4;color:#4a463d;margin-top:8px}.lav-art{display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-top:20px}.lav-aw{margin:0;background:#fff;border:1px solid #E6DCC6;border-radius:4px;overflow:hidden}.lav-awimg{position:relative;aspect-ratio:1/1;display:flex;align-items:flex-end;justify-content:flex-start;padding:12px}.lav-awtag{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:10px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#fff;background:rgba(11,37,69,.55);padding:5px 8px;border-radius:2px}.lav-awtx{padding:12px 14px 14px}.lav-awtx h4{font-family:'Fraunces',Georgia,serif;font-size:17px;line-height:1.25;font-weight:600;margin:8px 0 0;color:#1b1a17}@media(max-width:1000px){.lav-festrow{grid-template-columns:repeat(2,1fr)}.lav-musicgrid,.lav-style{grid-template-columns:1fr}.lav-grid3,.lav-lime{grid-template-columns:1fr 1fr}}@media(max-width:700px){.lav-art{grid-template-columns:1fr 1fr}.lav-look{grid-template-columns:1fr 1fr}.lav-festrow,.lav-grid3,.lav-lime,.lav-mini{grid-template-columns:1fr}.lav-t{font-size:27px}.lav-ovtx h3{font-size:25px}.lav-carn,.lav-dark{padding:26px 18px}.lav-no{font-size:30px;min-width:44px}.lav-t8{flex-basis:230px}}.lah-sub{background:#FBF6E9;border-bottom:1px solid #E6DCC6}
.lah-navin{display:flex;gap:20px;align-items:stretch;height:72px;white-space:nowrap;overflow-x:auto;scrollbar-width:none}
.lah-navin::-webkit-scrollbar{display:none}
.lah-navin a,.lah-sublock{display:flex;align-items:center;font-family:'Inter',system-ui,sans-serif;font-size:14px;color:#1b1a17;text-decoration:none;border:0;border-bottom:3px solid transparent;background:none;cursor:pointer;flex:0 0 auto;padding:0}
.lah-navin a.on{color:#0F83A6;border-bottom-color:#0F83A6;font-weight:600}
.lah-navin a:hover,.lah-sublock:hover{color:#0F83A6}
.lah-coming{position:fixed;inset:0;background:rgba(11,37,69,.6);display:none;align-items:center;justify-content:center;z-index:60;padding:20px}
.lah-coming.on{display:flex}
.lah-coming-box{background:#FBF6E9;max-width:420px;width:100%;padding:30px 28px;border-radius:4px;font-family:'Inter',system-ui,sans-serif;color:#1b1a17}
.lah-coming-k{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#E0643A;margin:0 0 8px}
.lah-coming h2{font-family:'Fraunces',Georgia,serif;font-size:30px;margin:0 0 10px;color:#1b1a17}
.lah-coming p{font-size:16px;line-height:1.5;margin:0 0 20px;color:#4a463d}
.lah-coming-x{font-family:'Inter',system-ui,sans-serif;font-size:14px;font-weight:600;color:#FBF6E9;background:#1b1a17;border:0;padding:10px 18px;border-radius:2px;cursor:pointer}"""


def _genre(a):
    t = " ".join([a.get("headline") or "", a.get("stand") or "", a.get("sub") or ""])
    for k, c, rx in GENRES:
        if rx.search(t):
            return k, c
    return "Music", "#0F83A6"


def _img(a, imgs):
    src = imgs.get(a.get("id"))
    if src:
        return ('<img src="%s" alt="" loading="lazy" style="width:100%%;height:100%%;object-fit:cover;display:block">'
                % esc(src))
    return '<div class="lav-ph"></div>'


def _href(a, slugs):
    slug = slugs.get(a.get("id"))
    return "/stories/%s.html" % slug if slug else "#"


def _eb(a):
    return esc(a.get("eyebrow") or a.get("sec") or "")


def _by(a):
    return esc(a.get("byline") or "The Caribbean Ledger")


def _chip(k, c):
    return '<span class="lav-chip" style="background:%s">%s</span>' % (c, esc(k))


def _head(title, desc="", dark=False):
    return ('<div class="lav-hd%s"><span class="lav-bar"></span><h2 class="lav-t">%s</h2>%s</div>'
            % (" lav-hd-dark" if dark else "", esc(title),
               ('<p class="lav-sub">%s</p>' % esc(desc)) if desc else ""))


def _open(name, line):
    return ('<div class="lav-open"><span class="lav-k">Desk opening</span><h4>The %s desk is opening</h4>'
            '<p>%s</p></div>' % (esc(name), esc(line)))


def _side(a, slugs):
    return ('<a class="lav-si" href="%s"><span class="lav-k">%s</span><h4>%s</h4><div class="lav-by">%s</div></a>'
            % (_href(a, slugs), _eb(a), esc(a.get("headline")), _by(a)))


def _card(a, slugs, imgs):
    stand = ('<p>%s</p>' % esc(a.get("stand"))) if a.get("stand") else ""
    return ('<a class="lav-c" href="%s"><div class="lav-cimg">%s</div><span class="lav-k">%s</span><h4>%s</h4>%s'
            '<div class="lav-by">%s</div></a>') % (_href(a, slugs), _img(a, imgs), _eb(a),
                                                   esc(a.get("headline")), stand, _by(a))


def _tall(a, slugs, imgs):
    return ('<a class="lav-t8" href="%s"><div class="lav-t8img">%s</div><span class="lav-k">%s</span><h4>%s</h4></a>'
            % (_href(a, slugs), _img(a, imgs), _eb(a), esc(a.get("headline"))))


def _fest(a, slugs, imgs):
    return ('<a class="lav-fest" href="%s"><div class="lav-festimg">%s</div><div class="lav-festtx">'
            '<span class="lav-chip" style="background:#E0643A">Festival</span><h4>%s</h4>'
            '<div class="lav-by">%s</div></div></a>'
            % (_href(a, slugs), _img(a, imgs), esc(a.get("headline")), esc(a.get("filed") or "")))


def _num(a, i, c, slugs):
    return ('<a class="lav-num" data-genre="%s" href="%s"><span class="lav-no" style="color:%s">%s%d</span><div>'
            '<span class="lav-k" style="color:%s">%s</span><h4>%s</h4></div></a>'
            % (esc(_genre(a)[0]), _href(a, slugs), c, "0" if i < 9 else "", i + 1, c, esc(_genre(a)[0]), esc(a.get("headline"))))


def _mini(a, slugs, imgs):
    return ('<a class="lav-m" href="%s"><div class="lav-mi">%s</div><div><span class="lav-k">%s</span><h4>%s</h4>'
            '<div class="lav-by">%s</div></div></a>'
            % (_href(a, slugs), _img(a, imgs), _eb(a), esc(a.get("headline")), esc(a.get("filed") or "")))


def _lookbook():
    figs = "".join(
        '<figure class="lav-lk"><div class="lav-lkimg"><img src="/img/fashion-look-%s.jpg" alt="%s" loading="lazy">'
        '</div><figcaption>%s</figcaption></figure>' % (n, esc(cap), esc(cap)) for n, cap in LOOKBOOK)
    return ('<section class="lav-sec"><div class="lav-hd"><span class="lav-bar"></span>'
            '<h2 class="lav-t">The look: Carnival and Caribbean fashion</h2>'
            '<p class="lav-sub">Costume, runway and the street, from the Ledger lookbook.</p></div>'
            '<div class="lav-look">%s</div></section>' % figs)


def _artwall():
    tiles = "".join(
        '<article class="lav-aw"><div class="lav-awimg" style="background:%s"><span class="lav-awtag">Artwork coming'
        '</span></div><div class="lav-awtx"><span class="lav-chip" style="background:#0B2545">%s</span>'
        '<h4>%s</h4></div></article>' % (ART_GRADIENTS[i], esc(isl), esc(name))
        for i, (name, isl) in enumerate(ARTISTS))
    return ('<section class="lav-sec" id="laArtWall"><div class="lav-hd"><span class="lav-bar"></span>'
            '<h2 class="lav-t">The Caribbean art wall</h2><p class="lav-sub">Ten artists from across the region, from '
            'Jamaica and Haiti to Cuba, Trinidad and Tobago, the Dominican Republic, Puerto Rico and Nevis. Their work '
            'and profiles are coming to the Ledger, one wall at a time.</p></div>'
            '<div class="lav-art">%s</div></section>' % tiles)


def body(records, slugs, imgs):
    """The Life & Arts landing body. records: Lifestyle and Life & Arts stories, newest first."""
    used = set()
    allr = [a for a in records if a.get("headline")]

    def take(n, keep=None):
        out = []
        for a in allr:
            if len(out) >= n:
                break
            if a.get("id") in used:
                continue
            if keep is None or keep(a):
                out.append(a)
                used.add(a.get("id"))
        return out

    def hit(a, rx):
        return bool(rx.search(a.get("headline") or ""))

    html = []

    # 1. Carnival and the festival circuit
    fest_rx = re.compile(r"festival|carnival|regatta|fete|sumfest", re.I)
    fest = take(4, lambda a: a.get("sub") in ("Festivals", "Regattas") or hit(a, fest_rx))
    html.append('<section class="lav-sec"><div class="lav-carn">%s%s</div></section>' % (
        _head("Carnival and the festival circuit",
              "Mas, regattas, reggae, jazz and the weekends that sell the region to the world.", dark=True),
        ('<div class="lav-festrow">%s</div>' % "".join(_fest(a, slugs, imgs) for a in fest)) if fest else
        _open("festival", "The festival circuit desk files its first season stories here.")))

    # 2. The sound of the region
    music_rx = re.compile(r"soca|calypso|kassav|zouk|bouyon|reggae|steel ?pan|lyric|sparrow", re.I)
    music = take(7, lambda a: a.get("sub") in ("Music", "Music Exports") or hit(a, music_rx))
    music.sort(key=lambda a: _genre(a)[0] == "Music")
    counts = {}
    for a in music[:6]:
        counts[_genre(a)[0]] = counts.get(_genre(a)[0], 0) + 1
    chips = ('<button type="button" class="lav-gchip all on" data-lah-genre="all" aria-pressed="true">All &middot; %d</button>'
             % min(len(music), 6)) + "".join(
        ('<button type="button" class="lav-gchip" style="background:%s" data-lah-genre="%s" aria-pressed="false">%s &middot; %d</button>'
         % (c, esc(k), esc(k), counts[k]))
        for k, c, _rx in GENRES if counts.get(k))
    if len(music) >= 2:
        k0, c0 = _genre(music[0])
        lead = ('<a class="lav-ov" href="%s"><div class="lav-ovimg">%s</div><div class="lav-ovtx">%s'
                '<span class="lav-k">%s</span><h3>%s</h3>%s</div></a>') % (
            _href(music[0], slugs), _img(music[0], imgs), _chip(k0, c0), _eb(music[0]),
            esc(music[0].get("headline")),
            ('<p>%s</p>' % esc(music[0].get("stand"))) if music[0].get("stand") else "")
        lead = lead.replace('<a class="lav-ov" href=', '<a class="lav-ov" data-genre="%s" href=' % esc(k0), 1)
        nums = "".join(_num(a, i, _genre(a)[1], slugs) for i, a in enumerate(music[1:6]))
        music_body = '<div class="lav-musicgrid"><div>%s</div><div>%s</div></div>' % (lead, nums)
    else:
        music_body = _open("sound", "The soca, calypso, zouk, bouyon and lyrics desks are filing their first stories here.")
    html.append('<section class="lav-sec"><div class="lav-dark">%s<div class="lav-genres">%s</div>%s</div></section>' % (
        _head("The sound of the region",
              "Soca, calypso, zouk, bouyon and the lyrics that move the Caribbean from the road to the dance floor.",
              dark=True), chips, music_body))

    # 3. Style, fashion and screen
    style_rx = re.compile(r"fashion|style|design|costume|painter|artist", re.I)
    style = take(4, lambda a: a.get("sub") in ("Fashion", "Film", "Visual Art") or hit(a, style_rx))
    if style:
        html.append('<section class="lav-sec">%s<div class="lav-style"><div>%s</div><div>%s</div></div></section>' % (
            _head("Style, fashion and screen", "The Caribbean dresses, paints and films itself, and the region is "
                  "starting to bank it."),
            ('<a class="lav-ov" href="%s"><div class="lav-ovimg">%s</div><div class="lav-ovtx"><span class="lav-k">%s'
             '</span><h3>%s</h3>%s</div></a>') % (
                _href(style[0], slugs), _img(style[0], imgs), _eb(style[0]), esc(style[0].get("headline")),
                ('<p>%s</p>' % esc(style[0].get("stand"))) if style[0].get("stand") else ""),
            "".join(_side(a, slugs) for a in style[1:4])))
    else:
        html.append('<section class="lav-sec">%s%s</section>' % (
            _head("Style and fashion"), _open("style", "Caribbean fashion and costume stories land here first.")))

    # 4. Lookbook and the art wall
    html.append(_lookbook())
    html.append(_artwall())

    # 5. Beach, island and the trip worth taking
    trips = take(8, lambda a: a.get("sub") in ("Travel", "Island Hopping", "Waterfalls", "Beach Restaurants", "Regattas"))
    if trips:
        html.append('<section class="lav-sec">%s<div class="lav-rail">%s</div></section>' % (
            _head("Beach, island and the trip worth taking",
                  "Where everyone wants to travel, and the routes, springs and sailing that make the Caribbean worth the flight."),
            "".join(_tall(a, slugs, imgs) for a in trips)))

    # 6. Taste of the Caribbean
    food = take(3, lambda a: a.get("sub") in ("Cuisine", "Street Food", "Rum & Provenance", "Food Economy"))
    if food:
        html.append('<section class="lav-sec">%s<div class="lav-grid3">%s</div></section>' % (
            _head("Taste of the Caribbean", "Roti, jerk, doubles, sorrel and the rum that tastes of home."),
            "".join(_card(a, slugs, imgs) for a in food)))

    # 7. The lime
    lime = take(3, lambda a: a.get("sub") in ("The Lime", "Rum Shops", "Cookouts", "Market Day"))
    if lime:
        html.append('<section class="lav-sec">%s<div class="lav-lime">%s</div></section>' % (
            _head("The lime, the rum shop and the cookout", "Caribbean social life, told as culture."),
            "".join(_card(a, slugs, imgs) for a in lime)))

    # 8. Desk list
    rest = take(8)
    if rest:
        html.append('<section class="lav-sec">%s<div class="lav-mini">%s</div></section>' % (
            _head("More from the desk", "Everything else filed across Life and Arts."),
            "".join(_mini(a, slugs, imgs) for a in rest)))

    return '<div class="lav-page">%s</div>' % "".join(html)

# ---------------------------------------------------------------------------
# Sub-pillars, in the order FT shows them under its pillar name. Each one is a page at /la/<slug>/index.html and
# collects the stories filed with one of its sub tags. A pillar with no stories yet opens with a "desk opening" note.
SUB_PAGES = [
    {"slug": "arts", "label": "Arts", "title": "Arts",
     "deck": "Music, Carnival and festivals, visual art and film from across the Caribbean.",
     "subs": {"Music", "Music Exports", "Festivals", "Regattas", "Visual Art", "Film"},
     "opening": "The Arts desk files its first stories here: soca, calypso, the carnival stages and the artists on the wall."},
    {"slug": "books", "label": "Books", "title": "Books",
     "deck": "Reviews and the Caribbean writers the region is reading.",
     "subs": {"Books", "Literature"},
     "opening": "The Books desk is opening. Reviews and Caribbean writers land here first."},
    {"slug": "food-drink", "label": "Food & Drink", "title": "Food & Drink",
     "deck": "Cuisine, street food, rum, the market and the cookout.",
     "subs": {"Cuisine", "Street Food", "Rum & Provenance", "Food Economy", "Rum Shops", "Cookouts", "Market Day"},
     "opening": "The Food & Drink desk files its first stories here: the kitchen, the street and the rum."},
    {"slug": "style", "label": "Style", "title": "Style",
     "deck": "Fashion, designers and the look the Caribbean gave the world.",
     "subs": {"Fashion"},
     "opening": "The Style desk is opening. Designers and the lookbook land here first."},
    {"slug": "travel", "label": "Travel", "title": "Travel",
     "deck": "Islands to visit, beaches, falls and the crossings between them.",
     "subs": {"Travel", "Island Hopping", "Waterfalls", "Beach Restaurants"},
     "opening": "The Travel desk is opening. Beaches, falls and island routes land here first."},
]


def nav_items():
    """The sub-pillar bar: (label, href, kind). kind is 'page', 'lock' (Ledger Magazine, coming soon) or 'link'."""
    items = [("Life & Arts", "/la/index.html", "page", "life")]
    items += [(p["label"], "/la/%s/index.html" % p["slug"], "page", p["slug"]) for p in SUB_PAGES[:1]]
    items += [("Books", "/la/books/index.html", "page", "books"),
              ("Food & Drink", "/la/food-drink/index.html", "page", "food-drink")]
    items += [("Ledger Magazine", "#", "lock", "magazine")]
    items += [("Style", "/la/style/index.html", "page", "style"), ("Puzzles", "/#puzzles", "link", "puzzles"),
              ("Travel", "/la/travel/index.html", "page", "travel")]
    return items


def nav_links_html(active):
    """The sub-pillar links. They sit in the header row, to the right of the seal and wordmark."""
    out = []
    for label, href, kind, key in nav_items():
        on = " on" if key == active else ""
        if kind == "lock":
            out.append('<button type="button" class="lah-sublock" data-lah-lock="%s">%s</button>' % (esc(label), esc(label)))
        else:
            out.append('<a class="%s" href="%s">%s</a>' % (on.strip(), esc(href), esc(label)))
    return ('<nav class="lah-hdr-nav" aria-label="Life &amp; Arts sections"><div class="lah-navin">%s</div></nav>'
            % "".join(out))


def modal_html():
    """The Coming soon window that the locked Ledger Magazine button opens."""
    return ('<div class="lah-coming" id="lahComing" role="dialog" aria-modal="true" aria-labelledby="lahComingT">'
            '<div class="lah-coming-box"><p class="lah-coming-k" id="lahComingK">Ledger Magazine</p>'
            '<h2 id="lahComingT">Coming soon</h2>'
            '<p id="lahComingP">The Ledger Magazine is on its way. Watch this space.</p>'
            '<button type="button" class="lah-coming-x" id="lahComingX">Close</button></div></div>')


LOCK_JS = """<script>(function(){var m=document.getElementById('lahComing');if(!m)return;
function shut(){m.classList.remove('on');}
document.querySelectorAll('[data-lah-lock]').forEach(function(b){b.addEventListener('click',function(){var n=b.getAttribute('data-lah-lock')||'This section';var k=document.getElementById('lahComingK'),pp=document.getElementById('lahComingP');if(k)k.textContent=n;if(pp)pp.textContent=n+' is on its way. Watch this space.';m.classList.add('on');var x=document.getElementById('lahComingX');if(x)x.focus();});});
var x=document.getElementById('lahComingX');if(x)x.addEventListener('click',shut);
m.addEventListener('click',function(e){if(e.target===m)shut();});
document.addEventListener('keydown',function(e){if(e.key==='Escape')shut();});})();</script>"""


def subpage_body(page, records, slugs, imgs):
    """One sub-pillar page: the lead story, the rest of the stories as cards, and the pillar's own extra."""
    picked = [a for a in records if a.get("headline") and (a.get("sub") in page["subs"])]
    html = []
    if not picked:
        html.append('<section class="lav-sec">%s</section>' % _open(page["label"], page["opening"]))
    else:
        lead = picked[0]
        k, c = _genre(lead)
        html.append('<section class="lav-sec"><a class="lav-ov" href="%s"><div class="lav-ovimg">%s</div>'
                    '<div class="lav-ovtx">%s<span class="lav-k">%s</span><h3>%s</h3>%s</div></a></section>' % (
                        _href(lead, slugs), _img(lead, imgs), _chip(page["label"], c), _eb(lead),
                        esc(lead.get("headline")), ('<p>%s</p>' % esc(lead.get("stand"))) if lead.get("stand") else ""))
        rest = picked[1:]
        if rest:
            html.append('<section class="lav-sec">%s<div class="lav-grid3">%s</div></section>' % (
                _head("More in %s" % page["label"], "Every story filed in this section, newest first."),
                "".join(_card(a, slugs, imgs) for a in rest)))
    if page["slug"] == "arts":
        html.append(_artwall())
    if page["slug"] == "style":
        html.append(_lookbook())
    return '<div class="lav-page">%s</div>' % "".join(html)

# ---------------------------------------------------------------------------
# Top bar, as on the home page: Sections menu on the left, the seal and wordmark in the centre, Subscribe on the right.
# The Sections menu opens a side panel with the site's sections.
DRAWER = [("Home", "/#home"), ("Latest", "/#latest"), ("Business", "/#business"), ("News", "/#news"),
          ("Markets", "/#markets"), ("Economy", "/#economy"), ("Companies", "/#companies"),
          ("Politics", "/#politics"), ("Opinion", "/#opinion"), ("Global", "/#global"), ("Sport", "/#sport"),
          ("Climate", "/#climate"), ("Africa", "/#africa"), ("Life & Arts", "/la/index.html"),
          ("Islands", "/#islands"), ("Weather", "/#weather"), ("Subscribe", "/#subscribe"), ("About", "/#about")]


def topbar_html(seal_raw, nav_html=""):
    """Header row, as on the home page: Sections menu, seal and wordmark on the left, the sub-pillar links next to them,
    Subscribe on the right. seal_raw is the compact seal SVG as stored in assets (class="seal")."""
    seal = seal_raw.replace('class="seal"', 'class="tcl-seal" style="width:40px;height:40px;flex:0 0 auto" focusable="false"', 1)
    links = "".join('<a href="%s">%s</a>' % (esc(h), esc(l)) for l, h in DRAWER)
    return ('<header class="lah-hdr"><div class="lah-hdr-in">'
            '<div class="lah-hdr-l"><button type="button" class="lah-menu" data-lah-menu aria-controls="lahDrawer" '
            'aria-expanded="false" aria-label="All sections"><span class="lah-bars"><i></i><i></i><i></i></span>'
            '<span class="lah-menu-lbl">Sections</span></button><span class="lah-div" aria-hidden="true"></span>'
            '<a class="lah-mast" href="/">%s<span class="lah-mast-t">The Caribbean <b>Ledger</b></span></a></div>'
            '%s'
            '</div></header>'
            '<div class="lah-drawer" id="lahDrawer" aria-hidden="true"><div class="lah-dpanel" role="dialog" '
            'aria-label="All sections"><div class="lah-dhead"><span>Sections</span>'
            '<button type="button" class="lah-dx" data-lah-close aria-label="Close">&times;</button></div>'
            '<a class="lah-subscribe lah-dsub" href="/#subscribe">Subscribe</a>'
            '<nav class="lah-dlist">%s</nav></div></div>') % (seal, nav_html, links)


MENU_JS = """<script>(function(){var b=document.querySelector('[data-lah-menu]'),d=document.getElementById('lahDrawer');if(!b||!d)return;
function open(){d.classList.add('on');d.setAttribute('aria-hidden','false');b.setAttribute('aria-expanded','true');var x=d.querySelector('[data-lah-close]');if(x)x.focus();}
function shut(){d.classList.remove('on');d.setAttribute('aria-hidden','true');b.setAttribute('aria-expanded','false');}
b.addEventListener('click',open);
d.querySelectorAll('[data-lah-close]').forEach(function(x){x.addEventListener('click',shut);});
d.addEventListener('click',function(e){if(e.target===d)shut();});
d.querySelectorAll('.lah-dlist a').forEach(function(a){a.addEventListener('click',shut);});
document.addEventListener('keydown',function(e){if(e.key==='Escape')shut();});})();</script>"""

HEADER_CSS = """
.lah-hdr{background:#FBF6E9;border-bottom:1px solid #E6DCC6;position:relative;z-index:30}
.lah-hdr-in{max-width:1280px;margin:0 auto;padding:0 24px;height:72px;display:flex;align-items:center;gap:22px}
.lah-hdr-l{display:flex;align-items:center;gap:18px;flex:0 0 auto}
.lah-menu{display:inline-flex;align-items:center;gap:12px;background:none;border:0;padding:8px 0;cursor:pointer;font-family:'Inter',system-ui,sans-serif;font-size:15px;font-weight:600;color:#1b1a17}
.lah-menu-lbl{display:none}
.lah-bars{display:inline-flex;flex-direction:column;gap:5px;width:24px}
.lah-bars i{display:block;height:2px;background:#1b1a17}
.lah-div{display:block;width:1px;height:34px;background:#cfc3a6}
.lah-mast{display:inline-flex;align-items:center;gap:12px;text-decoration:none;color:#1b1a17;font-family:'Fraunces',Georgia,serif;font-size:22px;font-weight:600;white-space:nowrap}
.lah-mast-t b{color:#0B2545;font-weight:800}
.lah-hdr-nav{flex:1 1 auto;min-width:0;align-self:stretch;display:flex;justify-content:flex-start;padding-left:14px}
.lah-subscribe{display:inline-block;background:#1b1a17;color:#FBF6E9;font-family:'Inter',system-ui,sans-serif;font-weight:700;font-size:14px;padding:11px 20px;border-radius:2px;text-decoration:none}
.lah-subscribe:hover{background:#0F83A6}
.lah-drawer{position:fixed;inset:0;background:rgba(11,37,69,.55);display:none;z-index:70}
.lah-drawer.on{display:block}
.lah-dpanel{background:#FBF6E9;width:min(360px,88vw);height:100%;padding:22px 26px;overflow-y:auto;box-shadow:4px 0 24px rgba(0,0,0,.2)}
.lah-dhead{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;font-family:'JetBrains Mono',ui-monospace,monospace;font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#4a463d}
.lah-dx{background:none;border:0;font-size:32px;line-height:1;color:#1b1a17;cursor:pointer;padding:0 4px}
.lah-dlist{display:flex;flex-direction:column}
.lah-dlist a{font-family:'Fraunces',Georgia,serif;font-size:22px;color:#1b1a17;text-decoration:none;padding:12px 0;border-bottom:1px solid #E6DCC6}
.lah-dlist a:hover{color:#0F83A6}
.lah-dsub{display:block;text-align:center;margin:0 0 18px;padding:13px 20px}
@media (max-width:1240px){
  .lah-mast{font-size:20px}
  .lah-navin{gap:16px}
  .lah-navin a,.lah-sublock{font-size:13.5px}
}
@media (max-width:1000px){
  .lah-hdr-in{flex-wrap:wrap;height:auto;padding:0 16px;gap:0;row-gap:0}
  .lah-hdr-l{height:64px}
  .lah-hdr-nav{order:3;flex:0 0 100%;justify-content:flex-start;padding-left:0;border-top:1px solid #E6DCC6;height:50px}
  .lah-navin{height:50px;gap:18px}
}
@media (max-width:600px){
  .lah-hdr-l{gap:12px}
  .lah-mast{font-size:16px;gap:8px;overflow:hidden}
  .lah-mast .tcl-seal{width:30px!important;height:30px!important}
  .lah-mast-t{overflow:hidden;text-overflow:ellipsis}
  .lah-navin{gap:16px}
}
"""

CSS = CSS + HEADER_CSS

PTITLE_CSS = """
.lah-ptitle{max-width:1280px;margin:0 auto;padding:34px 24px 0}
.lah-ptitle-row{display:flex;justify-content:space-between;align-items:flex-end;gap:24px}
.lah-ptitle-row .lah-subscribe{flex:0 0 auto;margin-bottom:8px}
.lah-ptitle + .lah-wrap{padding-top:22px}
.lah-ptitle + .lah-wrap .lav-sec:first-child{margin-top:0}
.lah-ptitle-k{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#E0643A;margin:0 0 8px}
.lah-ptitle h1{font-family:'Fraunces',Georgia,serif;font-size:48px;line-height:1.05;font-weight:600;margin:0 0 10px;color:#1b1a17}
.lah-ptitle-d{font-family:'Inter',system-ui,sans-serif;font-size:17px;line-height:1.5;color:#4a463d;margin:0;max-width:720px}
@media (max-width:700px){.lah-ptitle{padding:26px 16px 0}.lah-ptitle h1{font-size:36px}.lah-ptitle-row{flex-direction:column;align-items:flex-start}}
"""
CSS = CSS + PTITLE_CSS

FEATURE_CSS = """
.lah-feat{max-width:1200px;margin:0 auto;padding:34px 24px 8px}
.lah-feat-h{margin:0 0 18px}
.lah-feat-k,.lah-fc-k{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#E0643A;margin:0 0 6px}
.lah-feat-h h2{font-family:'Fraunces',Georgia,serif;font-size:30px;font-weight:600;margin:0;color:#1b1a17}
.lah-feat-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.lah-fc{display:flex;flex-direction:column;align-items:flex-start;text-align:left;background:#fff;border:1px solid #E6DCC6;border-top:5px solid #0F83A6;border-radius:4px;padding:22px 24px;margin:0;font-family:'Inter',system-ui,sans-serif;color:#1b1a17;width:100%;box-sizing:border-box}
.lah-fc h3{font-family:'Fraunces',Georgia,serif;font-size:24px;font-weight:600;margin:2px 0 8px;color:#1b1a17}
.lah-fc p{font-size:15px;line-height:1.5;color:#4a463d;margin:0 0 16px}
.lah-fc-tag{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#FBF6E9;background:#0B2545;padding:6px 10px;border-radius:2px}
.lah-fc-tag.lock{background:#6b6558}
.lah-fc-lock{cursor:pointer;font:inherit}
.lah-fc .lah-fc-k{font-size:11px;color:#E0643A;margin:0 0 6px}
.lah-fc-lock:hover{border-top-color:#E0643A}
@media (max-width:700px){.lah-feat-grid{grid-template-columns:1fr}.lah-feat-h h2{font-size:26px}}
"""

LOCK_JS = LOCK_JS + MENU_JS
GENRE_JS = """<script>(function(){var chips=document.querySelectorAll('[data-lah-genre]');if(!chips.length)return;
function pick(k){chips.forEach(function(c){var on=c.getAttribute('data-lah-genre')===k;c.classList.toggle('on',on);c.setAttribute('aria-pressed',on?'true':'false');});
document.querySelectorAll('[data-genre]').forEach(function(e){var show=(k==='all')||e.getAttribute('data-genre')===k;e.style.display=show?'':'none';});
var n=1;document.querySelectorAll('.lav-num').forEach(function(e){if(e.style.display==='none')return;var no=e.querySelector('.lav-no');if(no)no.textContent=(n<10?'0':'')+n;n++;});}
chips.forEach(function(c){c.addEventListener('click',function(){pick(c.getAttribute('data-lah-genre'));});});})();</script>"""
LOCK_JS = LOCK_JS + GENRE_JS

# ---------------------------------------------------------------------------
# Features band: shown under the sub-pillar bar on the Life & Arts landing and on every sub-pillar page.
# In the Chair premieres 15 January 2027. The Ledger Podcast is locked and opens a "Coming soon" window.
ITC_TEXT = ("The long conversation. One guest, one hour, on the record. Twelve episodes a year, one every month, "
            "with the leaders shaping the region, across finance, sport, policy and more.")
POD_TEXT = "The Ledger's audio conversations with the people behind the stories."


CSS = CSS + FEATURE_CSS

GENRE_CSS = """
button.lav-gchip{border:0;cursor:pointer;line-height:1.2}
.lav-gchip.all{background:transparent!important;border:1px solid #FBF6E9;color:#FBF6E9}
.lav-gchip.on{box-shadow:0 0 0 2px #0B2545,0 0 0 4px #FBF6E9}
.lav-gchip:hover{filter:brightness(1.08)}
"""
CSS = CSS + GENRE_CSS
