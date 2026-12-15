#!/usr/bin/env python3
"""Собирает страницы товаров p/<номер>/index.html, sitemap.xml и robots.txt из data/.

Запуск из корня сайта:  python3 tools/build.py
Номер товара = его позиция в data/products.json, поэтому новые товары дописывайте
в КОНЕЦ списка, иначе адреса страниц сдвинутся.
"""
import json, os, re, html, shutil, datetime

SITE = "https://stroyprice.kz"
PHONE_TEL = "+77717210090"
PHONE_TXT = "+7 771 721 00 90"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

D = json.load(open("data/products.json", encoding="utf-8"))
cats, brands, items = D["cats"], D.get("brands", []), D["items"]
desc = {}
for f in os.listdir("data/d"):
    if f.endswith(".json"):
        desc.update(json.load(open("data/d/" + f, encoding="utf-8")))

e = lambda s: html.escape(str(s), quote=True)
fmt = lambda n: f"{n:,}".replace(",", " ")

LOGO = '<svg width="40" height="40" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="10" fill="#c4472f"/><g stroke="#fff" stroke-width="2" fill="none"><path d="M0 16h64M0 32h64M0 48h64M21 0v16M43 16v16M21 32v16M43 48v16"/></g><text x="32" y="42" text-anchor="middle" font-size="26" font-weight="800" fill="#fff" stroke="#c4472f" stroke-width="5" paint-order="stroke" font-family="Inter,system-ui,sans-serif">SP</text></svg>'

def words(n):
    return " ".join(n.lower().split()[:2])

# для блока «Похожие товары»
by_cat = {}
for i, it in enumerate(items):
    by_cat.setdefault(it[0], []).append(i)

def similar(i):
    it = items[i]
    w = words(it[1])
    out = []
    for k in by_cat[it[0]]:
        if k != i and items[k][1].lower().startswith(w):
            out.append(k)
            if len(out) == 6:
                break
    return out

