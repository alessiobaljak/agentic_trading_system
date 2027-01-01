"""Indici della SEC 2014-2024 (form.idx), solo i moduli che servono, per le società con almeno un 8-A12B dal 2016. Uso: python3 -m stock.ricerca.prova_349.indici"""
import time
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p349")
H = {"User-Agent": "ricerca-azioni contatto@example.com"}
TIENI = {"8-A12B", "10-K", "10-Q", "10-K405", "20-F", "40-F", "FWP", "424B5", "424B2", "424B1", "424B3", "424B4", "8-K"}
_ultima = [0.0]


def sec(url, massimo=None):
    """Una richiesta ogni 2 secondi; massimo = byte da leggere."""
    for k in range(8):
        time.sleep(max(0, 2.0 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try:
            r = requests.get(url, headers=H, timeout=120, stream=True)
            if r.status_code == 200:
                if massimo is None: return r.content.decode("latin-1")
                b = b""
                for p in r.iter_content(65536):
                    b += p
                    if len(b) >= massimo: break
                r.close(); return b.decode("latin-1")
            if r.status_code == 404: return ""
            time.sleep(20 + 40 * k)
        except requests.RequestException:
            time.sleep(10 + 10 * k)
    raise RuntimeError("SEC non risponde: " + url)


def main():
    (D / "idx").mkdir(parents=True, exist_ok=True)
    for a in range(2014, 2025):
        for q in (1, 2, 3, 4):
            f = D / "idx" / f"{a}_{q}.parquet"
            if f.exists(): continue
            righe = []
            for l in sec(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.idx").splitlines():
                p = l.split()
                if p and p[0] in TIENI: righe.append((p[0], int(p[-3]), p[-2], p[-1], " ".join(p[1:-3])[:60]))
            if not righe: raise RuntimeError(f"indice vuoto {a} {q}")
            pd.DataFrame(righe, columns=["forma", "cik", "data", "file", "nome"]).to_parquet(f)
            print(a, q, len(righe), flush=True)
    pezzi = [pd.read_parquet(f) for f in sorted((D / "idx").glob("*.parquet"))]
    ciks = set()
    for p in pezzi: ciks |= set(p.cik[(p.forma == "8-A12B") & (p.data >= "2016")])
    d = pd.concat([p[p.cik.isin(ciks)] for p in pezzi], ignore_index=True)
    d["data"] = pd.to_datetime(d.data); d.to_parquet(D / "moduli.parquet")
    print("fatto", len(d), len(ciks))


if __name__ == "__main__":
    main()
