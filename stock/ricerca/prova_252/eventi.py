"""Prova 252: dagli avvisi letti (letti.csv) agli eventi validi. Ora di accettazione dalla pagina del deposito, società da legame(), prezzi da
dati/p176d_barre.parquet (barre corrette) o, se il simbolo manca, da Alpaca (dati/p252/barre). Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_252.eventi  ->  eventi.csv"""
import gzip, re, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.legame import legame, attacca
from stock.ricerca.rettifiche import correggi
from stock.ricerca.dati_comuni import NEW_YORK
from stock.ricerca.prova_252 import lettore
from stock.ricerca.prova_252.scarica_testi import scarica, pulisci, cartella

Q = Path(__file__).parent; D = Q.parent / "dati" / "p252"; (D / "indici").mkdir(exist_ok=True); (D / "barre").mkdir(exist_ok=True)
DATI = Q.parent / "dati"


def indice(cik, acc):
    """Pagina indice del deposito: ora di accettazione (New York) e documenti allegati."""
    f = D / "indici" / f"{acc}.htm"
    if not f.exists():
        f.write_text(scarica(cartella(cik, acc) + acc + "-index.htm"), encoding="utf-8")
    h = f.read_text(encoding="utf-8")
    m = re.search(r'Accepted</div>\s*<div class="info">([^<]+)<', h)
    doc = []
    for riga in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", h):
        c = re.findall(r"(?s)<td[^>]*>(.*?)</td>", riga)
        if len(c) >= 4:
            n = re.search(r'href="[^"]*/([^/"]+\.(?:htm|html|txt))"', c[2])
            if n:
                doc.append((re.sub(r"<[^>]+>", "", c[3]).strip(), n.group(1)))
    return (pd.Timestamp(m.group(1).strip()) if m else None), doc


def completa(L):
    """Per chi ha l'avviso ma non il prezzo (o la data) legge il documento principale e gli allegati 99 dello stesso deposito."""
    for i, x in L[L.stato.isin(["senza prezzo", "senza data"])].iterrows():
        g = D / "testi" / f"{x.acc}__{x.documento}.txt.gz"
        with gzip.open(g, "rt", encoding="utf-8") as h:
            primo = h.read()
        if x.stato == "senza data" and len(primo) > 60000:
            continue
        _, doc = indice(x.cik, x.acc)
        for tipo, nome in doc:
            if not (tipo.startswith("EX-99") or tipo.startswith("8-K")):
                continue
            f = D / "testi" / f"{x.acc}__{nome}.txt.gz"
            if not f.exists():
                with gzip.open(f, "wt", encoding="utf-8") as h:
                    h.write(pulisci(scarica(cartella(x.cik, x.acc) + nome)))


def barre(sim):
    """Barre corrette e grezze di un simbolo che non è nella tavola grande, da Alpaca. Tavola con le colonne della tavola grande."""
    f = D / "barre" / f"{sim}.parquet"
    if not f.exists():
        parti = {}
        for agg in ("all", "raw"):
            R, tok = [], None
            while True:
                par = dict(symbols=sim, timeframe="1Day", start="2015-01-01", end="2024-12-31", limit=10000, adjustment=agg, feed="sip", **({"page_token": tok} if tok else {}))
                time.sleep(1.05)
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
                if r.status_code == 429:
                    time.sleep(5); continue
                if r.status_code == 400:
                    break
                r.raise_for_status(); j = r.json(); R += (j.get("bars") or {}).get(sim, []); tok = j.get("next_page_token")
                if not tok:
                    break
            parti[agg] = pd.DataFrame(R, columns=["t", "o", "c", "v", "vw"])
        a, g = parti["all"], parti["raw"]
        d = a.merge(g[["t", "c", "v", "vw"]], on="t", suffixes=("", "_r"))
        d = pd.DataFrame(dict(data=pd.to_datetime(d.t, utc=True).dt.tz_convert(NEW_YORK).dt.tz_localize(None).dt.normalize(), o_a=d.o, c_a=d.c, c_r=d.c_r, dollari=d.v_r * d.vw_r))
        d = d[(d.dollari > 0) & (d.data <= "2024-12-31")]
        if len(d):
            C = correggi(d.set_index("data")[["c_a"]].rename(columns={"c_a": sim}), d.set_index("data")[["o_a"]].rename(columns={"o_a": sim}))
            d["c_a"], d["o_a"] = C[0][sim].to_numpy(), C[1][sim].to_numpy()
        d.to_parquet(f)
    return pd.read_parquet(f)


_grande = {}


