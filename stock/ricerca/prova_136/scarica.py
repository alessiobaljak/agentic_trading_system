"""Prova 136: scarico. Elenco simboli, barre Alpaca (asof = giorno d'acquisto), elenco fondi chiusi e prezzi Yahoo. Niente dopo il 31/12/2024.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_136.scarica   (dalla radice). Le chiavi di Alpaca le mette il proxy."""
import json, re, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
P131 = QUI.parent / "prova_131" / "dati"
FINE = "2024-12-31"
SIMBOLO = r"[A-Z]{1,5}(\.[A-Z])?"
NON_AZIONE = (r"\bETFs?\b|\bETNs?\b|\bETF|Exchange.Traded|\bFunds?\b|iShares|SPDR|ProShares|Direxion|VanEck|Vanguard|\bInvesco\b(?!.*Mortgage)|"
              r"PowerShares|iPath|VelocityShares|WisdomTree|Global X|First Trust|\b[23]X\b|Leveraged|\bDaily\b|Warrants?\b|\bRights?\b|Preferred|"
              r"\bPfd\b|\bNotes?\b|Debenture|\bdue 2\d{3}|(Income|Municipal|Term|Opportunit\w+|Credit|Dividend|Bond|Equity) Trust|"
              r"(Acquisition|Merger|Capital) .*\bUnits?\b|NextShares|CONTRA")
NON_CEF = r"ETF|Exchange.Traded|iShares|SPDR|VanEck|NextShares|Rights|Notes|Bonds due|CONTRA|Taxable|Xtrackers"
_ultima = [0.0]


def get(url, par):
    for t in range(40):
        attesa = 0.32 - (time.time() - _ultima[0])
        if attesa > 0:
            time.sleep(attesa)
        _ultima[0] = time.time()
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(min(30, 3 + t)); continue
        if r.status_code == 400:
            return None
        r.raise_for_status()
        return r.json()
    raise RuntimeError("troppi tentativi " + url)


def elenco() -> pd.DataFrame:
    """simbolo, nome, fondo (1 = non azione): assets + DoltHub + tutti i simboli delle operazioni societarie."""
    righe = []
    for s in ("active", "inactive"):
        for a in json.loads((P131 / f"assets_{s}.json").read_text()):
            righe.append((a["symbol"], a.get("name") or "", a.get("exchange") or "", s))
    d = pd.read_csv(P131 / "dolt_symbol.csv", dtype=str, keep_default_na=False)
    righe += [(x.act_symbol, x.security_name, x.listing_exchange, "dolt") for x in d.itertuples()]
    op = json.loads((P131 / "operazioni.json").read_text())
    nome = {}
    for s, n, b, f in righe:
        nome.setdefault(s, n)
    for v in op.values():
        for e in v:
            for k in ("symbol", "old_symbol", "new_symbol", "acquiree_symbol", "acquirer_symbol", "source_symbol"):
                if e.get(k):
                    altro = e.get("new_symbol") if k == "old_symbol" else None
                    righe.append((e[k], nome.get(e[k]) or (nome.get(altro, "") if altro else ""), "", "operazioni"))
    t = pd.DataFrame(righe, columns=["simbolo", "nome", "borsa", "fonte"])
    t = t[t["simbolo"].str.fullmatch(SIMBOLO)]
    out = []
    for s, g in t.groupby("simbolo"):
        nomi = [n for n in g["nome"] if n]
        a = g[g["fonte"].isin(["active", "inactive"])]
        fondo = bool(nomi and re.search(NON_AZIONE, nomi[0], re.I)) or bool(len(a) and a["borsa"].iloc[0] in ("ARCA", "BATS"))
        out.append((s, nomi[0] if nomi else "", int(fondo), "+".join(sorted(set(g["fonte"])))))
    return pd.DataFrame(out, columns=["simbolo", "nome", "fondo", "fonti"])


def barre(simboli, agg, inizio, fine, asof):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": inizio, "end": fine, "limit": 10000,
               "adjustment": agg, "feed": "sip", "asof": asof}
        if pagina:
            par["page_token"] = pagina
        j = get("https://data.alpaca.markets/v2/stocks/bars", par)
        if j is None:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], agg, inizio, fine, asof) + barre(simboli[m:], agg, inizio, fine, asof)
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def salva(f, simboli, agg, inizio, fine, asof, lotto=200):
    assert pd.Timestamp(fine) <= vault.FINE_SVILUPPO
    if f.exists():
        return
    righe = []
    for i in range(0, len(simboli), lotto):
        righe += barre(simboli[i:i + lotto], agg, inizio, fine, asof)
    x = pd.DataFrame(righe, columns=["simbolo", "data", "chiusura", "volume"])
    assert not len(x) or x["data"].max() <= FINE
    x.to_csv(f, index=False)
    print(f.name, "chiesti", len(simboli), "con barre", x["simbolo"].nunique(), "righe", len(x), flush=True)


