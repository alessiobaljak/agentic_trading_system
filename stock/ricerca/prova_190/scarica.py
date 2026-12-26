"""Prova 190: elenco dalla ricerca a testo pieno della SEC e testo utile dei documenti (2016-2024). Riprende da dove era arrivato.
Uso: python3 -m stock.ricerca.prova_190.scarica elenco | documenti"""
import gzip, html, re, sys, time
from pathlib import Path
import pandas as pd, requests

DATI = Path(__file__).resolve().parent.parent / "dati"; D = DATI / "p190"; DOC = D / "testi"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASI = '"will not receive any of the proceeds" "underwriter"'; MODULI = "424B7,424B4,424B5,424B3"
PAUSA = 1.0                      # una richiesta al secondo: un altro agente usa lo stesso sito
TESTA, CODA = 60000, 40000       # caratteri di testo tenuti (inizio e fine del documento)
_ultimo = [0.0]; S = requests.Session(); S.headers.update(UA)


def prendi(url, **k):
    for t in range(8):
        a = PAUSA - (time.time() - _ultimo[0])
        if a > 0: time.sleep(a)
        _ultimo[0] = time.time()
        try: r = S.get(url, timeout=120, **k)
        except requests.RequestException as e:
            print("rete", str(e)[:80], flush=True); time.sleep(15); continue
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        print("stato", r.status_code, url[:100], flush=True); time.sleep(120 if r.status_code in (403, 429) else 10 * (t + 1))
    return None


def elenco():
    D.mkdir(parents=True, exist_ok=True); R = []; mancati = []
    for m in pd.period_range("2016-01", "2024-12", freq="M"):
        da, tot = 0, None
        while tot is None or da < tot:
            r = prendi("https://efts.sec.gov/LATEST/search-index", params={"q": FRASI, "forms": MODULI, "dateRange": "custom", "startdt": str(m.start_time.date()), "enddt": str(m.end_time.date()), "from": da})
            if r is None or "hits" not in r.json(): mancati.append((str(m), da)); break
            j = r.json()["hits"]; tot = j["total"]["value"]; assert j["total"]["relation"] == "eq"
            for h in j["hits"]:
                s = h["_source"]; acc, f = h["_id"].split(":", 1)
                R.append(dict(acc=acc, file=f, ciks=" ".join(s["ciks"]), forma=s["form"], tipo=s.get("file_type", ""), data=s["file_date"], nome=(s.get("display_names") or [""])[0], sic=" ".join(s.get("sics") or [])))
            if not j["hits"]: break
            da += len(j["hits"])
        print(m, tot, flush=True)
    d = pd.DataFrame(R).drop_duplicates(["acc", "file"]); d.to_csv(D / "risultati_ricerca.csv", index=False)
    print("FINITO risultati", len(d), "documenti", d.acc.nunique(), "mancati", mancati)


def testo(b: str) -> str:
    b = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", b)
    b = re.sub(r"(?i)</(p|div|tr|h[1-6]|li|table)>|<br\s*/?>", "\n", b)
    b = re.sub(r"(?i)</t[dh]>", " ", b)
    b = re.sub(r"(?s)<[^>]+>", "", b)
    b = html.unescape(b).replace("\xa0", " ").replace("\u200b", "").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    b = re.sub(r"[ \t\r\f\v\u2002\u2003\u2009]+", " ", b)
    return re.sub(r"\s*\n\s*", "\n", b).strip()


def principali() -> pd.DataFrame:
    """Un documento per deposito: il file di tipo 424B (mai gli allegati)."""
    d = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False)
    return d[d.tipo.str.startswith("424B")].sort_values(["data", "acc", "file"]).drop_duplicates("acc").reset_index(drop=True)


def documenti():
    DOC.mkdir(parents=True, exist_ok=True); d = principali(); manca = []
    for k, x in enumerate(d.itertuples()):
        f = DOC / f"{x.acc}.txt.gz"
        if f.exists(): continue
        for cik in x.ciks.split():
            r = prendi(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{x.acc.replace('-', '')}/{x.file}")
            if r is not None: break
        if r is None: manca.append(x.acc); continue
        t = testo(r.content.decode("utf-8", "replace") if b"charset=windows-1252" not in r.content[:2000].lower() else r.content.decode("cp1252", "replace"))
        n = len(t)
        if n > TESTA + CODA: t = t[:TESTA] + "\n[...TAGLIO...]\n" + t[-CODA:]
        with gzip.open(f.with_suffix(".tmp"), "wt", encoding="utf-8") as g: g.write(f"{n}\n{t}")
        f.with_suffix(".tmp").rename(f)
        if k % 500 == 0: print(k, "/", len(d), flush=True)
    print("FINITO documenti", len(d), "mancanti", len(manca), manca[:10])


if __name__ == "__main__": {"elenco": elenco, "documenti": documenti}[sys.argv[1]]()
