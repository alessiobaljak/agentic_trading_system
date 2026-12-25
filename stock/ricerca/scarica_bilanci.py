"""Testi dei bilanci annuali (10-K, senza correzioni) depositati 2015-2024, ridotti a conteggi di parole. Per le prove 25 bis e 187.
Seconda versione (25/12/2026): le voci si estraggono con `estrai_voci.py`; la prima (dati/bilanci) scambiava i rimandi per titoli (prova 187).
Il testo ripulito si salva in dati/bilanci_testi (così non si riscarica più). Per ogni documento e parte (T testo intero, B voce 1 attività, R voce 1A rischi, D voce 7 discussione della direzione):
  parole = impronta crc32 della parola (uint32), conti = quante volte (uint32), n = parole in tutto. Parola = solo lettere minuscole, almeno 3.
Società: quelle dei 1.500 titoli più scambiati di ogni giorno (tavole p176), legate al codice SEC dal simbolo scritto allora nei moduli 3/4/5.
Uso: python3 -m stock.ricerca.scarica_bilanci prova 20 | tutto | 2014      (2014 = i 10-K del 2014, in dati/bilanci2_2014 e dati/bilanci_testi_2014; riprende da dov'era; al massimo 7 richieste al secondo in tutto)
Uscita: dati/bilanci2/pezzo_<k>_<n>.parquet (cik, acc, utc, parte, n, parole, conti) e dati/bilanci2/errori_<k>.csv"""
import re, sys, time, zlib
from collections import Counter
from multiprocessing import Process
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.estrai_voci import testo_a_righe, voce

DATI = Path(__file__).parent / "dati"; D = DATI / "bilanci2"; TESTI = DATI / "bilanci_testi"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PROCESSI, PAUSA, BLOCCO = 4, 0.57, 250                                            # 4 processi, ognuno al massimo 1,75 richieste al secondo

def elenco(da="2015-01-01", a="2025-01-01T05:00:00"):
    from stock.ricerca.prova_184.scarica import moduli
    sim = set()
    for f in ("p176_500_sviluppo", "p176_sviluppo"): sim |= set(pd.read_parquet(DATI / f"{f}.parquet", columns=["sim"]).sim.unique())
    sim |= set(pd.read_parquet(DATI / "p176d" / "tavola.parquet", columns=["sim"]).sim.str.split("~").str[0].unique())
    m = moduli(); ciks = set(m[m.sim.isin(sim)].cik); d = pd.read_parquet(DATI / "depositi_sec" / "depositi.parquet")
    d = d[(d.form == "10-K") & d.cik.isin(ciks) & (d.utc >= da) & (d.utc < a) & (d.documento != "")]
    return d.drop_duplicates("acc").sort_values("acc")[["cik", "acc", "utc", "documento"]].reset_index(drop=True)


def conta(t):
    c = Counter(re.findall(r"[a-z]{3,}", t)); h = Counter()
    for w, n in c.items(): h[zlib.crc32(w.encode())] += n
    k = np.array(sorted(h), dtype="uint32"); return k, np.array([h[int(x)] for x in k], dtype="uint32")


def righe(x, t):
    R = []
    for p in "TBRD":
        k, n = conta(t if p == "T" else voce(t, p)); R.append((x.cik, x.acc, x.utc, p, int(n.sum()), k.tobytes(), n.tobytes()))
    return R


def prendi(s, x):
    url = f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.acc.replace('-', '')}/{x.documento}"
    for k in range(5):
        try:
            r = s.get(url, headers=UA, timeout=90)
            if r.status_code == 200: return r.text
            if r.status_code == 404: return None
        except requests.RequestException: pass
        time.sleep(5 * 2 ** k)
    return None


def lavora(k, d):
    fatti = {a for f in D.glob(f"pezzo_{k}_*.parquet") for a in pd.read_parquet(f, columns=["acc"]).acc}; d = d[~d.acc.isin(fatti)]; n = len(list(D.glob(f"pezzo_{k}_*.parquet")))
    s, R, V, prima = requests.Session(), [], [], 0.0
    def salva():
        nonlocal R, V, n
        if R: pd.DataFrame(V, columns=["cik", "acc", "utc", "testo"]).to_parquet(TESTI / f"testi_{k}_{n:04d}.parquet", compression="zstd", compression_level=12); V = []
        if R: pd.DataFrame(R, columns=["cik", "acc", "utc", "parte", "n", "parole", "conti"]).to_parquet(D / f"pezzo_{k}_{n:04d}.parquet", compression="zstd"); n += 1; R = []
    for i, x in enumerate(d.itertuples()):
        time.sleep(max(0.0, PAUSA - (time.time() - prima))); prima = time.time(); p = prendi(s, x)
        if p is None:
            with open(D / f"errori_{k}.csv", "a") as f: f.write(f"{x.cik},{x.acc},{x.documento}\n")
            continue
        t = testo_a_righe(p); R += righe(x, t); V.append((x.cik, x.acc, x.utc, t))
        if len(R) >= 4 * BLOCCO: salva()
        if i % 500 == 0: print(time.strftime("%H:%M"), "processo", k, i, "su", len(d), flush=True)
    salva(); print("processo", k, "finito", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "2014": D, TESTI = DATI / "bilanci2_2014", DATI / "bilanci_testi_2014"
    D.mkdir(parents=True, exist_ok=True); TESTI.mkdir(exist_ok=True); d = elenco("2014-01-01", "2015-01-01") if sys.argv[1] == "2014" else elenco(); print("documenti", len(d), "società", d.cik.nunique(), flush=True)
    if sys.argv[1] == "prova":
        s = requests.Session()
        for x in d.sample(int(sys.argv[2]), random_state=25).itertuples():
            t0 = time.time(); p = prendi(s, x); t1 = time.time(); r = righe(x, testo_a_righe(p)) if p else []
            print(x.cik, x.utc.date(), x.documento[:30], "pagina MB", round(len(p or "") / 1e6, 1), "parole", {a[3]: a[4] for a in r}, "s", round(t1 - t0, 1), round(time.time() - t1, 1), "KB", sum(len(a[5]) + len(a[6]) for a in r) // 1024, flush=True); time.sleep(.3)
    else:
        P = [Process(target=lavora, args=(k, d.iloc[k::PROCESSI])) for k in range(PROCESSI)]
        for p in P: p.start()
        for p in P: p.join()
        print("finito", sum(len(pd.read_parquet(f, columns=["acc"])) for f in D.glob("pezzo_*.parquet")) // 4)
