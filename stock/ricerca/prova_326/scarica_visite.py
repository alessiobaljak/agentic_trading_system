"""Prova 326: dagli elenchi degli indici alle visite giornaliere di Wikipedia, societa' per societa'.

Solo dati, nessun rendimento. Passi:
1. `membri()` legge le tabelle scaricate da `scarica_liste.py`: anno, indice, simbolo, voce collegata (com'era scritta allora).
2. `voci()` chiede a Wikipedia dove porta oggi ogni voce (i rinvii): le visite si contano titolo per titolo, quindi si scaricano
   sia il titolo scritto nell'elenco sia quello di arrivo; chi calcola le somma.
3. `visite()` scarica le visite giornaliere delle persone (agente «user») dal 1/7/2015 al 31/12/2024, un file per voce.
Una richiesta ogni 10 secondi. Riprende da dove era. Uso: python3 -m stock.ricerca.prova_326.scarica_visite [--solo-membri]
"""
import hashlib
import json
import re
import sys
import urllib.parse

import pandas as pd

from stock.ricerca.prova_326.scarica_liste import CARTELLA, chiedi

BASE = CARTELLA.parent
VISITE = BASE / "visite"
SIMBOLO = re.compile(r"\{\{\s*(?:nyse|nasdaq|amex|bats|cboe|nyse[a-z ]*|nasdaq[a-z ]*)\s*(?:symbol|link|was)?\s*\|\s*(?:1=)?\s*([A-Z][A-Z.\-/]*)\s*[|}]", re.I)
ESTERNO = re.compile(r"\[https?://\S*(?:quote|symbol|stocks?)\S*\s+([A-Z][A-Z.\-/]*)\s*\]")
NUDO = re.compile(r"\s*([A-Z]{1,5}(?:[.\-/][A-Z])?)\s*")
COLLEGAMENTO = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")


def righe_di(testo: str) -> list[tuple[str, str]]:
    """Coppie (simbolo, voce) della prima tabella grande della pagina (i membri di quel giorno, non la tabella dei cambi)."""
    migliore: list[tuple[str, str]] = []
    for tabella in re.findall(r"\{\|.*?\n\|\}", testo, flags=re.S):
        trovate = []
        for riga in re.split(r"\n\|-[^\n]*", tabella):
            celle = [c for c in re.split(r"\|\||\n\|", "\n" + riga.strip()) if c.strip()]
            for k, cella in enumerate(celle):
                m = SIMBOLO.search(cella) or ESTERNO.search(cella) or NUDO.fullmatch(cella)
                if m:
                    # la societa' sta nella casella accanto al simbolo: prima, se il simbolo non e' la prima casella; altrimenti dopo
                    vicina = celle[k - 1] if k else (celle[1] if len(celle) > 1 else "")
                    voce = COLLEGAMENTO.search(vicina)
                    trovate.append((m.group(1).upper().replace("/", ".").replace("-", "."), voce.group(1).strip() if voce else ""))
                    break
        if 'id="constituents"' in tabella.split("\n", 1)[0]:
            return trovate
        if len(trovate) > len(migliore):
            migliore = trovate
    return migliore


def membri() -> pd.DataFrame:
    righe = []
    for f in sorted(CARTELLA.glob("*_20*.txt")):
        indice, anno = f.stem.split("_")
        righe += [(int(anno), indice, s, v[:1].upper() + v[1:].replace("_", " ")) for s, v in righe_di(f.read_text())]
    d = pd.DataFrame(righe, columns=["anno", "indice", "simbolo", "voce"])
    # la pagina del 600 a inizio 2019, 2020 e 2021 elencava l'S&P 1000 (400 piu' 600, anche usciti da poco): si tolgono chi sta gia' nel 400 o nel 500
    altri = set(zip(d.anno[d.indice != "600"], d.simbolo[d.indice != "600"]))
    d = d[[not (i == "600" and (a, s) in altri) for a, i, s in zip(d.anno, d.indice, d.simbolo)]]
    d = d.drop_duplicates(["anno", "simbolo"]).reset_index(drop=True)
    # senza collegamento in quell'anno: la voce scritta per lo stesso simbolo e lo stesso indice nell'anno piu' vicino
    scritte = d[d.voce != ""]
    for i in d.index[d.voce == ""]:
        s = scritte[(scritte.simbolo == d.simbolo[i]) & (scritte.indice == d.indice[i])]
        if len(s):
            d.loc[i, "voce"] = s.loc[(s.anno - d.anno[i]).abs().idxmin(), "voce"]
    d.to_csv(BASE / "membri.csv", index=False)
    return d


def voci(titoli: list[str]) -> dict[str, str | None]:
    """Titolo scritto nell'elenco -> titolo di arrivo di oggi (None se la voce non esiste)."""
    f = BASE / "voci.json"
    fatte = json.loads(f.read_text()) if f.exists() else {}
    mancano = [t for t in titoli if t not in fatte]
    for i in range(0, len(mancano), 50):
        gruppo = mancano[i:i + 50]
        q = urllib.parse.urlencode({"action": "query", "titles": "|".join(gruppo), "redirects": 1, "format": "json"})
        r = json.loads(chiedi("https://en.wikipedia.org/w/api.php?" + q))["query"]
        passa = {x["from"]: x["to"] for x in r.get("normalized", []) + r.get("redirects", [])}
        manca = {p["title"] for p in r["pages"].values() if "missing" in p}
        for t in gruppo:
            a = t
            for _ in range(4):
                a = passa.get(a, a)
            fatte[t] = None if a in manca else a
        f.write_text(json.dumps(fatte, indent=0, ensure_ascii=False))
    return fatte


def nome_file(titolo: str) -> str:
    return hashlib.sha1(titolo.encode()).hexdigest()[:16] + ".csv"


def visite(titoli: list[str]) -> None:
    VISITE.mkdir(exist_ok=True)
    (BASE / "file_delle_voci.json").write_text(json.dumps({t: nome_file(t) for t in titoli}, indent=0, ensure_ascii=False))
    for n, t in enumerate(titoli, 1):
        f = VISITE / nome_file(t)
        if f.exists():
            continue
        r = chiedi("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
                   + urllib.parse.quote(t.replace(" ", "_"), safe="") + "/daily/20150701/20241231")
        v = json.loads(r)["items"] if r else []
        f.write_text("g,visite\n" + "".join(f"{x['timestamp'][:8]},{x['views']}\n" for x in v))
        if n % 20 == 0 or not v:
            print(n, "di", len(titoli), t, len(v), "giorni", flush=True)
    print("VISITE COMPLETE", len(titoli), flush=True)


def main() -> None:
    d = membri()
    print(d.groupby(["indice", "anno"]).agg(righe=("simbolo", "size"), senza_voce=("voce", lambda s: int((s == "").sum()))).T.to_string(), flush=True)
    if "--solo-membri" in sys.argv:
        return
    titoli = sorted(set(d.voce) - {""})
    arrivo = voci(titoli)
    visite(sorted(set(titoli) | {a for a in arrivo.values() if a}))


if __name__ == "__main__":
    main()
