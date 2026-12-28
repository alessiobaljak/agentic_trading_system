"""Revisione della prova 210: il tetto era scritto gia' nel primo S-4 o nel primo comunicato, prima dell'entrata? (offerte col prospetto finale depositato dopo l'entrata)"""
import re, datetime as dt, scarica_sec as S, rifai as R
for n in ("MCD06", "HAL07", "PFE13", "GE15", "BAX16", "LLY19", "DHR19", "JNJ23", "CMI24"):
    cik, da, a, sub = S.O[n]; cap = f"{R.OFF[n][5][0][1]:.4f}"; e = str(R.prepara(n)["e"].date()); trovato = []
    for c, tipo in ((sub, "S-4"), (cik, "425"), (sub, "425"), (cik, "8-K")):
        for d, forma, href in S.elenco(c, tipo, da, e)[:4]:
            pag = S.get(href)
            for m in re.findall(r'href="(?:/ix\?doc=)?(/Archives/[^"]+\.(?:html?|txt))"', pag)[:3]:
                if m.endswith("index.htm") : continue
                t = re.sub(r"\s+", " ", S.testo(S.get("https://www.sec.gov" + m))); x = re.search(rf"[^.]{{0,120}}(?<![\d.]){cap}(?!\d)[^.]{{0,60}}", t)
                if x: trovato.append((d, forma, x.group(0).strip()[-150:])); break
            if trovato: break
        if trovato: break
    print(n, "entrata", e, "tetto", cap, trovato[:1] or "NON TROVATO", flush=True)
