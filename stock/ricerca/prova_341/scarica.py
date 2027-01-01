"""Prova 341: barre al minuto (un file al giorno, si riprende da dove si era) e aste di chiusura. Al massimo 15 richieste al minuto.
Uso: python3 -m stock.ricerca.prova_341.scarica minuti | aste <file dei simboli>. Diario in dati/p341/scarico.log."""
import sys, time
from pathlib import Path
import pandas as pd, requests

P = Path(__file__).resolve().parents[1] / "dati" / "p341"; PASSO = 4.1; NY = "America/New_York"
_ultima = [0.0]


def diario(*a):
    with open(P / "scarico.log", "a") as f: f.write(time.strftime("%Y-%m-%d %H:%M:%S ", time.gmtime()) + " ".join(map(str, a)) + "\n")


def chiedi(via, par):
    for t in range(12):
        time.sleep(max(0.0, _ultima[0] + PASSO - time.time())); _ultima[0] = time.time()
        try: r = requests.get("https://data.alpaca.markets/" + via, params=par, timeout=90)
        except requests.RequestException: time.sleep(20); continue
        if r.status_code in (429, 500, 502, 503, 504): diario("stato", r.status_code); time.sleep(30); continue
        return r
    raise RuntimeError("Alpaca non risponde")


def pagine(via, chiave, simboli, par):
    """Righe (simbolo, dato) di tutte le pagine; un simbolo rifiutato si isola e si salta."""
    R, tok = [], None
    while True:
        p = dict(par, symbols=",".join(simboli), limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        r = chiedi(via, p)
        if r.status_code == 400 and not tok:
            if len(simboli) == 1: diario("rifiutato", simboli[0]); return []
            m = len(simboli) // 2; return pagine(via, chiave, simboli[:m], par) + pagine(via, chiave, simboli[m:], par)
        r.raise_for_status(); j = r.json()
        for s, L in (j.get(chiave) or {}).items(): R += [(s, x) for x in L]
        tok = j.get("next_page_token")
        if not tok: return R


def minuti():
    x = pd.read_parquet(P / "candidati.parquet"); (P / "barre").mkdir(exist_ok=True)
    giorni = x.groupby("giorno").simbolo.agg(lambda s: sorted(set(s) | {"SPY"}))
    t0 = time.time(); fatti = 0
    for g, S in giorni.items():
        f = P / "barre" / f"{g:%Y-%m-%d}.parquet"
        if f.exists(): continue
        i, z = ((g + pd.Timedelta(h)).tz_localize(NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for h in ("9h30min", "15h59min"))
        R = pagine("v2/stocks/bars", "bars", S, dict(timeframe="1Min", start=i, end=z, adjustment="raw"))
        d = pd.DataFrame([(s, b["t"], b["o"], b["l"], b["c"], b["v"], b.get("vw", b["c"])) for s, b in R], columns=["sim", "t", "o", "l", "c", "v", "vw"])
        d["t"] = pd.to_datetime(d.t, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
        d.to_parquet(f.with_suffix(".tmp"), index=False, compression="zstd"); f.with_suffix(".tmp").rename(f); fatti += 1
        if fatti % 100 == 0: diario("giorni fatti", len(list((P / "barre").glob("*.parquet"))), "su", len(giorni), "secondi", int(time.time() - t0))
    diario("FINITO minuti", len(giorni))


def aste(file_simboli):
    S = Path(file_simboli).read_text().split(); (P / "aste").mkdir(exist_ok=True)
    for k in range(0, len(S), 25):
        f = P / "aste" / f"{k:05d}_{S[k]}.parquet"
        if f.exists(): continue
        R = []
        for s, r in pagine("v2/stocks/auctions", "auctions", S[k:k + 25], dict(start="2016-01-01", end="2024-12-31T23:59:00Z")):
            c = [y for y in (r.get("c") or []) if y.get("p", 0) > 0 and y["t"][:10] == r["d"]]
            if c: R.append((s, r["d"], max(c, key=lambda y: y.get("s", 0))["p"]))
        d = pd.DataFrame(R, columns=["sim", "g", "ch"]); d["g"] = pd.to_datetime(d.g)
        d.to_parquet(f, index=False, compression="zstd"); diario("aste blocco", k, "di", len(S), "righe", len(d))
    diario("FINITO aste")


if __name__ == "__main__":
    minuti() if sys.argv[1] == "minuti" else aste(sys.argv[2])
