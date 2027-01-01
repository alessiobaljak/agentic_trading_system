"""Prova 319: eventi (nessun rendimento), universo e serie. Uso: python3 -m stock.ricerca.prova_319.eventi"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_309.dati import prezzi

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"; D = DATI / "p319"
FINE = pd.Timestamp("2024-12-31")
FONDO = re.compile(r"\bETF\b|\bETN\b|\bFunds?\b|iShares|SPDR|ProShares|Direxion|Vanguard|\b[23]X\b|Acquisition Corp|Acquisition Co\b|Acquisition Company|Blank Check|Preferred|Warrants?\b|Notes due", re.I)


def universo():
    """Tavole giorni x serie, il legame senza fondi e veicoli, e la maschera prezzo e scambi alla vigilia."""
    T, nome = prezzi(); K = T["c_a"].index; cols = np.array(T["c_a"].columns)
    med = T["dollari"].fillna(0).rolling(20, min_periods=20).median()
    ok = ((T["c_r"] >= 5) & (med >= 2e6)).to_numpy()
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    brutti = {s for s, n in tit.items() if FONDO.search(n)}
    veicoli = set()
    for r in (D / "documenti.jsonl").open():
        x = json.loads(r)
        if x["sic"] == "6770": veicoli.add(x["cik"])
    s309 = pd.read_parquet(DATI / "p309" / "societa.parquet", columns=["cik", "settore"]); veicoli |= set(s309.cik[s309.settore == "6770"])
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); L = L[~L.simbolo.isin(brutti) & L.col.isin(cols)].copy()
    ind = {c: i for i, c in enumerate(cols)}; L["j"] = L.col.map(ind)
    return dict(T=T, K=K, cols=cols, nome=nome, med=med.to_numpy(), ok=ok, L=L, veicoli=veicoli)


def serie(G, cik, v):
    L = G["L"]; g = G["K"][v]
    x = L[(L.cik == cik) & (L.da <= g) & (L.a >= g)]
    j = [int(k) for k in x.j if G["ok"][v, int(k)]]
    return max(j, key=lambda k: G["med"][v, k]) if j else None


def eventi(G):
    K = G["K"]; R = []; n = dict(con_documento_valido=0, ora_mancante=0, veicolo=0, fuori_universo=0, dopo_il_2024=0)
    for r in (D / "documenti.jsonl").open():
        x = json.loads(r)
        buoni = [d for d in x["docs"] if d["stato"] == "ok"]
        if not buoni: continue
        n["con_documento_valido"] += 1
        if x["cik"] in G["veicoli"]: n["veicolo"] += 1; continue
        ore = [d["ora"] for d in buoni if d["ora"]]
        if ore:
            u = pd.Timestamp(min(ore))
            u = u.tz_localize("UTC") if u.tzinfo is None else u
            ny = u.tz_convert("America/New_York").tz_localize(None)
        else:
            n["ora_mancante"] += 1; ny = pd.Timestamp(x["data"]) + pd.Timedelta(hours=23)
        giorno = ny.normalize() + pd.Timedelta(days=int(ny.hour * 60 + ny.minute >= 570))
        t = int(K.searchsorted(giorno))
        if giorno > FINE or t >= len(K): n["dopo_il_2024"] += 1; continue
        j = serie(G, x["cik"], t - 1)
        if j is None: n["fuori_universo"] += 1; continue
        R.append(dict(t=t, data=K[t], cik=x["cik"], j=j, col=G["cols"][j], simbolo=G["nome"][G["cols"][j]], nome=x["nome"], dieci=not any(d["radice"] == "8-K" for d in buoni), med=G["med"][t - 1, j]))
    return pd.DataFrame(R).sort_values(["t", "med"], ascending=[True, False]).reset_index(drop=True), n


if __name__ == "__main__":
    G = universo(); E, n = eventi(G)
    E.to_csv(QUI / "eventi.csv", index=False); (QUI / "conteggi_eventi.json").write_text(json.dumps(n))
    print(n, "eventi", len(E), "solo 10-Q/10-K", int(E.dieci.sum())); print(E.data.dt.year.value_counts().sort_index().to_dict())
