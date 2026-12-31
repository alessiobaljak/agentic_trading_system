"""Prova 296: universo, cedole legate alle serie, casi (nessun rendimento). Uso: python3 -m stock.ricerca.prova_296.casi"""
import numpy as np, pandas as pd

from stock.ricerca.serie_complete import barre, attacca_serie, pulito
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_296.dati import D, QUI, R, FINE

NOMI = (r"\bETF|\bETN|\bETP\b|\bFunds?\b|iShares|ProShares|Direxion|SPDR|Vanguard|WisdomTree|VanEck|Global X|First Trust|Closed.?End|"
        r"Preferred|Depositary|\bADRs?\b|\bADS\b|\bNotes\b|Debentures|Warrant|\bRights?\b|When.?Issued")


def calendario():
    s = pd.read_csv(R / "dati" / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-04") & (s.Date <= FINE)])


def cambia(cambi, s, t):
    """Il simbolo di oggi di chi si chiamava s il giorno t, seguendo i cambi successivi."""
    visti = 0
    while s in cambi and visti < 6:
        dopo = [(g, n) for g, n in cambi[s] if g >= t]
        if not dopo: break
        t, s = min(dopo); visti += 1
    return s


def main():
    K = calendario()
    b = barre(["col", "simbolo", "data", "c_r", "dollari"]); b = b[b.data.isin(set(K))]
    cambi = {}
    for r in pd.read_csv(D / "cambi_simbolo.csv", keep_default_na=False).itertuples():
        cambi.setdefault(r.old_symbol, []).append((pd.Timestamp(r.process_date), r.new_symbol))
    c = pd.read_parquet(D / "cedole.parquet")
    tot = len(c)
    # doppioni: per (simbolo, data) un importo uguale conta una volta, diversi si sommano; le estere fuori
    c = c[~c.foreign.astype(bool) & (c.rate > 0)]
    uni = c.drop_duplicates(["symbol", "ex_date", "rate"])
    g = uni.groupby(["symbol", "ex_date"])
    ev = g.rate.sum().rename("cassa").reset_index()
    spec = c[c.special.astype(bool)].drop_duplicates(["symbol", "ex_date", "rate"]).groupby(["symbol", "ex_date"]).rate.sum()
    ordi = c[~c.special.astype(bool)].drop_duplicates(["symbol", "ex_date", "rate"]).groupby(["symbol", "ex_date"]).rate.sum()
    ix = pd.MultiIndex.from_frame(ev[["symbol", "ex_date"]])
    ev["ordinaria"] = ordi.reindex(ix).fillna(0).to_numpy(); ev["speciale"] = spec.reindex(ix).fillna(0).to_numpy()
    ev = ev[ev.ex_date.isin(set(K))]
    ev["oggi"] = [cambia(cambi, s, t) for s, t in zip(ev.symbol, ev.ex_date)]
    # candidate: serie col simbolo di oggi (dal cambio) e col simbolo della cedola
    cand = pd.concat([ev.assign(simbolo=ev.oggi, via="cambio")[ev.oggi != ev.symbol], ev.assign(simbolo=ev.symbol, via="simbolo")])
    for suff in ("", "~x"):
        pass
    chiavi = b[["col", "simbolo", "data", "dollari"]].rename(columns={"data": "ex_date"})
    cand = cand.merge(chiavi, on=["simbolo", "ex_date"])
    cand = attacca_serie(cand, g="ex_date")
    m = moduli(); m["sim"] = m.sim.map({s: pulito(s) for s in m.sim.unique()})
    detti = {}
    for (s, k), x in m.groupby(["sim", "cik"]).data:
        detti.setdefault(s, []).append((k, x.min(), x.max()))
    largo = pd.Timedelta(400, "D")
    cand["conferma"] = [pd.notna(k) and any(k == k2 and a - largo <= t <= z + largo for k2, a, z in detti.get(pulito(s), []))
                        for s, t, k in zip(cand.symbol, cand.ex_date, cand.cik)]
    cand["ordine"] = np.where(cand.conferma, 0, 2) + np.where(cand.via == "cambio", 0, 1)
    cand = cand.sort_values(["symbol", "ex_date", "ordine", "dollari"], ascending=[True, True, True, False]).drop_duplicates(["symbol", "ex_date"])
    cand = cand.sort_values(["col", "ex_date", "ordine"]).drop_duplicates(["col", "ex_date"])
    legate = cand
    conta = dict(cedole_righe=tot, eventi_non_esteri=len(ev), con_serie=len(legate), confermate=int(legate.conferma.sum()), da_cambio=int((legate.via == "cambio").sum()))
    # universo per (serie, giorno t)
    cols = set(legate.col)
    x = b[b.col.isin(cols)]
    nome = x.groupby("col").simbolo.first()
    P = x.pivot(index="data", columns="col", values="c_r").reindex(K)
    V = x.pivot(index="data", columns="col", values="dollari").reindex(K)
    med = V.rolling(20, min_periods=10).median()
    prima, med2 = P.shift(2), med.shift(2)
    ok = (prima >= 5) & (med2 >= 5e6)
    u = ok.stack(); u = u[u].index.to_frame(index=False); u.columns = ["data", "col"]
    u["prima"] = prima.stack().reindex(pd.MultiIndex.from_frame(u[["data", "col"]])).to_numpy()
    u["med"] = med2.stack().reindex(pd.MultiIndex.from_frame(u[["data", "col"]])).to_numpy()
    u = attacca_serie(u)
    conta["coppie_prezzo_volume"] = len(u)
    u = u[u.cik.notna()].copy()
    u["simbolo"] = u.col.map(nome)
    # fondi: moduli da fondo oppure nome
    titoli = pd.read_csv(R / "dati" / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fc = set(pd.read_csv(D / "fondi_cik.csv").cik)
    per_modulo = u.cik.isin(fc)
    per_nome = u.simbolo.map(titoli).fillna("").str.contains(NOMI, case=False, regex=True)
    esclusi = u[per_modulo | per_nome].drop_duplicates("col")[["col", "simbolo", "cik"]].copy()
    esclusi["motivo"] = np.where(esclusi.cik.isin(fc), "modulo", "nome"); esclusi["nome"] = esclusi.simbolo.map(titoli)
    esclusi.to_csv(QUI / "fondi_esclusi.csv", index=False)
    u = u[~(per_modulo | per_nome)]
    conta["serie_fondi_fuori"] = len(esclusi)
    # frazionamenti e scorpori nel giorno t
    op = pd.read_csv(D / "operazioni.csv", keep_default_na=False)
    via = {(cambia(cambi, s, pd.Timestamp(g)), pd.Timestamp(g)) for s, g in zip(op.symbol, op.g)} | {(s, pd.Timestamp(g)) for s, g in zip(op.symbol, op.g)}
    rt = pd.read_csv(R / "rettifiche_sbagliate.csv", keep_default_na=False)
    via |= {(s, pd.Timestamp(g)) for s, g in zip(rt.simbolo, rt.giorno)} | {(cambia(cambi, s, pd.Timestamp(g)), pd.Timestamp(g)) for s, g in zip(rt.simbolo, rt.giorno)}
    u["spezzata"] = [(s, t) in via for s, t in zip(u.simbolo, u.data)]
    u = u.merge(legate.rename(columns={"ex_date": "data"})[["col", "data", "symbol", "cassa", "ordinaria", "speciale"]], on=["col", "data"], how="left")
    u[["cassa", "ordinaria", "speciale"]] = u[["cassa", "ordinaria", "speciale"]].fillna(0)
    casi_possibili = u[(u.cassa > 0)]
    conta["cedole_in_universo"] = len(casi_possibili); conta["di_cui_con_frazionamento"] = int(casi_possibili.spezzata.sum())
    u.to_parquet(D / "universo.parquet", index=False)
    z = casi_possibili[~casi_possibili.spezzata]
    v1 = z.ordinaria / z.prima >= 0.005
    v3 = v1 | (z.speciale / z.prima >= 0.02)
    conta["V1"] = int(v1.sum()); conta["V2"] = int((z.ordinaria / z.prima >= 0.01).sum()); conta["V3"] = int(v3.sum())
    serie = sorted(set(casi_possibili.col))
    conta["serie_da_scaricare"] = len(serie); conta["simboli_da_scaricare"] = int(nome.reindex(serie).nunique())
    pd.DataFrame({"col": serie, "simbolo": nome.reindex(serie).to_numpy()}).to_csv(D / "serie.csv", index=False)
    print(conta)


if __name__ == "__main__":
    main()
