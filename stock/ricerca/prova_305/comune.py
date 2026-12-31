"""Prova 305: percorsi, sedute, pause, serie giornaliere, universo, richieste ad Alpaca (solo lettura dei dati, al massimo 40 al minuto). Nessun rendimento qui.
La scelta sulle pause sta in SCELTA_PAUSE.txt: `LUDP+M` (seconda nota della sessione)."""
import re, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca import serie_complete as SC

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_305")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p305"
FINE = pd.Timestamp("2024-12-31")
INIZIO = pd.Timestamp("2019-08-23")                     # primo passo (terza nota)
SC.BARRE, SC.LEGAME = D / "barre_tutte.parquet", D / "legame_tutte.parquet"
CORTE = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"}          # chiusura alle 13:00
_ultima = [0.0]


def scelta():
    f = QUI / "SCELTA_PAUSE.txt"
    s = f.read_text().split()[0] if f.exists() else ""
    if s not in ("LUDP", "LUDP+M"):
        raise SystemExit("manca la scelta sulle pause (SCELTA_PAUSE.txt: LUDP oppure LUDP+M), vedi AMBIGUITA.md punto A0")
    return s


def spy():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    s = s[s.index <= FINE]
    return s.pct_change()[s.index >= INIZIO]


def sedute():
    return spy().index


def pause(quali):
    """Tutte le righe delle cartelle (quali = 'LUDP' o 'M')."""
    cart = C / ("pause" if quali == "LUDP" else "pause_M")
    L = []
    for f in sorted(cart.glob("*.csv")):
        d = pd.read_csv(f, keep_default_na=False, dtype=str)
        if len(d):
            L.append(d.assign(g=pd.Timestamp(f.stem)))
    return pd.concat(L, ignore_index=True) if L else pd.DataFrame()


MERCATI = {"Nasdaq": "Q", "NYSE": "N", "NYSE American": "A", "NYSE Arca": "P", "Cboe BZX": "Z"}


def come_alpaca(s):
    """I simboli della borsa di New York («AGM A», «AI PRC») scritti come Alpaca («AGM.A», «AI$C»)."""
    s = s.strip().upper()
    s = re.sub(r" PR(?=[A-Z]?$)", "$", s)
    return re.sub(r" (?=[A-Z]+$)", ".", s)


def nudo(s):
    """Simbolo senza segni, per confrontare le due fonti: «AI PRC», «AI$C», «AI-C» -> AIC; unità «=» = «U»."""
    s = re.sub(r"[ .\-]PR(?=[A-Z]?$)", " ", s.strip().upper()).replace("=", "U")
    return re.sub(r"[^A-Z0-9]", "", s)


def pause_ny():
    d = pd.concat([pd.read_csv(f, keep_default_na=False, dtype=str) for f in sorted((C / "ny").glob("*.csv"))], ignore_index=True)
    d = d[d.Reason == "LULD pause"]
    return pd.DataFrame(dict(g=pd.to_datetime(d["Halt Date"]), IssueSymbol=d.Symbol.map(come_alpaca), IssueName=d.Name, Mkt=d.Exchange.map(MERCATI).fillna(""), HaltTime=d["Halt Time"],
                             ResumptionDate=d["Resume Date"], ResumptionTradeTime=d["NYSE Resume Time"]))


def pause_nasdaq():
    """Pausa di volatilità nell'archivio di Nasdaq: `LUDP` più `M` dei titoli non Nasdaq."""
    p, m = pause("LUDP"), pause("M")
    return pd.concat([p, m[m.Mkt != "Q"]] if len(m) else [p], ignore_index=True)


def pause_della_prova():
    """Primo passo (terza nota): solo dal 23/8/2019. 2016-2018 dall'archivio di Nasdaq, 2019-2024 dall'elenco della borsa di New York (seconda nota della sessione)."""
    if scelta() != "LUDP+M":
        raise SystemExit("la seconda nota chiede LUDP+M")
    n, y = pause_nasdaq(), pause_ny()
    return pd.concat([n[n.g < "2019-01-01"], y], ignore_index=True).query("g >= @INIZIO").reset_index(drop=True)


