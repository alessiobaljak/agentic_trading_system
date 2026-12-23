"""Prova 159, passo 0: la data di pagamento e' vera e nota in anticipo? Nessun rendimento.

    python3 -m stock.ricerca.prova_159.controllo_date          # ripetere finche' scrive «finito»

Estrazione, CIK e lettura delle date: AMBIGUITA.md, punti 18-22. I documenti scaricati stanno in dati/documenti/.
"""
from __future__ import annotations

import gzip
import hashlib
import html
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca.prova_159 import eventi as E, cik as K

QUI = E.QUI
DOC = QUI / "dati" / "documenti"
RIS = QUI / "risultati"
CAMPIONE = QUI / "dati" / "campione.csv"
GREZZI = QUI / "dati" / "controllo_grezzo.jsonl"
SEME = 159
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FORZATI = {("BDXA", "2000"): 10795}
_u = [0.0]
_blocco = threading.Lock()
_blocco_file = threading.Lock()
_fine = [float("inf")]


class Scaduto(Exception):
    pass


def cik_di(sim: str, P: pd.Timestamp) -> tuple[int | None, str]:
    if sim == "BDXA":
        return 10795, "a mano (privilegiata di Becton Dickinson)"
    if sim == "HR" and P >= pd.Timestamp("2022-07-21"):
        return 1360604, "a mano (nuova Healthcare Realty)"
    if sim == "APO":
        return (1411494 if P < pd.Timestamp("2022-01-01") else 1858681), "a mano (riorganizzazione 2022)"
    if sim == "APA":
        return (6769 if P < pd.Timestamp("2021-03-01") else 1841666), "a mano (Apache poi APA)"
    c, fonte = K.candidati(sim, P)
    if not c:
        return None, fonte
    o = K.oggi().get(sim)
    if o and o[0] in [x[0] for x in c]:
        return o[0], fonte
    return c[0][0], fonte


def campione() -> pd.DataFrame:
    """Ordine casuale (seme 159) degli eventi V1 per anno, al massimo 2 per simbolo; fino a 50 per anno (i primi 30 sono il campione)."""
    if CAMPIONE.exists():
        return pd.read_csv(CAMPIONE, parse_dates=["P", "P_meno2", "process_date"], keep_default_na=False)
    s, cal, div, u, rend, C, ev = E.prepara()
    e = ev[5][ev[5].prezzo_prima].reset_index(drop=True)
    rng = np.random.default_rng(SEME)
    ordine = {a: list(rng.permutation(g.index.to_numpy())) for a, g in e.groupby(e.P.dt.year)}
    usati, presi = {}, []
    for giro, (da, a_) in enumerate(((0, 30), (30, 50))):
        for anno in sorted(ordine):
            n = da
            while n < a_ and ordine[anno]:
                i = ordine[anno].pop(0)
                r = e.loc[i]
                if usati.get(r.simbolo, 0) >= 2:
                    continue
                usati[r.simbolo] = usati.get(r.simbolo, 0) + 1
                presi.append({"simbolo": r.simbolo, "P": r.P, "P_meno2": cal[r.i - 2], "process_date": r.process_date, "anno": anno,
                              "giro": giro + 1})
                n += 1
    d = pd.DataFrame(presi)
    d.to_csv(CAMPIONE, index=False)
    return d


def prendi(url, params=None):
    for t in range(14):
        if time.time() > _fine[0]:
            raise Scaduto
        with _blocco:
            att = 0.14 - (time.time() - _u[0])
            if att > 0:
                time.sleep(att)
            _u[0] = time.time()
        try:
            r = requests.get(url, params=params, timeout=10, headers=UA)
        except requests.RequestException:
            time.sleep(2)
            continue
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        time.sleep(10 if r.status_code in (403, 429) else min(0.1 * (t + 1), 0.6))
    raise RuntimeError("troppi tentativi " + url)