def serie(sim, giorno):
    """La serie del simbolo nei giorni attorno al deposito: dalla tavola grande (il pezzo che copre quel giorno) o da Alpaca."""
    if "t" not in _grande:
        t = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "dollari"])
        _grande["t"] = t[t.dollari > 0]; _grande["g"] = dict(tuple(_grande["t"].groupby("simbolo", sort=False)))
    x = _grande["g"].get(sim)
    if x is not None:
        for col, y in x.groupby("col"):
            y = y.sort_values("data")
            if y.data.iloc[0] < giorno <= y.data.iloc[-1] + pd.Timedelta(days=7):
                return y[["data", "o_a", "c_a", "c_r", "dollari"]].reset_index(drop=True), "tavola", col
    y = barre(sim)
    return y.sort_values("data").reset_index(drop=True), "alpaca", sim


def nomi():
    t = pd.read_csv(DATI / "titoli_alpaca.csv", dtype={"simbolo": str}, keep_default_na=False)
    return dict(zip(t.simbolo, t.nome))


NON_ORDINARIE = re.compile(r"(?i)\bETF\b|\bETN\b|\bFund\b|iShares|ProShares|Direxion|SPDR|Depositary|\bADRs?\b|\bADS\b|Preferred|Warrant|\bUnits?\b|Notes due|Debentures")


def main():
    L = pd.read_csv(D / "letti.csv")
    completa(L)
    lettore.main()
    L = pd.read_csv(D / "letti.csv")
    T = pd.read_csv(D / "trovati.csv")
    Lg = legame(); Lg = Lg[Lg.sim.astype(str).str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")]
    N = nomi()
    R = []
    for x in L[L.stato.isin(["avviso", "senza prezzo"])].itertuples():
        acc_ora, _ = indice(x.cik, x.acc)
        e = dict(acc=x.acc, cik=x.cik, societa=x.nome, modulo=x.form, documento=x.documento, accettato=acc_ora, rimborso=x.rimborso, prezzo_conv=x.prezzo_conv, modo=x.modo,
                 simbolo="", serie="", col="", chiusura_prima=np.nan, rapporto=np.nan, scambio20=np.nan, scarto="")
        R.append(e)
        if acc_ora is None:
            e["scarto"] = "senza ora di accettazione"; continue
        giorno = acc_ora.normalize(); dr = pd.Timestamp(x.rimborso)
        if giorno > pd.Timestamp("2024-12-31"):
            e["scarto"] = "dopo il 2024"; continue
        if not 10 <= (dr - giorno).days <= 90:
            e["scarto"] = "rimborso fuori da 10-90 giorni"; continue
        if pd.isna(x.prezzo_conv):
            e["scarto"] = "prezzo di conversione non ricavabile"; continue
        c = Lg[(Lg.cik == x.cik) & (Lg.da <= giorno) & (Lg.a >= giorno)].sim.unique()
        buoni = []
        for s in c:
            y, da_dove, col = serie(s, giorno)
            p = y[y.data < giorno]
            if len(p) and (giorno - p.data.iloc[-1]).days <= 7:
                buoni.append((p.dollari.tail(20).mean(), s, p, da_dove, col))
        if not buoni:
            e["scarto"] = "società senza serie di prezzi (legame)"; continue
        adv, s, p, da_dove, col = max(buoni, key=lambda z: z[0])
        chiusura = p.c_r.iloc[-1]
        e.update(simbolo=s, serie=da_dove, col=col, chiusura_prima=round(float(chiusura), 4), rapporto=round(float(chiusura / x.prezzo_conv), 4), scambio20=round(float(adv)))
        assert attacca(pd.DataFrame({"g": [giorno], "sim": [s]}), Lg).cik.iloc[0] == x.cik
        if NON_ORDINARIE.search(N.get(s, "")):
            e["scarto"] = "non azione ordinaria americana"
        elif chiusura / x.prezzo_conv < 1.15:
            e["scarto"] = "conversione non forzata (sotto 1,15)"
        elif chiusura < 5:
            e["scarto"] = "chiusura sotto 5 $"
        elif len(p) < 20 or adv < 2e6:
            e["scarto"] = "scambio sotto 2 milioni"
    E = pd.DataFrame(R).sort_values("accettato").reset_index(drop=True)
    ultimo = {}
    for i, e in E.iterrows():                                                     # un evento per società ogni 90 giorni (il primo)
        if e.scarto:
            continue
        if e.cik in ultimo and (e.accettato.normalize() - ultimo[e.cik]).days < 90:
            E.at[i, "scarto"] = "stessa società entro 90 giorni"
        else:
            ultimo[e.cik] = e.accettato.normalize()
    E["valido"] = E.scarto == ""
    E.to_csv(Q / "eventi.csv", index=False)
    print("depositi con avviso", len(E), "validi", int(E.valido.sum()))
    print(E.scarto.value_counts().to_dict())
    print("validi per anno", E[E.valido].accettato.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
