"""Prova 215: percorsi, chiamate di lettura (dati Alpaca e SEC), candidati."""
import glob, re, time
from pathlib import Path
import numpy as np, pandas as pd, requests

R = Path("/home/user/agentic_trading_system/stock/ricerca"); DATI = R / "dati"; D = DATI / "p215"; QUI = R / "prova_215"; RIS = QUI / "risultati"
NY = "America/New_York"; FINE = pd.Timestamp("2024-12-31"); UA = {"User-Agent": "ricerca-azioni/1.0"}


def alpaca(par):
    for t in range(8):
        time.sleep(0.7)
        try: r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code in (429, 500, 502, 503, 504): time.sleep(10); continue
        return r
    raise RuntimeError("Alpaca non risponde")


def barre(S, scala, inizio, adj):
    """Barre di piu' simboli; i simboli rifiutati (400) si isolano dividendo il gruppo."""
    righe, pagina = [], None
    while True:
        par = dict(symbols=",".join(S), timeframe=scala, start=inizio, end="2024-12-31", limit=10000, adjustment=adj, feed="sip")
        if pagina: par["page_token"] = pagina
        r = alpaca(par)
        if r.status_code == 400:
            if len(S) == 1: return []
            m = len(S) // 2; return barre(S[:m], scala, inizio, adj) + barre(S[m:], scala, inizio, adj)
        r.raise_for_status(); j = r.json()
        for s, L in (j.get("bars") or {}).items(): righe += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw", b["c"])) for b in L]
        pagina = j.get("next_page_token")
        if not pagina: return righe


def fondi():
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    n = t.set_index("simbolo").nome.astype(str)
    rx = (r"\bETFs?\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b")
    m = n.str.contains(rx, case=False, regex=True)
    az = n.str.contains("Common Stock", case=False) & ~n.str.contains(r"\bFunds?\b|\bETFs?\b|\bETN\b", case=False, regex=True)
    altri = n.str.contains(r"(?:Gold|Silver|Bitcoin|Ethereum|Commodity|Oil|Natural Gas|Currency).*(?:Trust|Fund|Shares)|Grayscale|United States .* Fund|SPDR Gold", case=False, regex=True)
    return set(n[(m & ~az) | altri].index) | {"SPY", "QQQ", "IWM", "DIA"}


def cache_file(s, t):
    for p in (DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{t}.csv.gz", D / "barre" / f"{s}_{t}.csv.gz"):
        if p.exists(): return p
    return None
