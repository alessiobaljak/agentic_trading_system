"""Prova 356: scarico dei 424B5 della SEC. Si riprende da dove era (vedi SCARICO.md). Nessun prezzo successivo a un evento, nessun rendimento.
Passo 1: indici trimestrali 2015-2024 (solo le righe 424B5). Passo 2: candidati 2016-2024 (prezzo, scambi, settore noto). Passo 3: lettura dei candidati.
Passo 4: per le societa' con un programma, tutti i loro 424B5 dei 365 giorni prima. Al massimo una richiesta ogni 2 secondi."""
import fcntl, html, json, re, sys, time, urllib.error, urllib.request
from pathlib import Path
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.serie_complete import attacca_serie

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
P = D / "p356"
IDX, LETTI = P / "idx", P / "depositi.jsonl"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PASSO = 2.0
_ultima = [0.0]
TAG = re.compile(r"<[^>]+>")


def dico(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), *a, flush=True)


def prendi(url, quanti=None, tentativi=5):
    """Una richiesta alla SEC. 429 o 403: si aspetta almeno un minuto (di piu' se si ripete). 404: None subito."""
    for k in range(tentativi):
        time.sleep(max(0.0, _ultima[0] + PASSO - time.time()))
        _ultima[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as q:
                return (q.read(quanti) if quanti else q.read()).decode("latin-1")
        except urllib.error.HTTPError as e:
            dico("errore", e.code, url[-60:])
            if e.code == 404:
                return None
            time.sleep(90 * (k + 1) if e.code in (429, 403) else 15)
        except Exception as e:
            dico("errore", str(e)[:60], url[-60:])
            time.sleep(15)
    return None


def pulisci(g):
    return re.sub(r"\s+", " ", html.unescape(TAG.sub(" ", g))).lower()


def segnali(g):
    """Le condizioni 1 e 2 delle regole, sul testo senza marcatori (intestazione compresa, come negli script del conteggio)."""
    t = pulisci(g)
    cop = t[:25000]
    p1 = bool(re.search(r"at[- ]the[- ]market", cop)) and bool(re.search(r"(sales|distribution) agreement", cop))
    com = "common stock" in t[:8000] or "common shares" in t[:8000]
    liq = "liquidation preference" in t[:6000]
    sic = re.search(r"STANDARD INDUSTRIAL CLASSIFICATION:[^\[\n]*\[(\d{4})\]", g)
    acc = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", g)
    return dict(p1=p1, com=com, liq=liq, sic=int(sic.group(1)) if sic else None, acc=acc.group(1) if acc else None,
                testo=t[:10000] if p1 else "")


def indici():
    IDX.mkdir(parents=True, exist_ok=True)
    for a in range(2015, 2025):
        for q in range(1, 5):
            f = IDX / f"{a}q{q}.parquet"
            if f.exists():
                continue
            t = prendi(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.idx")
            if t is None:
                raise SystemExit("indice non scaricato, rilanciare")
            R = [(int(p[-3]), p[-2], p[-1]) for p in (x.split() for x in t.splitlines() if x.startswith("424B5 "))]
            x = pd.DataFrame(R, columns=["cik", "data", "file"])
            x["data"] = pd.to_datetime(x.data)
            x.to_parquet(f, index=False)
            dico("indice", a, q, len(x))
    return pd.concat([pd.read_parquet(f) for f in sorted(IDX.glob("*.parquet"))]).drop_duplicates(["cik", "file"])


def candidati(I):
    """424B5 del 2016-2024 di societa' con serie di prezzi, almeno 5 $ e 2 milioni al giorno alla seduta prima; fuori i settori noti 6000-6999 e 4900-4999."""
    f = P / "candidati.parquet"
    if f.exists():
        return pd.read_parquet(f)
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    b = b[(b.data <= "2024-12-31") & (b.dollari > 0)]
    prova = b.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((b.simbolo == "IBO") & (b.data < "2019-01-01"))
    b = b[~prova].sort_values(["col", "data"])
    b["dv"] = b.groupby("col").dollari.transform(lambda s: s.rolling(20, min_periods=20).mean())
    b = attacca_serie(b, L=pd.read_parquet(D / "legame_tutte.parquet")).dropna(subset=["cik"])
    b["cik"] = b.cik.astype("int64")
    b = b.sort_values(["data", "cik", "dv"], na_position="first").drop_duplicates(["cik", "data"], keep="last")
    i = I[I.data >= "2016-01-01"].sort_values("data")
    i["data"] = i.data.astype("datetime64[ns]")
    b["data"] = b.data.astype("datetime64[ns]")
    b["seduta"] = b.data
    m = pd.merge_asof(i, b, on="data", by="cik", allow_exact_matches=False, tolerance=pd.Timedelta(7, "D")).dropna(subset=["col"])
    dico("424B5 2016-2024:", len(i), "con serie:", len(m))
    m = m[(m.c_r >= 5) & (m.dv >= 2e6)]
    s = pd.read_csv(D / "sec_sic.csv").drop_duplicates("cik").set_index("cik").sic
    k = m.cik.map(s)
    m = m[~(k.between(6000, 6999) | k.between(4900, 4999))]
    m.to_parquet(f, index=False)
    dico("candidati:", len(m), "depositi diversi:", m.file.nunique())
    return m


def gia():
    R = {}
    if LETTI.exists():
        for x in LETTI.read_text().splitlines():
            try:
                r = json.loads(x)
            except ValueError:
                continue
            R[r["file"]] = r
    return R


def leggi(elenco, fatti, nome):
    """elenco: lista di file della SEC. Aggiunge una riga per ciascuno; i falliti si ritentano al prossimo giro."""
    mancano = [f for f in elenco if f not in fatti]
    dico(nome, "da leggere", len(mancano), "su", len(elenco))
    falliti = 0
    with LETTI.open("a") as w:
        for n, f in enumerate(mancano, 1):
            g = prendi("https://www.sec.gov/Archives/" + f, quanti=400_000)
            if g is None:
                falliti += 1
                continue
            r = dict(file=f, **segnali(g))
            w.write(json.dumps(r) + "\n")
            w.flush()
            fatti[f] = r
            if n % 200 == 0:
                dico(nome, n, "di", len(mancano), "falliti", falliti)
    return falliti


def programma(r):
    return r["p1"] and r["com"] and not r["liq"]


def precedenti(I, m, fatti):
    """I 424B5 dei 365 giorni prima di ogni candidato che e' un programma in un settore ammesso."""
    h = m[[f in fatti and programma(fatti[f]) and not (4900 <= (fatti[f]["sic"] or 0) <= 4999 or 6000 <= (fatti[f]["sic"] or 0) <= 6999) for f in m.file]]
    per = {c: x for c, x in I.groupby("cik")}
    out = []
    for r in h.itertuples():
        x = per[r.cik]
        out += list(x.file[(x.data < r.data) & (x.data >= r.data - pd.Timedelta(365, "D"))])
    return list(dict.fromkeys(out))


def main():
    P.mkdir(parents=True, exist_ok=True)
    blocco = open(P / "scarico.lock", "w")
    fcntl.flock(blocco, fcntl.LOCK_EX | fcntl.LOCK_NB)
    I = indici()
    m = candidati(I)
    fatti = gia()
    for giro in (1, 2, 3):
        a = leggi(list(dict.fromkeys(m.sort_values("data").file)), fatti, f"candidati giro {giro}")
        b = leggi(precedenti(I, m, fatti), fatti, f"precedenti giro {giro}")
        if a + b == 0:
            break
        time.sleep(120)
    dico("SCARICO FINITO letti", len(fatti), "falliti", a + b)


if __name__ == "__main__":
    main()
