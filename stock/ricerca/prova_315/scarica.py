"""Prova 315: richieste H-1B del Ministero del Lavoro, un file alla volta. Si leggono a righe, si tengono poche colonne, il grezzo si cancella.
Uso: python3 -m stock.ricerca.prova_315.scarica   (riprende da dove si era fermato). Anni fiscali 2015-2023: il 2024 non serve."""
import re, sys, time, zipfile, json
from pathlib import Path
import pandas as pd, requests
from lxml import etree

D = Path(__file__).resolve().parent.parent / "dati" / "p315"
TMP = Path("/tmp/claude-0/s/783908924507/scratchpad/dl")
BASE = "https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FILE = {2015: ["H-1B_Disclosure_Data_FY15_Q4"], 2016: ["H-1B_Disclosure_Data_FY16"], 2017: ["H-1B_Disclosure_Data_FY17"],
        2018: ["H-1B_Disclosure_Data_FY2018_EOY"], 2019: ["H-1B_Disclosure_Data_FY2019"],
        **{a: [f"LCA_Disclosure_Data_FY{a}_Q{q}" for q in (1, 2, 3, 4)] for a in (2020, 2021, 2022, 2023)}}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
# nome della colonna senza segni -> nome nostro
COL = {"CASENUMBER": "caso", "LCACASENUMBER": "caso", "CASESTATUS": "stato", "STATUS": "stato", "VISACLASS": "visto",
       "EMPLOYERNAME": "datore", "LCACASEEMPLOYERNAME": "datore", "TOTALWORKERS": "posti", "TOTALWORKERPOSITIONS": "posti",
       "FULLTIMEPOSITION": "pieno", "FULLTIMEPOS": "pieno", "DECISIONDATE": "deciso"}


def lettere(r):
    i = 0
    while i < len(r) and r[i] > "9":
        i += 1
    return r[:i]


def righe(f):
    z = zipfile.ZipFile(f)
    S = []
    if "xl/sharedStrings.xml" in z.namelist():
        with z.open("xl/sharedStrings.xml") as h:
            for _, e in etree.iterparse(h, tag=NS + "si", huge_tree=True):
                S.append("".join(t.text or "" for t in e.iter(NS + "t")))
                e.clear()
                while e.getprevious() is not None:
                    del e.getparent()[0]
    fogli = sorted(n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n))
    foglio = max(fogli, key=lambda n: z.getinfo(n).file_size)
    voluti, nomi = None, None
    with z.open(foglio) as h:
        for _, e in etree.iterparse(h, tag=NS + "row", huge_tree=True):
            r = {}
            for i, c in enumerate(e):
                rif = c.get("r")
                col = lettere(rif) if rif else i
                if voluti is not None and col not in voluti:
                    continue
                t = c.get("t")
                if t == "inlineStr":
                    v = "".join(x.text or "" for x in c.iter(NS + "t"))
                else:
                    x = c.find(NS + "v")
                    v = None if x is None else (S[int(x.text)] if t == "s" else x.text)
                r[col] = v
            e.clear()
            while e.getprevious() is not None:
                del e.getparent()[0]
            if voluti is None:
                voluti = {}
                for col, v in r.items():
                    k = re.sub(r"[^A-Z]", "", str(v).upper())
                    if k in COL and COL[k] not in voluti.values():
                        voluti[col] = COL[k]
                manca = {"caso", "stato", "visto", "datore", "posti", "pieno"} - set(voluti.values())
                if manca:
                    raise ValueError(f"{f.name}: mancano le colonne {manca}; ci sono {sorted(map(str, r.values()))}")
                continue
            yield {n: r.get(col) for col, n in voluti.items()}


def scarica(nome):
    f = TMP / (nome + ".xlsx")
    with requests.get(BASE + nome + ".xlsx", headers=UA, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(f, "wb") as h:
            for pezzo in r.iter_content(1 << 20):
                h.write(pezzo)
    return f


def uno(nome, anno):
    out = D / f"{nome}.parquet"
    if out.exists():
        return
    t0 = time.time()
    f = scarica(nome)
    conta = {"righe": 0, "stati": {}, "visti": {}, "pieno": {}, "deciso_min": 1e9, "deciso_max": 0.0}
    tenute = []
    for r in righe(f):
        conta["righe"] += 1
        s = str(r["stato"] or "").strip().upper()
        v = str(r["visto"] or "").strip().upper()
        p = str(r["pieno"] or "").strip().upper()
        conta["stati"][s] = conta["stati"].get(s, 0) + 1
        conta["visti"][v] = conta["visti"].get(v, 0) + 1
        conta["pieno"][p] = conta["pieno"].get(p, 0) + 1
        try:
            d = float(r.get("deciso"))
            conta["deciso_min"], conta["deciso_max"] = min(conta["deciso_min"], d), max(conta["deciso_max"], d)
        except (TypeError, ValueError):
            pass
        if s == "CERTIFIED" and v == "H-1B":
            tenute.append((r["caso"], r["datore"], r["posti"], p))
    x = pd.DataFrame(tenute, columns=["caso", "datore", "posti", "pieno"])
    x["posti"] = pd.to_numeric(x.posti, errors="coerce")
    conta["tenute"] = len(x)
    x.assign(anno=anno).to_parquet(out, index=False, compression="zstd")
    (D / f"{nome}.json").write_text(json.dumps(conta))
    f.unlink()
    print(nome, conta["righe"], len(x), int(x.posti.sum()), round(out.stat().st_size / 1e6, 1), "MB", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    for anno, nomi in FILE.items():
        for n in nomi:
            uno(n, anno)
            time.sleep(3)
    print("FINITO")
