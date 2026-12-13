#!/usr/bin/env python3
"""Обновление цен через таблицу (открывается в Excel).

  python3 tools/prices.py export          -> создаёт prices.csv (номер;название;цена)
  python3 tools/prices.py import prices.csv -> записывает цены из таблицы в data/products.json
                                              и пересобирает страницы товаров

В таблице меняйте только колонку «цена». Номер и название не трогайте.
Цена 0 или пусто = «уточнить цену».
"""
import csv, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PATH = "data/products.json"
D = json.load(open(PATH, encoding="utf-8"))

if len(sys.argv) >= 2 and sys.argv[1] == "export":
    with open("prices.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["номер", "название", "цена"])
        for i, it in enumerate(D["items"]):
            w.writerow([i, it[1], it[2]])
    print("Готово: prices.csv")
elif len(sys.argv) >= 3 and sys.argv[1] == "import":
    n = 0
    with open(sys.argv[2], encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            try:
                i = int(row["номер"])
                p = int(float((row["цена"] or "0").replace(" ", "").replace(" ", "").replace(",", ".")))
            except (ValueError, KeyError):
                continue
            if 0 <= i < len(D["items"]) and D["items"][i][2] != p:
                D["items"][i][2] = p
                n += 1
    json.dump(D, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("Изменено цен:", n)
    subprocess.run([sys.executable, "tools/build.py"], check=True)
else:
    print(__doc__)