shutil.rmtree("p", ignore_errors=True)
shutil.rmtree("v2/p", ignore_errors=True)
for VAR in (1,):
  PDIR = "p" if VAR == 1 else "v2/p"
  A = "../../" if VAR == 1 else "../../../"   # путь до общих файлов (стили, картинки)
  HTML_ATTR = "" if VAR == 1 else ' data-var="2"'
  for i, it in enumerate(items):
      cat, name, price, img, br = it[:5]
      d = desc.get(str(i), {})
      props = d.get("p", [])
      text = d.get("d", "")
      brand = brands[br - 1] if br else ""
      title = f"{name} — купить в Алматы | StroyPrice"
      if len(title) > 90:
          title = f"{name[:70]}… — StroyPrice"
      meta = (text[:150] + "…") if len(text) > 150 else text
      if not meta:
          meta = f"{name}. Цена {fmt(price) + ' ₸' if price else 'по запросу'}. Доставка по Алматы и области, заказ по телефону {PHONE_TXT}."
      url = f"{SITE}/p/{i}/"
      imgsrc = f"{A}img/p/{img}" if img else ""
      imgabs = f"{SITE}/img/p/{img}" if img else ""
      ld = {"@context": "https://schema.org", "@type": "Product", "name": name,
            "description": text or name, "category": cats[cat]}
      if img: ld["image"] = imgabs
      if brand: ld["brand"] = {"@type": "Brand", "name": brand}
      if price: ld["offers"] = {"@type": "Offer", "price": price, "priceCurrency": "KZT", "url": url}
      sim = similar(i)
      rows = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in props)
      wa = f"https://wa.me/{PHONE_TEL[1:]}?text=" + __import__("urllib.parse").parse.quote(f"Здравствуйте! Интересует: {name}")
      page = f'''<!doctype html>
  <html lang="ru"{HTML_ATTR}>
  <head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(meta)}">
  {'<link rel="canonical" href="' + url + '">' if VAR == 1 else '<meta name="robots" content="noindex">'}
  <meta property="og:type" content="product">
  <meta property="og:title" content="{e(name)}">
  <meta property="og:description" content="{e(meta)}">
  <meta property="og:url" content="{url}">
  {f'<meta property="og:image" content="{imgabs}">' if img else ''}
  <link rel="icon" href="{A}favicon.ico" sizes="48x48">
  <link rel="icon" href="{A}favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{A}apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <meta name="theme-color" content="#c4472f">
  <link rel="stylesheet" href="{A}style.css">
  <script src="{A}theme.js"></script>
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  </head>
  <body>
  <div class="bgfix" aria-hidden="true"><i></i><i></i></div>
  <div class="demo"><div class="wrap sub"><span>Доставка по Алматы и области · ежедневно 9:00–18:00</span></div></div>
  <header class="top"><div class="wrap bar">
  <a class="logo" href="../../index.html">{LOGO}<span class="lt">Stroy<em>Price</em><small>сухие смеси, краски, лаки</small></span></a>
  <span style="flex:1"></span>
  <span class="tcol"><a class="tel" href="tel:+77717210090">+7 771 721 00 90</a><a class="mail" href="mailto:bekalgroup@mail.ru">bekalgroup@mail.ru</a></span>
  <a class="cartb" href="../../index.html#cart">Корзина<i id="cc">0</i></a>
  </div></header>
  <main class="wrap"><div class="page">
  <nav class="crumbs"><a href="../../index.html">Каталог</a> / <span>{e(cats[cat])}</span></nav>
  <article class="prod">
  <div class="prod-img">{f'<img src="{imgsrc}" alt="{e(name)}">' if img else ''}</div>
  <div class="prod-info">
  <h1>{e(name)}</h1>
  <div class="price big">{f'<b>{fmt(price)} ₸</b><small>за шт.</small>' if price else '<b>Уточнить цену</b>'}</div>
  <dl class="mini">{f'<dt>Бренд</dt><dd>{e(brand)}</dd>' if brand else ''}{f'<dt>Артикул</dt><dd>{e(d["a"])}</dd>' if d.get("a") else ''}<dt>Раздел</dt><dd>{e(cats[cat])}</dd></dl>
  <div class="mact"><button class="btn add" id="add" data-i="{i}" data-n="{e(name)}">В корзину</button><button class="btn ghost" data-fav="{i}">♡ В избранное</button><button class="btn ghost" data-cmp="{i}">⇄ Сравнить</button><a class="btn ghost" target="_blank" rel="noopener" href="{wa}">Спросить в WhatsApp</a><a class="btn ghost" target="_blank" rel="noopener" href="https://t.me/stroyprice_kz_bot">Написать в Telegram</a></div>
  <p class="meta">Цена и наличие уточняются при подтверждении заказа.</p>
  </div>
  </article>
  {f'<section><h2>Описание</h2><p>{e(text)}</p></section>' if text else ''}
  {f'<section><h2>Характеристики</h2><table class="props">{rows}</table></section>' if rows else ''}
  {('<section><h2>Похожие товары</h2><ul class="sim2">' + ''.join(f'<li><a href="../{k}/">{e(items[k][1])}</a></li>' for k in sim) + '</ul></section>') if sim else ''}
  </div></main>
  <footer><div class="wrap foot"><div><b>StroyPrice</b><p>Строительные материалы с доставкой по Алматы и области.</p></div><div><a href="../../index.html">Каталог</a><a href="../../info.html#delivery">Оплата и доставка</a><a href="../../calc.html">Калькулятор расхода</a><a href="../../katalog/">Каталог списком</a><a href="../../podbor/">Подборки</a><a href="../../stati/">Статьи</a><a href="../../wholesale.html">Оптовикам</a><a href="../../privacy.html">Политика конфиденциальности</a></div><div><a href="tel:{PHONE_TEL}">{PHONE_TXT}</a><a href="mailto:bekalgroup@mail.ru">bekalgroup@mail.ru</a><a href="https://wa.me/{PHONE_TEL[1:]}" target="_blank" rel="noopener">WhatsApp</a><span>Ежедневно 9:00–18:00</span></div></div></footer>
  <div class="sticky"><a href="tel:{PHONE_TEL}">Позвонить</a><a href="https://wa.me/{PHONE_TEL[1:]}" target="_blank" rel="noopener">WhatsApp</a></div>
  <div class="toast" id="toast"></div>
  <script src="{A}cart.js"></script>
  <script src="{A}menu.js"></script>
  <script src="{A}analytics.js"></script>
  </body>
  </html>
  '''
      os.makedirs(f"{PDIR}/{i}", exist_ok=True)
      open(f"{PDIR}/{i}/index.html", "w", encoding="utf-8").write(page)

