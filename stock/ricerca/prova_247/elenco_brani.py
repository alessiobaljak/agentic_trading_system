"""Scrive una riga per episodio che puo' essere un accordo in azioni fra due quotate, per la lettura a mano (nessun prezzo).
Uso: python3 -m stock.ricerca.prova_247.elenco_brani <da riga> <quante>. Le righe scartate qui: senza numero del rapporto, senza due quotate NYSE/Nasdaq (ne' due societa' nell'intestazione)."""
import json, re, sys
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "dati" / "p247"
NUM = re.compile(r"(?<![\$\d,])\b\d{0,3}\.\d{2,6}\s*(\([^)]{0,30}\)\s*)?(of (a|an|one) )?([\w'’.&-]+ ){0,6}?(share|ADS|unit)|exchange ratio[^.]{0,80}?(?<![\$\d])\d{0,3}\.\d+|\b(one|two)\b[^.;]{0,60}?(share|unit)s?\b[^.;]{2,90}? (for|in exchange for) (each|every)", re.I)
PER = re.compile(r"for (each|every)|per (\w+ )?(share|unit)|in exchange for|exchange ratio", re.I)
visti = set()
def righe(da=0):
    visti.clear()
    for k, l in enumerate((D / "doc.jsonl").open()):
        x = json.loads(l)
        if not x["docs"] or not x["docs"][-1]["br"]: continue
        d = x["docs"][-1]; br = [b for b in d["br"] if PER.search(b) and NUM.search(b)]
        if not br: continue
        borse = list(dict.fromkeys(t for e, t in d["tk"] if e.upper().startswith(("NYSE", "NASDAQ"))))
        sogg, chi = [s["cik"] for s in d["soggetto"]], [s["cik"] for s in d["da_chi"]]
        due = bool(chi) and chi != sogg
        if not due and len(borse) < 2: continue
        nome = lambda L: ",".join(s["nome"][:26] for s in L)
        if re.search(r"acquisition (corp|co\b|company|inc|holdings)|acquisition [ivx]+\b|capital corp\.? [ivx]+\b", nome(d["soggetto"]) + " " + nome(d["da_chi"]) + " ", re.I): continue
        chiave = (tuple(sorted(set(sogg + chi))), d["data"][:4])
        if chiave in visti: continue
        visti.add(chiave)
        def peso(b): return (bool(re.search(r"for (each|every)", b, re.I)), bool(re.search(r"\d\.\d{3,}", b)), "will receive" in b)
        b = max(br, key=peso); m = NUM.search(b); c = m.start()
        if k >= da:
            yield k, f"{x['i']}|{d['data'][2:]}|{nome(d['soggetto'])}<{nome(d['da_chi']) if due else '='}|{' '.join(borse[:3])}|{b[max(0,c-70):c+110]}"
if __name__ == "__main__":
    da, quanti = int(sys.argv[1]), int(sys.argv[2]); n = 0; tot = sum(1 for _ in (D / "doc.jsonl").open())
    for k, r in righe(da):
        print(r); n += 1
        if n >= quanti: print("PROSSIMO", k + 1, "di", tot); break
    else: print("PROSSIMO", tot, "di", tot)