def cerca(c: int, da: pd.Timestamp, a: pd.Timestamp) -> list[dict]:
    fuori = {}
    for parola in ("dividend", "dividends", "distribution", "distributions", "payable"):
        inizio = 0
        while True:
            par = {"q": parola, "ciks": f"{c:010d}", "forms": "8-K", "dateRange": "custom", "startdt": str(da.date()),
                   "enddt": str(a.date()), "from": inizio}
            q = DOC / ("q_" + hashlib.md5(json.dumps(par).encode()).hexdigest() + ".json.gz")
            if q.exists():
                j = json.loads(gzip.open(q, "rt").read())
            else:
                j = prendi("https://efts.sec.gov/LATEST/search-index", par).json()
                with gzip.open(q, "wt") as out:
                    out.write(json.dumps(j))
            hits = j["hits"]["hits"]
            for h in hits:
                adsh, nome = h["_id"].split(":", 1)
                f = h["_source"]["file_date"]
                if str(da.date()) <= f <= str(a.date()):
                    fuori[h["_id"]] = {"adsh": adsh, "file": nome, "depositato": f, "cik": int(h["_source"]["ciks"][0]),
                                       "tipo": h["_source"].get("file_type", "")}
            inizio += len(hits)
            if not hits or inizio >= j["hits"]["total"]["value"] or inizio >= 300:
                break
    return list(fuori.values())


def testo(h: dict) -> str:
    url = f"https://www.sec.gov/Archives/edgar/data/{h['cik']}/{h['adsh'].replace('-', '')}/{h['file']}"
    f = DOC / (hashlib.md5(url.encode()).hexdigest() + ".txt.gz")
    if f.exists():
        return gzip.open(f, "rt").read()
    t = ""
    if h["file"].lower().endswith((".htm", ".html", ".txt")):
        r = prendi(url)
        if r is not None:
            t = re.sub(r"(?is)<(script|style|ix:header)[^>]*>.*?</\1>", " ", r.text)
            t = re.sub(r"(?i)</(p|div|tr|li|h\d)>|<br[^>]*>", " \n ", t)
            t = html.unescape(re.sub(r"<[^>]+>", " ", t))
            t = re.sub(r"\s+", " ", t.replace("\xa0", " "))
    with gzip.open(f, "wt") as out:
        out.write(t)
    return t


MESI = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
NOME = (r"(?:Jan(?:uary|\.)?|Feb(?:ruary|\.)?|Mar(?:ch|\.)?|Apr(?:il|\.)?|May|June?|July?|Aug(?:ust|\.)?|Sep(?:tember|t\.|t|\.)?|Oct(?:ober|\.)?|"
        r"Nov(?:ember|\.)?|Dec(?:ember|\.)?)")
DATA = re.compile(rf"\b(?P<m1>{NOME})\s*(?P<d1>\d{{1,2}})(?!\d)(?:st|nd|rd|th)?(?:\s*,?\s*(?P<y1>20\d\d))?"
                  rf"|\b(?P<d2>\d{{1,2}})\s+(?P<m2>{NOME})\s*,?\s*(?P<y2>20\d\d)"
                  r"|\b(?P<m3>\d{1,2})/(?P<d3>\d{1,2})/(?P<y3>(?:20)?\d\d)\b", re.I)
CHIAVI = re.compile(r"(?P<paga>payable|\bpaid\b|\bpays?\b|\bpaying\b|payment|pay date|distributable|to be distributed|will be distributed|"
                    r"distribution date)|(?P<no>of record|record date|holders? of .{0,20}record|ex-?dividend|ex-?date|declar|meeting|"
                    r"\bended\b|\bending\b|\bas of\b|\bdated\b|conference call|webcast)", re.I)


