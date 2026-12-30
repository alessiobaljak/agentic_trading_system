"""Prova 237, dati (solo lettura da data.alpaca.markets, al massimo circa 90 richieste al minuto, niente dopo il 2024).
Uso: python3 -m stock.ricerca.prova_237.scarica mensili | giornalieri
mensili: barre mensili grezze di ogni simbolo di simboli_noti(), anno per anno, col simbolo com'era il 31/12 (asof): somma dei dollari per scegliere i candidati.
giornalieri: barre giornaliere grezze e «all» dei candidati (i primi 90 di ogni anno per dollari), con lo stesso asof."""
import sys, time
import pandas as pd, requests
from stock.ricerca.dati_comuni import DATI, elenco_titoli
from stock.ricerca.simboli import simboli_noti

P = DATI / "p237"; ANNI = range(2016, 2024); CANDIDATI = 90
_ultima = [0.0]


def barre(simboli, intervallo, inizio, fine, asof, adj):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": inizio, "end": fine, "asof": asof, "limit": 10000, "adjustment": adj, "feed": "sip"}
        if pagina: par["page_token"] = pagina
        time.sleep(max(0, _ultima[0] + 0.67 - time.time())); _ultima[0] = time.time()
        try: r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        except requests.RequestException: time.sleep(5); continue
        if r.status_code == 429 or r.status_code >= 500: time.sleep(10); continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1: return []
            m = len(simboli) // 2
            return barre(simboli[:m], intervallo, inizio, fine, asof, adj) + barre(simboli[m:], intervallo, inizio, fine, asof, adj)
        r.raise_for_status(); j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw")) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina: return righe


COL = ["simbolo", "giorno", "o", "h", "l", "c", "v", "vw"]


def mensili():
    S = simboli_noti(); print(len(S), "simboli", flush=True)
    for y in ANNI:
        f = P / f"mesi_{y}.csv.gz"
        if f.exists(): continue
        R = []
        for i in range(0, len(S), 100): R += barre(S[i:i + 100], "1Month", f"{y}-01-01", f"{y}-12-31", f"{y}-12-31", "raw")
        pd.DataFrame(R, columns=COL).to_csv(f, index=False); print(y, len(R), flush=True)


def candidati(y):
    """I primi CANDIDATI del 2016+ per dollari (mensili), senza doppioni (stessa società sotto due simboli: barre identiche) e senza fondi."""
    from stock.ricerca.prova_237.fondi import e_fondo
    d = pd.read_csv(P / f"mesi_{y}.csv.gz", keep_default_na=False, na_values={"vw": [""]})
    d["dollari"] = d.v * d.vw.fillna(d.c)
    g = d.groupby("simbolo").agg(dollari=("dollari", "sum"), mesi=("giorno", "size"), chi=("v", "sum"), ult=("c", "last"))
    attivi = set(elenco_titoli().query("stato=='active'").simbolo)
    g["attivo"] = g.index.isin(attivi)
    g = g.sort_values(["dollari", "attivo"], ascending=False)
    g = g[~g.duplicated(["chi", "ult", "mesi"])]
    return [s for s in g.index if not e_fondo(s)][:CANDIDATI]


def giornalieri():
    for y in ANNI:
        f = P / f"giorni_{y}.parquet"
        if f.exists(): continue
        S = candidati(y); T = []
        for adj in ("raw", "all"):
            R = []
            for i in range(0, len(S), 10): R += barre(S[i:i + 10], "1Day", "2016-01-01", "2024-12-31", f"{y}-12-31", adj)
            T.append(pd.DataFrame(R, columns=COL).drop(columns="vw").assign(tipo=adj))
        pd.concat(T).to_parquet(f); print(y, len(S), len(T[0]), flush=True)


if __name__ == "__main__":
    {"mensili": mensili, "giornalieri": giornalieri}[sys.argv[1]]()
