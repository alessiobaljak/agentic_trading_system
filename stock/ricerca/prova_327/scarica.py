"""Prova 327: indice di EDGAR, casi del filtro, avvisi di convocazione. Si può interrompere e riprendere. SEC: 1 richiesta ogni 2 secondi.
Uso: python3 -m stock.ricerca.prova_327.scarica   (diario in dati/p327/scarico.log)"""
import gzip, html, io, json, re, time, zlib
import numpy as np, pandas as pd, requests

from stock.ricerca.prova_327.comune import D, UA, MODULI_FONDI, carica, casi

_ultimo = [0.0]
S = requests.Session(); S.headers.update(UA)


def diario(*a):
    with open(D / "scarico.log", "a") as h: h.write(f"{pd.Timestamp.now('UTC'):%F %T} " + " ".join(map(str, a)) + "\n")


def apri(url):
    """Risposta in flusso; None se non si riesce."""
    for k in range(6):
        attesa = _ultimo[0] + 2.05 - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultimo[0] = time.time()
        try:
            r = S.get(url, timeout=(15, 120), stream=True)
        except (requests.RequestException, OSError):
            time.sleep(5 * (k + 1)); continue
        if r.status_code in (200, 404): return r
        diario("risposta", r.status_code, url); r.close(); time.sleep(120 if r.status_code in (403, 429) else 5 * (k + 1))
    return None


def indice():
    if (D / "def14a.parquet").exists(): return
    R, F = [], set()
    for anno in range(2016, 2025):
        for q in range(1, 5):
            r = apri(f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.gz")
            assert r is not None and r.status_code == 200, (anno, q)
            n = 0
            for riga in gzip.decompress(r.content).decode("latin-1").splitlines():
                m = re.match(r"^(DEF 14A|N-CSRS?)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)\s*$", riga)
                if not m: continue
                if m.group(1) in MODULI_FONDI: F.add(int(m.group(3)))
                else: R.append((int(m.group(3)), pd.Timestamp(m.group(4)), m.group(2), m.group(5))); n += 1
            diario("indice", anno, q, "DEF 14A", n)
    pd.DataFrame({"cik": sorted(F)}).to_parquet(D / "fondi.parquet", index=False)
    pd.DataFrame(R, columns=["cik", "data", "nome", "percorso"]).to_parquet(D / "def14a.parquet", index=False)


def testo_visibile(grezzo):
    """Testo del documento senza marcatori."""
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", grezzo)
    t = re.sub(r"(?i)</?(p|div|tr|br|td|table|li|h\d)\b[^>]*>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t).replace("\xa0", " ").replace("​", "")
    return re.sub(r"\s+", " ", t)


def primo_documento(url, tetto=25_000_000):
    """Legge il deposito completo solo fino alla fine del primo documento."""
    r = apri(url)
    if r is None or r.status_code != 200: return None
    pezzi, n, coda = [], 0, b""
    try:
        for c in r.iter_content(1 << 16):
            pezzi.append(c); n += len(c)
            if b"</DOCUMENT>" in coda + c or n > tetto: break
            coda = c[-16:]
    except (requests.RequestException, OSError):
        return None
    finally:
        r.close()
    return b"".join(pezzi).split(b"</DOCUMENT>")[0].decode("latin-1")


def ritagli(t):
    """Quello che si tiene del documento: l'inizio e i dintorni di ogni frase sull'assemblea (il documento intero non si salva)."""
    zone = [(0, 6000)]
    for m in re.finditer(r"(?i)to be held|will be held|will be conducted|will take place|meeting date|date and time|date:|when:|time and date|special meeting of|annual meeting of", t):
        zone.append((max(0, m.start() - 250), m.end() + 350))
        if len(zone) > 60: break
    zone.sort(); U = [list(zone[0])]
    for a, b in zone[1:]:
        if a <= U[-1][1]: U[-1][1] = max(U[-1][1], b)
        else: U.append([a, b])
    return " || ".join(t[a:b] for a, b in U)[:40000]


def main():
    indice(); diario("indice pronto")
    if not (D / "casi.parquet").exists():
        c = casi(carica()); c.to_parquet(D / "casi.parquet", index=False); diario("casi", json.dumps(c.stato.value_counts().to_dict()))
    c = pd.read_parquet(D / "casi.parquet"); c = c[c.stato == "passa"]
    f = D / "avvisi.jsonl"; fatti = set()
    if f.exists(): fatti = {json.loads(r)["percorso"] for r in f.open()}
    da_fare = c[~c.percorso.isin(fatti)]
    diario("documenti da scaricare", len(da_fare), "di", len(c))
    for i, x in enumerate(da_fare.itertuples()):
        g = primo_documento("https://www.sec.gov/Archives/" + x.percorso)
        if g is None: diario("non scaricato", x.percorso); continue
        t = testo_visibile(g)
        with f.open("a") as h: h.write(json.dumps(dict(percorso=x.percorso, lettere=len(t), testo=ritagli(t))) + "\n")
        if i % 100 == 0: diario("fatti", i, "ultimo", x.data.date())
    diario("FINE")


if __name__ == "__main__":
    main()