def date_di_pagamento(t: str, depositato: pd.Timestamp) -> list[tuple[pd.Timestamp, str]]:
    """Date in un contesto di pagamento: l'ultima parola chiave fra la data precedente e questa e' di pagamento; se in quel pezzo non
    c'e' nessuna parola chiave, vale una parola di pagamento nei 250 caratteri prima (es. «paid to holders of record on X on Y»)."""
    fuori, prima = [], 0
    for m in DATA.finditer(t):
        try:
            if m["m1"]:
                mm, gg, aa = MESI[m["m1"][:3].lower()], int(m["d1"]), m["y1"]
            elif m["m2"]:
                mm, gg, aa = MESI[m["m2"][:3].lower()], int(m["d2"]), m["y2"]
            else:
                mm, gg, aa = int(m["m3"]), int(m["d3"]), m["y3"]
            if aa:
                aa = int(aa) + (2000 if len(aa) == 2 else 0)
                d = pd.Timestamp(aa, mm, gg)
            else:
                c = [pd.Timestamp(depositato.year + k, mm, gg) for k in (-1, 0, 1)]
                c = [x for x in c if x >= depositato - pd.Timedelta(days=20)]
                d = c[0]
        except (ValueError, IndexError, KeyError):
            continue
        pezzo = t[max(prima, m.start() - 150):m.start()]
        chiavi = list(CHIAVI.finditer(pezzo))
        dopo = t[m.end():m.end() + 30]
        paga = bool(chiavi and chiavi[-1]["paga"])
        if not chiavi and prima and m.start() - prima <= 60:
            paga = any(x["paga"] for x in CHIAVI.finditer(t[max(0, m.start() - 250):m.start()]))
        if paga and sul_dividendo(t, m.start(), m.end()):
            fuori.append((d, t[max(0, m.start() - 170):m.end() + 40]))
        prima = m.end()
    return fuori


DIV = re.compile(r"dividend|distribution", re.I)
ORDINARIE = re.compile(r"common (stock|share|unit)|ordinary share|quarterly (cash )?dividend|regular (quarterly |monthly )?(cash )?dividend|cash (dividend|distribution)|"
                       r"(dividend|distribution) of \$[\d.]+ per (common )?(share|unit)", re.I)
ALTRO = re.compile(r"interest|\bnotes?\b|principal|per annum|preferred|preference|depositary|\bseries [a-z]\b|debenture|coupon", re.I)


def sul_dividendo(t: str, inizio: int, fine: int) -> bool:
    """La data parla di un dividendo sulle ordinarie: «dividend»/«distribution» nei 300 caratteri prima (o 60 dopo), e l'ultimo segno
    di obbligazioni o privilegiate non viene dopo l'ultimo segno di ordinarie."""
    pezzo = t[max(0, inizio - 300):inizio]
    if not (DIV.search(pezzo) or DIV.search(t[fine:fine + 60])):
        return False
    altro = max((m.start() for m in ALTRO.finditer(pezzo) if m.start() >= len(pezzo) - 160), default=-1)
    ordinarie = max((m.start() for m in ORDINARIE.finditer(pezzo)), default=-1)
    return altro < 0 or ordinarie > altro


def coincide(d: pd.Timestamp, process: pd.Timestamp, cal) -> bool:
    if d == process:
        return True
    if d not in cal:
        i = cal.searchsorted(d)
        return i < len(cal) and cal[i] == process
    return False