FONDI = re.compile(r"\bETFs?\b|\bETNs?\b|\bFunds?\b|\bFd\b|Exchange[- ]Traded|ProShares|Direxion|iShares|\bSPDR\b|PowerShares|VelocityShares|\biPath\b|MicroSectors|GraniteShares|"
                   r"WisdomTree|First Tr(ust)? .*(Index|AlphaDEX)|Global X|VanEck|\bInvesco\b.*(Shares|Portfolio|Trust)|\bWarrants?\b|\bWts?\b|\bRights?\b|\bUnits?\b|\bPreferred\b|\bPfd\b|\bNotes?\b|Debentures?", re.I)


def ordinaria(simbolo, nome, mercato):
    """Azione ordinaria dal nome e dal simbolo (AMBIGUITA.md, punto 14)."""
    if not re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", simbolo) or nome and FONDI.search(nome):
        return False
    if re.search(r"[$=+^\-]|\.(U|UN|WS|W|R|RT)$|\.WS", simbolo):
        return False
    return not (mercato == "Q" and len(simbolo) == 5 and simbolo[-1] in "WRUPONMZ")


def serie(giorni, tieni=None):
    """Barre giornaliere complete con correggi() sui titoli dell'elenco, solo le righe dei giorni chiesti. Colonne in più: k (corretto/grezzo) e, della riga prima della stessa serie,
    data_prima, c_r_prima, med_prima (mediana a 20 sedute degli scambi in dollari). Nomi di serie tenuti come categorie: la memoria resta sotto i 4 GB."""
    p = pd.read_parquet(SC.BARRE, columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"], read_dictionary=["col", "simbolo"], filters=[("data", ">=", pd.Timestamp("2018-06-01"))]).sort_values(["col", "data"], ignore_index=True)
    R = pd.read_csv(ELENCO, keep_default_na=False)
    for s in R.simbolo.unique():
        for col in p.col[p.simbolo == s].unique():
            i = p.index[p.col == col]
            x = p.loc[i].set_index("data")
            cc, oo = correggi(x[["c_a"]].rename(columns={"c_a": s}), x[["o_a"]].rename(columns={"o_a": s}))
            p.loc[i, "c_a"], p.loc[i, "o_a"] = cc[s].to_numpy(), oo[s].to_numpy()
    p["k"] = p.c_a / p.c_r
    p.drop(columns=["o_a", "c_a"], inplace=True)
    g = p.groupby("col", observed=True, sort=False)
    p["med_prima"] = g.dollari.rolling(20).median().reset_index(level=0, drop=True)
    stessa = p.col.cat.codes.eq(p.col.cat.codes.shift())
    p["med_prima"] = p.med_prima.shift().where(stessa)
    p["data_prima"] = p.data.shift().where(stessa)
    p["c_r_prima"] = p.c_r.shift().where(stessa)
    p = p[p.data.isin(giorni)]
    if tieni is not None:
        p = p[tieni(p)]
    return p.astype({"col": str, "simbolo": str}).reset_index(drop=True)


def adatta(p):
    """Filtro del giorno prima: prezzo grezzo almeno 3 $, mediana a 20 sedute degli scambi almeno 2 milioni, e la riga prima non più vecchia di 10 giorni."""
    return (p.c_r_prima >= 3) & (p.med_prima >= 2e6) & ((p.data - p.data_prima).dt.days <= 10)


def alpaca(percorso, par):
    """Tutte le pagine di una richiesta di dati. Al massimo 40 richieste al minuto; se risponde 429 aspetta e rallenta."""
    pagine, tok = [], None
    while True:
        p = dict(par, limit=10000, feed="sip", **({"page_token": tok} if tok else {}))
        for k in range(60):
            time.sleep(max(0.0, _ultima[0] + 1.6 - time.time()))
            _ultima[0] = time.time()
            try:
                r = requests.get("https://data.alpaca.markets/v2/stocks/" + percorso, params=p, timeout=90)
            except requests.RequestException:
                time.sleep(20); continue
            if r.status_code == 200:
                break
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(min(15 * (k + 1), 120)); continue
            raise RuntimeError(f"Alpaca {r.status_code} {r.text[:200]}")
        else:
            raise RuntimeError("Alpaca: troppi tentativi")
        j = r.json(); pagine.append(j); tok = j.get("next_page_token")
        if not tok:
            return pagine
