"""Prova 131: scarico. Elenco (Alpaca attivi e inattivi + DoltHub symbol), operazioni societarie, barre giornaliere grezze (asof=-).
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_131/scarica.py
Le chiavi di Alpaca le mette il proxy. Di sviluppo: niente dopo il 31/12/2024."""
import json, re, sys, time
from pathlib import Path
import pandas as pd, requests

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca import vault

DATI = QUI / "dati"
FINE = "2024-12-31"
CERCA = r"Acquisition|Capital Corp|Merger"
HOLD = r"Holdings Corp"
NON = r"\bUnits?\b|\bRights?\b|\bWarrants?\b|Preferred|\bNotes?\b|Debenture|Depositary|\bETF\b|\bFund\b"
TIPI = "name_change,forward_split,reverse_split,unit_split,cash_merger,stock_merger,stock_and_cash_merger,redemption,worthless_removal,cash_dividend,spin_off,stock_dividend"


def get(url, par):
    for t in range(8):
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5 * (t + 1)); continue
        if r.status_code == 400:
            return None
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("troppi tentativi " + url)


def dolt():
    """Pagina per pagina con salvataggio (DoltHub e' lento): riparte da dove era arrivato."""
    f = DATI / "dolt_symbol.csv"
    fatto = DATI / "dolt_symbol.finito"
    while not fatto.exists():
        ultimo = pd.read_csv(f, dtype=str, keep_default_na=False)["act_symbol"].iloc[-1] if f.exists() else ""
        # tutta la tabella (il filtro nella richiesta va in scadenza): il filtro sui nomi si fa in locale
        q = f"select act_symbol, security_name, listing_exchange, last_seen from symbol where act_symbol > '{ultimo}' order by act_symbol limit 1000"
        j = None
        for t in range(10):
            try:
                r = requests.get("https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master", params={"q": q}, timeout=180)
                if r.status_code == 200 and r.json().get("query_execution_status") in ("Success", "RowLimit"):
                    j = r.json(); break
                print("dolt", r.status_code, r.text[:200], flush=True)
            except requests.RequestException as e:
                print("dolt", repr(e)[:200], flush=True)
            time.sleep(10)
        assert j is not None, "DoltHub non risponde"
        if not j["rows"]:
            fatto.write_text("ok"); break
        pd.DataFrame(j["rows"]).to_csv(f, mode="a", header=not f.exists(), index=False)
        print("dolt", len(j["rows"]), j["rows"][-1]["act_symbol"], j["query_execution_status"], flush=True)
    return pd.read_csv(f, dtype=str, keep_default_na=False)


def alpaca_elenco():
    righe = []
    for s in ("active", "inactive"):
        f = DATI / f"assets_{s}.json"
        if not f.exists():
            f.write_text(json.dumps(get("https://paper-api.alpaca.markets/v2/assets", {"status": s, "asset_class": "us_equity"})))
        for a in json.loads(f.read_text()):
            righe.append({"simbolo": a["symbol"], "nome": a.get("name") or "", "borsa": a.get("exchange"), "stato": s})
    return pd.DataFrame(righe)


def nome_adatto(n):
    if re.search(NON, n, re.I):
        return False
    if re.search(CERCA, n, re.I):
        return True
    return bool(re.search(HOLD, n, re.I) and re.search(r"Class A", n, re.I))


def candidati():
    a = alpaca_elenco().assign(fonte="alpaca")
    d = dolt().rename(columns={"act_symbol": "simbolo", "security_name": "nome", "listing_exchange": "borsa"}).assign(fonte="dolt")
    t = pd.concat([a[["simbolo", "nome", "borsa", "fonte"]], d[["simbolo", "nome", "borsa", "fonte"]]])
    t = t[t["nome"].map(nome_adatto)]
    # la borsa NON si filtra: Alpaca segna «OTC» molte societa' poi uscite dal listino (REGOLE: nessun filtro di borsa)
    # solo simboli di forma normale; unita', diritti e warrant di Nasdaq hanno 5 lettere che finiscono per U, R, W
    t = t[t["simbolo"].str.fullmatch(r"[A-Z]{1,5}(\.A)?")]
    t = t[~t["simbolo"].str.fullmatch(r"[A-Z]{4}[URW]")]
    g = t.groupby("simbolo").agg(nome=("nome", "first"), fonti=("fonte", lambda x: "+".join(sorted(set(x))))).reset_index()
    g.to_csv(DATI / "candidati.csv", index=False)
    return g


def operazioni(fine, cartella):
    f = cartella / "operazioni.json"
    if f.exists():
        return json.loads(f.read_text())
    out = {}
    for anno in range(2016, int(fine[:4]) + 1):
        pagina = None
        while True:
            par = {"types": TIPI, "start": f"{anno}-01-01", "end": min(f"{anno}-12-31", fine), "limit": 1000}
            if pagina:
                par["page_token"] = pagina
            j = get("https://data.alpaca.markets/v1/corporate-actions", par)
            for k, v in (j.get("corporate_actions") or {}).items():
                out.setdefault(k, []).extend(v)
            pagina = j.get("next_page_token")
            if not pagina:
                break
    f.write_text(json.dumps(out))
    return out


def barre(simboli, inizio, fine, f):
    fatti = set(pd.read_csv(f, usecols=["simbolo"], dtype=str, keep_default_na=False)["simbolo"]) if f.exists() else set()
    resto = [s for s in simboli if s not in fatti]

    def lotto_barre(lotto):
        righe, pagina = [], None
        while True:
            par = {"symbols": ",".join(lotto), "timeframe": "1Day", "start": inizio, "end": fine, "limit": 10000,
                   "adjustment": "raw", "feed": "sip", "asof": "-"}
            if pagina:
                par["page_token"] = pagina
            j = get("https://data.alpaca.markets/v2/stocks/bars", par)
            if j is None:
                if len(lotto) == 1:
                    return []
                m = len(lotto) // 2
                return lotto_barre(lotto[:m]) + lotto_barre(lotto[m:])
            for s, bb in (j.get("bars") or {}).items():
                righe += [{"simbolo": s, "data": b["t"][:10], "close": b["c"], "volume": b["v"], "vwap": b.get("vw")} for b in bb]
            pagina = j.get("next_page_token")
            if not pagina:
                return righe

    for i in range(0, len(resto), 50):
        lotto = resto[i:i + 50]
        d = pd.DataFrame(lotto_barre(lotto), columns=["simbolo", "data", "close", "volume", "vwap"])
        d = d[d["data"] <= fine]
        vuoti = pd.DataFrame({"simbolo": [s for s in lotto if s not in set(d["simbolo"])]})
        pd.concat([d, vuoti]).to_csv(f, mode="a", header=not f.exists(), index=False)


def spy(fine, cartella):
    f = cartella / "yahoo_SPY.csv"
    if not f.exists():
        import yfinance as yf
        d = yf.download("SPY", start="2014-06-01", end=str((pd.Timestamp(fine) + pd.Timedelta(days=1)).date()), progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d.to_csv(f)


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    c = candidati()
    op = operazioni(FINE, DATI)
    barre(sorted(c["simbolo"]), "2016-01-01", FINE, DATI / "barre_raw.csv.gz")
    spy(FINE, DATI)
    b = pd.read_csv(DATI / "barre_raw.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
    b = b[b["data"] != ""]
    assert b["data"].max() <= FINE
    print("candidati", len(c), "con barre", b["simbolo"].nunique(), "righe", len(b))
    print({k: len(v) for k, v in op.items()})
