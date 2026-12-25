"""Prova 70 bis: testo del documento principale di ogni evento (solo testo, primi 60.000 caratteri) e lettura del prezzo offerto.
Lancio: python3 -m stock.ricerca.prova_070.bis_testi indici | testi | offerte"""
import gzip, html, json, re, sys, time
from collections import Counter
import pandas as pd
import requests
from stock.ricerca.prova_070 import prova as P, bis_dati as B

D70B = B.D70B; TESTI = D70B / "testi"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FORME = P.FORME_EVENTO
LUNGO = 60000
_ultimo = [0.0]


def prendi(url, stream=False):
    for t in range(8):
        time.sleep(max(0, 0.27 - (time.time() - _ultimo[0]))); _ultimo[0] = time.time()       # al massimo 4 al secondo
        try:
            r = requests.get(url, headers=UA, timeout=120, stream=stream)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code in (200, 404):
            return r
        time.sleep(120 if r.status_code in (403, 429) else 10)
    raise RuntimeError("troppi tentativi " + url)


def indici():
    d = B.leggi_eventi(); ciks = set(d.cik); R = []
    for a in range(2015, 2024):
        for q in (1, 2, 3, 4):
            if (a, q) < (2015, 4):
                continue
            r = prendi(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.idx", stream=True); r.raise_for_status()
            r.encoding = "latin-1"
            for riga in r.iter_lines(decode_unicode=True):
                m = re.match(r"(SC14D9C|SC 14D9|PREM14A|DEFM14A)\s{2,}.*?\s(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/data/\S+\.txt)\s*$", riga or "")
                if m and int(m.group(2)) in ciks:
                    R.append((m.group(1), int(m.group(2)), m.group(3), m.group(4)))
            print(a, q, len(R), flush=True)
    pd.DataFrame(R, columns=["forma", "cik", "deposito", "file"]).to_csv(D70B / "indice.csv", index=False)


def testo_di(grezzo: str) -> str:
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1\s*>", " ", grezzo)
    t = re.sub(r"(?s)<!--.*?-->", " ", t)
    if re.search(r"(?i)<(p|div|html|table|br|font|body)\b", t):
        t = re.sub(r"\s+", " ", t)
        t = re.sub(r"(?i)</?(p|div|br|tr|td|th|table|li|ul|ol|h[1-6]|center|title|body|html|page)\b[^>]*>", " ", t)
        t = re.sub(r"<[^<>]*>", "", t)
    else:
        t = re.sub(r"<[^<>]*>", " ", t)          # testo semplice con <PAGE>, <TABLE>
    return re.sub(r"\s+", " ", html.unescape(t).replace("\xa0", " ").replace("​", "")).strip()[:LUNGO]


def principale_dal_txt(grezzo: str) -> str:
    m = re.search(r"(?is)<TEXT>(.*?)</TEXT>", grezzo)
    return m.group(1) if m else grezzo


def documento_principale(cik: int, acc_ev: str) -> str:
    with gzip.open(P.SEC / "moduli" / f"{cik:010d}.json.gz", "rt") as g:
        for m in json.load(g)["moduli"]:
            if m[2] == acc_ev and m[0] in FORME:
                return m[4]
    return ""


def testi():
    TESTI.mkdir(parents=True, exist_ok=True)
    idx = pd.read_csv(D70B / "indice.csv"); per = {k: list(g.file) for k, g in idx.groupby(["cik", "forma", "deposito"])}
    ev = [e for e in B.prepara(P.calendario()) if e["sym"] is not None]; stato = []
    for k, e in enumerate(ev):
        f = TESTI / f"{e['cik']}_{e['D']}.txt.gz"
        if f.exists():
            stato.append((e["cik"], e["D"], "ok", "")); continue
        doc, esito, url = documento_principale(e["cik"], e["acc"]), "non trovato nell'indice", ""
        for nome in per.get((e["cik"], e["forma"], e["deposito"]), []):
            cartella = nome[:-4].split("/")[-1].replace("-", "")
            url = f"https://www.sec.gov/Archives/edgar/data/{e['cik']}/{cartella}/{doc}" if doc else f"https://www.sec.gov/Archives/{nome}"
            r = prendi(url)
            if r.status_code != 200:
                esito = f"errore {r.status_code}"; continue
            if r.content[:5] == b"%PDF-" or (doc and doc.lower().endswith(".pdf")):
                esito = "documento in PDF"; break
            grezzo = r.content.decode("utf-8", errors="replace") if b"\xc2\xa0" in r.content else r.content.decode("cp1252", errors="replace")
            if not doc:
                grezzo = principale_dal_txt(grezzo)
            with gzip.open(f, "wt", encoding="utf-8") as g:
                g.write(testo_di(grezzo))
            esito = "ok"; break
        stato.append((e["cik"], e["D"], esito, url))
        if k % 100 == 0:
            print(k, "/", len(ev), flush=True)
    s = pd.DataFrame(stato, columns=["cik", "D", "esito", "url"]); s.to_csv(D70B / "testi_stato.csv", index=False)
    print(s.esito.value_counts().to_string())


RE_IMPORTO = re.compile(r"\$ ?(\d{1,3}(?:,\d{3})+|\d+)(\.\d{2})?(?!\d|\.\d|,\d)")
RE_AZIONE = re.compile(r"(?i)per share")
RE_CASH = re.compile(r"(?i)\bcash\b")


def importi(t: str) -> list[tuple[float, int]]:
    """(valore, posizione) degli importi con «per share» entro 120 caratteri (dopo o prima) e «cash» entro 200."""
    out = []
    for m in RE_IMPORTO.finditer(t):
        a, b = m.start(), m.end()
        if not (RE_AZIONE.search(t[b:b + 120]) or RE_AZIONE.search(t[max(0, a - 120):a])):
            continue
        if not RE_CASH.search(t[max(0, a - 200):b + 200]):
            continue
        out.append((float(m.group(1).replace(",", "") + (m.group(2) or "")), a))
    return out


def offerta(t: str, chiusura: float) -> tuple[float | None, int, int]:
    """(importo, posizione della prima comparsa, quante volte): il più frequente fra 0,90 e 1,60 volte la chiusura; a parità il primo."""
    x = [(v, p) for v, p in importi(t) if 0.90 * chiusura <= v <= 1.60 * chiusura]
    if not x:
        return None, -1, 0
    n = Counter(v for v, _ in x); massimo = max(n.values())
    v, p = min(((v, p) for v, p in x if n[v] == massimo), key=lambda q: q[1])
    return v, p, massimo


def per_azioni(t: str) -> bool:
    return len(re.findall(r"(?i)exchange ratio", t)) >= 3


def leggi_testo(e) -> str | None:
    f = TESTI / f"{e['cik']}_{e['D']}.txt.gz"
    if not f.exists():
        return None
    with gzip.open(f, "rt", encoding="utf-8") as g:
        return g.read()


def offerte():
    ev = [e for e in B.prepara(P.calendario()) if e["sym"] is not None]; R = []
    for e in ev:
        t = leggi_testo(e)
        r = {"cik": e["cik"], "D": e["D"], "offerta": None, "posizione": -1, "volte": 0, "motivo": "", "chiusura_D": float(e["sym"]["Cr"][e["D"]])}
        if t is None:
            r["motivo"] = "documento non letto"
        else:
            r["offerta"], r["posizione"], r["volte"] = offerta(t, r["chiusura_D"])
            if per_azioni(t):
                r["motivo"] = "accordo con azioni (exchange ratio 3 volte o piu')"
            elif r["offerta"] is None:
                r["motivo"] = "nessun importo nella fascia"
        R.append(r)
    R = pd.DataFrame(R); R.to_csv(D70B / "offerte.csv", index=False)
    print(R.motivo.replace("", "offerta letta").value_counts().to_string())


if __name__ == "__main__":
    {"indici": indici, "testi": testi, "offerte": offerte}[sys.argv[1]]()