def valuta(r, cal) -> dict:
    c, fonte = cik_di(r.simbolo, r.P)
    base = {"simbolo": r.simbolo, "P": str(r.P.date()), "process_date": str(r.process_date.date()), "anno": int(r.anno), "giro": int(r.giro),
            "cik": c or "", "fonte_cik": fonte, "documenti_cercati": 0, "documento": "", "depositato": "", "data_letta": "",
            "esito": "non trovato", "frase": "", "altre_date": ""}
    if c is None:
        return base
    docs = cerca(c, r.P - pd.Timedelta(days=100), r.P_meno2)
    base["documenti_cercati"] = len(docs)
    vicine = []
    for h in sorted(docs, key=lambda h: h["depositato"], reverse=True)[:40]:
        for d, frase in date_di_pagamento(testo(h), pd.Timestamp(h["depositato"])):
            if abs((d - r.P).days) <= 30:
                vicine.append((d, frase, h))
    if not vicine:
        return base
    buone = [v for v in vicine if coincide(v[0], r.process_date, cal)]
    d, frase, h = buone[0] if buone else min(vicine, key=lambda v: abs((v[0] - r.P).days))
    base.update(documento=f"https://www.sec.gov/Archives/edgar/data/{h['cik']}/{h['adsh'].replace('-', '')}/{h['file']}",
                depositato=h["depositato"], data_letta=str(d.date()), esito="coincide" if buone else "non coincide", frase=frase,
                altre_date=";".join(sorted({str(v[0].date()) for v in vicine if v[0] != d})))
    return base


def main(giro: int = 1):
    DOC.mkdir(parents=True, exist_ok=True)
    RIS.mkdir(exist_ok=True)
    cal = E.spy().index
    d = campione()
    K.indice()
    K.oggi()
    fatti = {}
    if GREZZI.exists():
        for l in GREZZI.read_text().splitlines():
            x = json.loads(l)
            fatti[(x["simbolo"], x["P"])] = x
    _fine[0] = time.time() + 40
    da_fare = [r for r in d[d.giro <= giro].itertuples() if (r.simbolo, str(r.P.date())) not in fatti]

    def uno(r):
        try:
            x = valuta(r, cal)
        except Scaduto:
            return
        with _blocco_file:
            with GREZZI.open("a") as f:
                f.write(json.dumps(x) + "\n")
            fatti[(x["simbolo"], x["P"])] = x

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(uno, da_fare))
    y = pd.DataFrame(fatti.values())
    resto = sum((r.simbolo, str(r.P.date())) not in fatti for r in d[d.giro <= giro].itertuples())
    print("fatti", len(y), "restano", resto, y.esito.value_counts().to_dict(), "" if resto else "finito")


def esito_finale() -> dict:
    """Unisce le correzioni a mano, salva risultati/controllo_date.csv e dice se la soglia e' raggiunta."""
    y = pd.DataFrame([json.loads(l) for l in GREZZI.read_text().splitlines()])
    k = pd.read_csv(RIS / "correzioni_a_mano.csv")
    y["esito_programma"] = y["esito"]
    for r in k.itertuples():
        m = (y.simbolo == r.simbolo) & (y.P == r.P)
        assert m.sum() == 1 and y.loc[m, "esito_programma"].iat[0] == r.esito_programma, (r.simbolo, r.P)
        y.loc[m, "esito"] = r.esito_a_mano
    y = y.sort_values(["P", "simbolo"])
    y[["simbolo", "P", "process_date", "anno", "giro", "cik", "documenti_cercati", "documento", "depositato", "data_letta",
       "esito_programma", "esito"]].to_csv(RIS / "controllo_date.csv", index=False)

    def conta(col):
        t = y[y[col] != "non trovato"]
        ok = int((t[col] == "coincide").sum())
        per_anno = {int(a): [int((g[col] == "coincide").sum()), len(g)] for a, g in t.groupby("anno")}
        passa = len(t) >= 100 and ok / len(t) >= 0.95 and all(c / n >= 0.90 for c, n in per_anno.values())
        return {"estratti": len(y), "trovati": len(t), "coincidono": ok, "quota": round(ok / len(t), 4),
                "coincidono_su_trovati_per_anno": per_anno, "passa": bool(passa)}

    out = {"a_mano": conta("esito"), "solo_programma": conta("esito_programma")}
    out["passa"] = out["a_mano"]["passa"]
    (RIS / "controllo_date_esito.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    import sys
    if "esito" in sys.argv:
        print(json.dumps(esito_finale()))
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