def leggi(f):
    return pd.read_csv(f, dtype={"simbolo": str, "data": str}, keep_default_na=False)


def yahoo(simboli, cartella=DATI):
    import yfinance as yf
    for s in simboli:
        f = cartella / f"yahoo_{s}.csv"
        if f.exists():
            continue
        d = None
        for t in range(3):
            d = yf.download(s, start="2015-12-01", end="2025-01-01", progress=False, auto_adjust=False)
            if d is not None and len(d):
                break
            time.sleep(2)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.rename(columns={"Adj Close": "AdjClose"})
        if len(d):
            d.index = pd.DatetimeIndex(d.index).tz_localize(None)
            d = vault.taglia(d)
        d.to_csv(f)


def calendario():
    if not (DATI / "yahoo_SPY.csv").exists():
        yahoo(["SPY", "IWM", "MUB"])
    return pd.DatetimeIndex(pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True).index)


def finestre(cal):
    """(nome, mese, anno, inizio anno, 6o ultimo, 5o ultimo, uscita 10, uscita 20)"""
    out = []
    for mese in ("dic", "giu"):
        m = 12 if mese == "dic" else 6
        for y in range(2016, 2024):
            g = cal[(cal.year == y) & (cal.month == m)]
            succ = cal[(cal.year == (y + 1 if m == 12 else y)) & (cal.month == (1 if m == 12 else 7))]
            out.append((f"{mese}{y}", mese, y, cal[cal.year == y][0], g[-6], g[-5], succ[9], succ[min(19, len(succ) - 1)]))
    return out


def universo_grezzo(cal, el, f1, sesto):
    """Dal primo passo (raw, 100 giorni): chiusura >= 5 e mediana in dollari a 63 giorni fra 1 e 20 milioni (doppioni ancora dentro)."""
    x = leggi(f1)
    x = x[x["volume"] > 0].copy()
    x["data"] = pd.to_datetime(x["data"])
    giorni = cal[cal <= sesto][-63:]
    x = x[x["data"].isin(giorni)].copy()
    x["dollari"] = x["chiusura"] * x["volume"]
    d = x.pivot_table(index="data", columns="simbolo", values="dollari").reindex(giorni).fillna(0.0)
    med = d.median()
    ultimo = x[x["data"] == sesto].set_index("simbolo")["chiusura"]
    fondi = set(el[el["fondo"] == 1]["simbolo"])
    return sorted(s for s in ultimo.index if ultimo[s] >= 5 and 1e6 <= med.get(s, 0) <= 2e7 and s not in fondi)


def main():
    DATI.mkdir(exist_ok=True)
    el = elenco()
    el.to_csv(DATI / "elenco.csv", index=False)
    print("simboli", len(el), "di cui non azioni", int(el["fondo"].sum()), flush=True)
    # elenco dei fondi chiusi: fissato dai nomi e salvato PRIMA dei prezzi
    fe = DATI / "elenco_cef.csv"
    if not fe.exists():
        c = el[el["nome"].str.contains(r"\bMuni", case=False, regex=True) & ~el["nome"].str.contains(NON_CEF, case=False, regex=True)
               & ~el["simbolo"].str.contains(r"\.")]
        c[["simbolo", "nome"]].to_csv(fe, index=False)
    cal = calendario()
    tutti = sorted(el[el["fondo"] == 0]["simbolo"])
    for nome, mese, y, primo, sesto, quinto, u10, u20 in finestre(cal):
        asof = str(quinto.date())
        f1 = DATI / f"p1_{nome}_raw.csv.gz"
        salva(f1, tutti, "raw", str(max(pd.Timestamp("2016-01-01"), sesto - pd.Timedelta(days=100)).date()), str(sesto.date()), asof)
        u = universo_grezzo(cal, el, f1, sesto)
        fine = str(min(pd.Timestamp(FINE), pd.Timestamp(y + 1, 1, 31) if mese == "dic" else pd.Timestamp(y, 7, 31)).date())
        for agg in ("raw", "split"):
            salva(DATI / f"a_{nome}_{agg}.csv.gz", u, agg, f"{y}-01-01", fine, asof, lotto=100)
    yahoo(list(pd.read_csv(fe, keep_default_na=False)["simbolo"]))
    print("fatto", flush=True)


if __name__ == "__main__":
    main()