# ---------- Статические страницы каталога списком (для поисковых роботов) ----------
CAT_SLUGS = ["interer", "instrumenty", "stroymaterialy", "krepezh", "dom-i-sad", "inzhenernye"]
PER = 40
shutil.rmtree("katalog", ignore_errors=True)

def page_shell(title, desc, canonical, A, body, extra_head=""):
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
{extra_head}<link rel="icon" href="{A}favicon.ico" sizes="48x48">
<link rel="icon" href="{A}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{A}apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#c4472f">
<link rel="stylesheet" href="{A}style.css">
</head>
<body>
<div class="bgfix" aria-hidden="true"><i></i><i></i></div>
<header class="top"><div class="wrap bar">
<a class="logo" href="{A}index.html">{LOGO}<span class="lt">Stroy<em>Price</em><small>сухие смеси, краски, лаки</small></span></a>
<span style="flex:1"></span>
<span class="tcol"><a class="tel" href="tel:{PHONE_TEL}">{PHONE_TXT}</a><a class="mail" href="mailto:bekalgroup@mail.ru">bekalgroup@mail.ru</a></span>
<a class="cartb" href="{A}catalog.html">Каталог с фильтрами</a>
</div></header>
<main class="wrap"><div class="page">
{body}
</div></main>
<footer><div class="wrap foot"><div><b>StroyPrice</b><p>Строительные материалы с доставкой по Алматы и области.</p></div><div><a href="{A}index.html">Главная</a><a href="{A}catalog.html">Каталог с фильтрами</a><a href="{A}katalog/">Каталог списком</a><a href="{A}podbor/">Подборки</a><a href="{A}stati/">Статьи</a><a href="{A}wholesale.html">Оптовикам</a><a href="{A}privacy.html">Политика конфиденциальности</a></div><div><a href="tel:{PHONE_TEL}">{PHONE_TXT}</a><a href="mailto:bekalgroup@mail.ru">bekalgroup@mail.ru</a><a href="https://wa.me/{PHONE_TEL[1:]}" target="_blank" rel="noopener">WhatsApp</a></div></div></footer>
<script src="{A}menu.js"></script>
</body>
</html>
"""

def pager(slug, n, total, depth_up):
    # ссылки между страницами раздела; depth_up: путь от текущей страницы до папки раздела
    def href(k): return depth_up + ("" if k == 1 else f"{k}/")
    nums = sorted({1, total, n - 2, n - 1, n, n + 1, n + 2})
    nums = [k for k in nums if 1 <= k <= total]
    out, prev = [], 0
    for k in nums:
        if prev and k - prev > 1: out.append('<span>…</span>')
        out.append(f'<span class="cur">{k}</span>' if k == n else f'<a href="{href(k)}">{k}</a>')
        prev = k
    pv = f'<a rel="prev" href="{href(n-1)}">← Назад</a>' if n > 1 else ''
    nx = f'<a rel="next" href="{href(n+1)}">Вперёд →</a>' if n < total else ''
    return f'<nav class="pager" aria-label="Страницы">{pv}{"".join(out)}{nx}</nav>'

def card_html(i, A):
    it = items[i]
    img = f'<img src="{A}img/p/{it[3]}" alt="{e(it[1])}" loading="lazy" width="220" height="165">' if it[3] else ''
    price = f'<b>{fmt(it[2])} ₸</b><small>за шт.</small>' if it[2] else '<b>уточнить цену</b>'
    return (f'<article class="card"><button class="heart" data-fav="{i}" aria-label="В избранное" title="В избранное">\u2661</button><button class="cmpb" data-cmp="{i}" aria-label="Сравнить" title="Сравнить">\u21c4</button><a class="ph" href="{A}p/{i}/" aria-label="{e(it[1])}">{img}</a><div class="body">'
            f'<a class="name" href="{A}p/{i}/">{e(it[1])}</a><div class="price">{price}</div>'
            f'<a class="btn" href="{A}p/{i}/">Подробнее</a></div></article>')

sections = []
for ci, slug in enumerate(CAT_SLUGS):
    ids = by_cat.get(ci, [])
    total = max(1, -(-len(ids) // PER))
    sections.append((ci, slug, len(ids), total))
    for n in range(1, total + 1):
        chunk = ids[(n - 1) * PER: n * PER]
        depth = 2 if n == 1 else 3
        A2 = "../" * depth
        up = "" if n == 1 else "../"
        name = cats[ci]
        a, bnd = (n - 1) * PER + 1, min(n * PER, len(ids))
        canonical = f"{SITE}/katalog/{slug}/" + ("" if n == 1 else f"{n}/")
        ldl = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": (n - 1) * PER + k + 1, "url": f"{SITE}/p/{i}/"} for k, i in enumerate(chunk)]}
        body = (f'<nav class="crumbs"><a href="{A2}index.html">Главная</a> / <a href="{A2}katalog/">Каталог списком</a> / <span>{e(name)}</span></nav>'
                f'<h1>{e(name)}: товары{" — страница " + str(n) if n > 1 else ""}</h1>'
                f'<p class="meta">Позиции {a}–{bnd} из {len(ids)}. Цены в тенге, доставка по Алматы и области. <a href="{A2}catalog-{slug}.html">Открыть раздел с фильтрами и корзиной</a></p>'
                f'<div class="grid">{"".join(card_html(i, A2) for i in chunk)}</div>'
                + pager(slug, n, total, up if n == 1 else "../") .replace('href="', 'href="') )
        # ссылки на страницы раздела считаем от текущей папки
        title = f"{name}: каталог товаров" + (f", страница {n}" if n > 1 else "") + " — StroyPrice, Алматы"
        desc = f"{name} в Алматы: позиции {a}–{bnd} из {len(ids)}. Цены в тенге, доставка по Алматы и области."
        head = ""
        if n > 1: head += f'<link rel="prev" href="{SITE}/katalog/{slug}/' + ("" if n == 2 else f"{n-1}/") + '">\n'
        if n < total: head += f'<link rel="next" href="{SITE}/katalog/{slug}/{n+1}/">\n'
        head += f'<script type="application/ld+json">{json.dumps(ldl, ensure_ascii=False)}</script>\n'
        outdir = f"katalog/{slug}" + ("" if n == 1 else f"/{n}")
        os.makedirs(outdir, exist_ok=True)
        open(f"{outdir}/index.html", "w", encoding="utf-8").write(page_shell(title, desc, canonical, A2, body, head))

# оглавление katalog/
rows = "".join(f'<li><a href="{slug}/">{e(cats[ci])}</a> <span class="meta">({cnt} товаров, {tp} стр.)</span></li>' for ci, slug, cnt, tp in sections)
body = ('<nav class="crumbs"><a href="../index.html">Главная</a> / <span>Каталог списком</span></nav><h1>Каталог по разделам</h1>'
        '<p>Все товары магазина по разделам. Для выбора по бренду и цене и для заказа откройте <a href="../catalog.html">каталог с фильтрами</a>.</p>'
        f'<ul class="sim2">{rows}</ul>')
os.makedirs("katalog", exist_ok=True)
open("katalog/index.html", "w", encoding="utf-8").write(page_shell("Каталог по разделам — StroyPrice, Алматы", "Все разделы каталога StroyPrice: смеси, краски, лаки, инструмент, крепёж.", f"{SITE}/katalog/", "../", body))
LIST_URLS = ["katalog/"] + [f"katalog/{slug}/" + ("" if n == 1 else f"{n}/") for ci, slug, cnt, tp in sections for n in range(1, tp + 1)]


# ---------- Подборки товаров (SEO) и статьи ----------
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "tools"))
import content as _c
shutil.rmtree("podbor", ignore_errors=True)
shutil.rmtree("stati", ignore_errors=True)
TOPIC_LIMIT = 48

def match_items(pattern, exclude, only_priced=True, limit=TOPIC_LIMIT):
    rx = re.compile(pattern, re.I)
    ex = re.compile(exclude, re.I) if exclude else None
    r = [i for i, it in enumerate(items) if it[3] and (it[2] or not only_priced) and rx.search(it[1]) and not (ex and ex.search(it[1]))]
    r.sort(key=lambda i: items[i][2])
    return r[:limit], len(r)

def faq_html(faq):
    return "".join(f"<details class=\"faq\"><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)

topic_links = [(t[0], t[2]) for t in _c.TOPICS]
for slug, h1, short, pat, excl, paras, faq in _c.TOPICS:
    ids, total = match_items(pat, excl)
    A2 = "../../"
    url = f"{SITE}/podbor/{slug}/"
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": k + 1, "url": f"{SITE}/p/{i}/"} for k, i in enumerate(ids)]}]
    others = "".join(f'<a href="{A2}podbor/{s}/">{e(n)}</a>' for s, n in topic_links if s != slug)
    body = (f'<nav class="crumbs"><a href="{A2}index.html">Главная</a> / <a href="{A2}podbor/">Подборки</a> / <span>{e(short)}</span></nav>'
            f'<h1>{e(h1)}</h1>' + "".join(f"<p>{e(p)}</p>" for p in paras) +
            f'<p><a class="btn" style="display:inline-block;width:auto;padding:10px 22px" href="{A2}calc.html">Рассчитать расход</a> '
            f'<a class="btn ghost" style="display:inline-block;width:auto;padding:10px 22px" href="{A2}catalog.html">Весь каталог</a></p>'
            f'<h2>Товары: {e(short.lower())}</h2><p class="meta">Показаны {len(ids)} из {total} позиций от дешёвых к дорогим. Цены в тенге, доставка по Алматы и области.</p>'
            f'<div class="grid">{"".join(card_html(i, A2) for i in ids)}</div>'
            f'<h2>Частые вопросы</h2>{faq_html(faq)}'
            f'<h2>Другие подборки</h2><div class="chips">{others}</div>')
    head = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    title = f"{h1}: цены, купить с доставкой — StroyPrice"
    desc = f"{h1}. {paras[0][:110]} Цены в тенге, доставка по Алматы и области."
    os.makedirs(f"podbor/{slug}", exist_ok=True)
    open(f"podbor/{slug}/index.html", "w", encoding="utf-8").write(page_shell(title, desc, url, A2, body, head))

rows = "".join(f'<li><a href="{s}/">{e(n)}</a></li>' for s, n in topic_links)
body = ('<nav class="crumbs"><a href="../index.html">Главная</a> / <span>Подборки</span></nav><h1>Подборки товаров</h1>'
        '<p>Товары по назначению: штукатурки, шпатлёвки, клей, грунтовки, краски, герметики и другое. Для выбора по бренду и цене откройте <a href="../catalog.html">каталог с фильтрами</a>.</p>'
        f'<ul class="sim2">{rows}</ul>')
os.makedirs("podbor", exist_ok=True)
open("podbor/index.html", "w", encoding="utf-8").write(page_shell("Подборки товаров — StroyPrice, Алматы", "Подборки строительных материалов по назначению: штукатурки, шпатлёвки, клей, грунтовки, краски, герметики.", f"{SITE}/podbor/", "../", body))

ART_DATE = "2026-12-15"
for slug, title, desc, sections_, pat, excl, topic in _c.ARTICLES:
    A2 = "../../"
    ids, total = match_items(pat, excl, limit=6)
    url = f"{SITE}/stati/{slug}/"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
          "datePublished": ART_DATE, "dateModified": ART_DATE, "inLanguage": "ru",
          "author": {"@type": "Organization", "name": "StroyPrice"}, "publisher": {"@type": "Organization", "name": "StroyPrice"},
          "mainEntityOfPage": url}
    secs = "".join(f"<h2>{e(h)}</h2>" + "".join(f"<p>{e(p)}</p>" for p in ps) for h, ps in sections_)
    body = (f'<nav class="crumbs"><a href="{A2}index.html">Главная</a> / <a href="{A2}stati/">Статьи</a> / <span>{e(title)}</span></nav>'
            f'<article><h1>{e(title)}</h1><p class="meta">Обновлено {ART_DATE}. Значения расхода ориентировочные, точные данные смотрите на упаковке.</p>{secs}</article>'
            f'<p><a class="btn" style="display:inline-block;width:auto;padding:10px 22px" href="{A2}calc.html">Рассчитать в калькуляторе</a> '
            f'<a class="btn ghost" style="display:inline-block;width:auto;padding:10px 22px" href="{A2}podbor/{topic}/">Смотреть все товары</a></p>'
            f'<h2>Подходящие товары</h2><div class="grid">{"".join(card_html(i, A2) for i in ids)}</div>')
    head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    os.makedirs(f"stati/{slug}", exist_ok=True)
    open(f"stati/{slug}/index.html", "w", encoding="utf-8").write(page_shell(f"{title} — StroyPrice", desc, url, A2, body, head))
rows = "".join(f'<li><a href="{a[0]}/">{e(a[1])}</a><br><span class="meta">{e(a[2])}</span></li>' for a in _c.ARTICLES)
body = ('<nav class="crumbs"><a href="../index.html">Главная</a> / <span>Статьи</span></nav><h1>Полезные статьи</h1>'
        '<p>Как выбрать материалы и посчитать расход.</p>' f'<ul class="sim2">{rows}</ul>')
os.makedirs("stati", exist_ok=True)
open("stati/index.html", "w", encoding="utf-8").write(page_shell("Полезные статьи — StroyPrice, Алматы", "Статьи о выборе строительных материалов и расчёте расхода.", f"{SITE}/stati/", "../", body))
EXTRA_URLS = ["podbor/"] + [f"podbor/{t[0]}/" for t in _c.TOPICS] + ["stati/"] + [f"stati/{a[0]}/" for a in _c.ARTICLES]


# ---------- Избранное и сравнение ----------
COMMON_JS = """
var $=function(i){return document.getElementById(i)},fmt=function(n){return n.toLocaleString("ru-RU")};
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;")}
function get(k){try{var a=JSON.parse(localStorage.getItem(k)||"[]");return Array.isArray(a)?a:[]}catch(e){return[]}}
function addCart(id){var c={};try{c=JSON.parse(localStorage.getItem("sp_cart")||"{}")}catch(e){}c[id]=(c[id]||0)+1;try{localStorage.setItem("sp_cart",JSON.stringify(c))}catch(e){}}
"""
fav_body = ('<nav class="crumbs"><a href="index.html">Главная</a> / <span>Избранное</span></nav><h1>Избранное</h1>'
            '<p class="meta">Товары, которые вы отметили сердечком. Список хранится в вашем браузере.</p>'
            '<div id="favgrid" class="grid"></div><p id="favempty" hidden>Пока пусто. Нажмите сердечко на карточке товара в <a href="catalog.html">каталоге</a>.</p>')
fav_js = COMMON_JS + """
fetch("data/products.json").then(function(r){return r.json()}).then(function(d){var P=d.items,cats=d.cats;
function draw(){var ids=get("sp_fav").filter(function(i){return P[i]});$("favempty").hidden=ids.length>0;
$("favgrid").innerHTML=ids.map(function(i){var p=P[i],u="p/"+i+"/";return '<article class="card"><button class="heart on" data-fav="'+i+'" aria-label="Убрать из избранного">\u2665</button><button class="cmpb" data-cmp="'+i+'" aria-label="Сравнить">\u21c4</button><a class="ph" href="'+u+'">'+(p[3]?'<img loading="lazy" src="img/p/'+p[3]+'" alt="'+esc(p[1])+'">':'')+'</a><div class="body"><span class="cat">'+esc(cats[p[0]])+'</span><a class="name" href="'+u+'">'+esc(p[1])+'</a><div class="price">'+(p[2]?'<b>'+fmt(p[2])+' \u20b8</b><small>за шт.</small>':'<b>уточнить цену</b>')+'</div><button class="btn addf" data-i="'+i+'">В корзину</button></div></article>'}).join("")}
draw();document.addEventListener("spchange",draw);
document.addEventListener("click",function(e){var b=e.target.closest(".addf");if(!b)return;addCart(+b.dataset.i);b.textContent="Добавлено \u2713";b.classList.add("ok")})})
"""
cmp_body = ('<nav class="crumbs"><a href="index.html">Главная</a> / <span>Сравнение</span></nav><h1>Сравнение товаров</h1>'
            '<p class="meta">До четырёх товаров. Нажмите «⇄» на карточке товара, чтобы добавить его сюда.</p>'
            '<div class="cmpwrap" id="cmpbox"></div><p id="cmpempty" hidden>Пока нечего сравнивать. Выберите товары в <a href="catalog.html">каталоге</a>.</p>')
cmp_js = COMMON_JS + """
var DC={};function getDesc(i){var k=Math.floor(i/200);if(!DC[k])DC[k]=fetch("data/d/"+k+".json").then(function(r){return r.json()}).catch(function(){return{}});return DC[k].then(function(d){return d[i]||{}})}
fetch("data/products.json").then(function(r){return r.json()}).then(function(d){var P=d.items,cats=d.cats,br=d.brands||[];
function draw(){var ids=get("sp_cmp").filter(function(i){return P[i]});$("cmpempty").hidden=ids.length>0;if(!ids.length){$("cmpbox").innerHTML="";return}
Promise.all(ids.map(getDesc)).then(function(ds){var keys=[];ds.forEach(function(x){(x.p||[]).forEach(function(kv){if(kv[0]!=="Марка"&&keys.indexOf(kv[0])<0)keys.push(kv[0])})});
var h='<table class="cmpt"><tr><th></th>'+ids.map(function(i){return '<td><button class="btn ghost" data-cmp="'+i+'">Убрать</button></td>'}).join("")+'</tr>';
h+='<tr><th>Фото</th>'+ids.map(function(i){return '<td>'+(P[i][3]?'<img src="img/p/'+P[i][3]+'" alt="">':'')+'</td>'}).join("")+'</tr>';
h+='<tr><th>Название</th>'+ids.map(function(i){return '<td><a href="p/'+i+'/">'+esc(P[i][1])+'</a></td>'}).join("")+'</tr>';
h+='<tr><th>Цена</th>'+ids.map(function(i){return '<td><b>'+(P[i][2]?fmt(P[i][2])+' \u20b8':'уточнить')+'</b></td>'}).join("")+'</tr>';
h+='<tr><th>Раздел</th>'+ids.map(function(i){return '<td>'+esc(cats[P[i][0]])+'</td>'}).join("")+'</tr>';
h+='<tr><th>Бренд</th>'+ids.map(function(i){var b=P[i][4];return '<td>'+(b?esc(br[b-1]||""):"\u2014")+'</td>'}).join("")+'</tr>';
h+='<tr><th>Артикул</th>'+ds.map(function(x){return '<td>'+(x.a?esc(x.a):"\u2014")+'</td>'}).join("")+'</tr>';
keys.forEach(function(k){h+='<tr><th>'+esc(k)+'</th>'+ds.map(function(x){var v=(x.p||[]).filter(function(kv){return kv[0]===k})[0];return '<td>'+(v?esc(v[1]):"\u2014")+'</td>'}).join("")+'</tr>'});
h+='<tr><th></th>'+ids.map(function(i){return '<td><button class="btn addf" data-i="'+i+'">В корзину</button></td>'}).join("")+'</tr></table>';
$("cmpbox").innerHTML=h})}
draw();document.addEventListener("spchange",draw);
document.addEventListener("click",function(e){var b=e.target.closest(".addf");if(!b)return;addCart(+b.dataset.i);b.textContent="Добавлено \u2713";b.classList.add("ok")})})
"""
for fn, ttl, body_, js_ in (("favorites.html", "Избранное — StroyPrice", fav_body, fav_js), ("compare.html", "Сравнение товаров — StroyPrice", cmp_body, cmp_js)):
    html_ = page_shell(ttl, ttl, f"{SITE}/{fn}", "", body_, '<meta name="robots" content="noindex">\n')
    html_ = html_.replace("</body>", f"<script>{js_}</script>\n</body>")
    open(fn, "w", encoding="utf-8").write(html_)

# sitemap и robots
today = datetime.date.today().isoformat()
urls = LIST_URLS + EXTRA_URLS + ["", "info.html", "calc.html", "wholesale.html", "privacy.html", "catalog.html", "catalog-interer.html", "catalog-instrumenty.html", "catalog-stroymaterialy.html", "catalog-krepezh.html", "catalog-dom-i-sad.html", "catalog-inzhenernye.html"] + [f"p/{i}/" for i in range(len(items))]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
sm += "</urlset>\n"
open("sitemap.xml", "w", encoding="utf-8").write(sm)
open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nDisallow: /config.php\nDisallow: /send.php\n\nSitemap: {SITE}/sitemap.xml\n")
print("страниц товаров:", len(items), "| адресов в sitemap:", len(urls))
