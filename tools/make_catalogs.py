#!/usr/bin/env python3
"""Делает страницы разделов каталога (catalog-*.html) из index.html. Запуск из корня:  python3 tools/make_catalogs.py"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CATS = [
 ("catalog-interer.html", 0, "Интерьер и отделка", "Краски, клеи, шпатлёвки, грунтовки, лаки, герметики, обои и другие материалы для внутренней отделки."),
 ("catalog-instrumenty.html", 1, "Инструменты", "Малярный, штукатурный и электроинструмент, измерительные приборы, пистолеты для ремонта."),
 ("catalog-stroymaterialy.html", 2, "Стройматериалы", "Сухие строительные смеси, гидроизоляция, изоляционные, кровельные и листовые материалы."),
 ("catalog-krepezh.html", 3, "Крепёж", "Анкеры, монтажные ленты, канаты и шнуры."),
 ("catalog-dom-i-sad.html", 4, "Всё для дома и сада", "Товары для бани и сауны, оборудование для уборки и клининга."),
 ("catalog-inzhenernye.html", 5, "Инженерные системы", "Материалы для водоснабжения и водоотведения."),
]
src = open("index.html", encoding="utf-8").read()
# страница «Весь каталог»
CATS.append(("catalog.html", None, "Каталог товаров", "Весь каталог StroyPrice: сухие смеси, краски, лаки, инструмент, крепёж."))
for fn, n, name, desc in CATS:
    s = re.sub(r'<html lang="ru"[^>]*>', '<html lang="ru"' + (f' data-cat="{n}"' if n is not None else '') + '>', src, count=1)
    s = re.sub(r"<title>.*?</title>", f"<title>{name} — каталог StroyPrice, Алматы</title>", s, 1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc} Цены в тенге, доставка по Алматы и области.">', s, 1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://stroyprice.kz/{fn}">', s, 1)
    s = s.replace('content="https://stroyprice.kz/">', f'content="https://stroyprice.kz/{fn}">')
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{name} — StroyPrice">', s, 1)
    s = re.sub(r'<h1 class="vh">.*?</h1>', f'<h1 class="cath">{name if n is not None else "Весь каталог"}</h1>', s, 1)
    s = s.replace('href="#" id="logo"', 'href="index.html" id="logo"', 1)
    s = s.replace("<body>", '<body class="catpage">', 1)
    open(fn, "w", encoding="utf-8").write(s)
print("разделов:", len(CATS))
