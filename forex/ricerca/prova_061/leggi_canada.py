"""Prova 61: dalla tabella in testa a ogni bollettino canadese scaricato prende la riga dell'occupazione."""
import glob
import html
import re

for f in sorted(glob.glob("/home/user/agentic_trading_system/forex/ricerca/dati/p061/primi/ca_*.html")):
    t = open(f, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", t)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).replace("\xa0", " ")
    k = t.index("Employment — Canada")
    print(f[-15:-5], t[k:k + 170])
    frasi = re.findall(r"Employment (?:rose|increased|fell|declined|held|was little|was virtually|edged|dropped|grew|climbed|rebounded)(?:[^.]|\.\d){0,110}", t)
    print("   testo:", frasi[:2])
