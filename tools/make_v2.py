#!/usr/bin/env python3
"""Делает из корневых страниц (index, info, calc, privacy, wholesale) копии для варианта 2 в папке v2/.
Запуск из корня сайта после любых правок этих страниц:  python3 tools/make_v2.py
Страницы товаров для варианта 2 создаёт tools/build.py.
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.makedirs("v2", exist_ok=True)
for f in ["index.html", "info.html", "calc.html", "privacy.html", "wholesale.html"]:
    s = open(f, encoding="utf-8").read()
    s = s.replace('<html lang="ru">', '<html lang="ru" data-var="2" data-pb="../">', 1)
    s = re.sub(r'(href|src)="(style\.css|theme\.js|menu\.js|cart\.js|analytics\.js|favicon\.svg)"', r'\1="../\2"', s)
    s = re.sub(r'<link rel="canonical"[^>]*>\n?', '', s)
    s = s.replace('</title>', '</title>\n<meta name="robots" content="noindex">', 1)
    open("v2/" + f, "w", encoding="utf-8").write(s)
print("v2: готово")
