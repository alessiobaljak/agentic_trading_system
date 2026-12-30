"""Dai 13F ai panieri delle collegate di ogni mese (A/B e C). Scrive anche il controllo dei dati e il controllo delle unità. Nessun rendimento qui."""
import glob, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
import numpy as np, pandas as pd

def carica():
    S = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DATI / "d13f" / "*.sub.parquet"))]).drop_duplicates("acc", keep="last")
    H = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DATI / "d13f" / "*.parquet")) if not f.endswith((".sub.parquet", ".nomi.parquet"))]).drop_duplicates(["acc", "cusip"], keep="last")
    H = H[(H.q > 0) & (H.val > 0)].merge(S[["acc", "data", "periodo"]], on="acc")
    # unità del valore: migliaia prima del 3/1/2023, dollari dopo; poi il prezzo implicito contro la mediana degli altri
    H["val"] = H.val * np.where(H.data < pd.Timestamp("2023-01-03"), 1000.0, 1.0); H["lp"] = np.log10(H.val / H.q)
    H["scarto"] = H.lp - H.groupby(["cusip", "periodo"]).lp.transform("median")
    m = H.groupby("acc").scarto.median(); fatt = pd.Series(1.0, index=m.index); fatt[(m > 2.5) & (m < 3.5)] = 1e-3; fatt[(m < -2.5) & (m > -3.5)] = 1e3
    d = S.set_index("acc").data.reindex(m.index)
    unita = dict(depositi=int(len(m)), prima_2023=int((d < "2023-01-03").sum()), corretti_mille_volte_alti_prima=int(((fatt == 1e-3) & (d < "2023-01-03")).sum()), corretti_mille_volte_bassi_prima=int(((fatt == 1e3) & (d < "2023-01-03")).sum()),
                 corretti_alti_dopo=int(((fatt == 1e-3) & (d >= "2023-01-03")).sum()), corretti_bassi_dopo=int(((fatt == 1e3) & (d >= "2023-01-03")).sum()),
                 entro_un_fattore_2=round(float((m.abs() < np.log10(2)).mean()), 4))
    H["val"] = H.val * H.acc.map(fatt)
    return S, H[["acc", "cusip", "val", "q"]], unita

def main():
    S, H, unita = carica(); print("unità", unita, flush=True)
    U = pd.read_parquet(DATI / "universo.parquet"); F = pd.read_parquet(DATI / "ftd.parquet"); F["k"] = F.sim.str.replace(".", "", regex=False); F["cusip"] = F.cusip.str.upper()
    FK = {k: x[["g", "cusip"]] for k, x in F[F.k.isin({a.replace(".", "") for al in U.alias for a in al.split(",")})].groupby("k")}
    H = H[H.cusip.isin(set(F.cusip))]; per_acc = dict(tuple(H.groupby("acc")))
    S = S.sort_values(["data", "acc"]); risultati = {}; controllo = []
    orig = S[S.tipo == "13F-HR"]; em = S[S.tipo == "13F-HR/A"]
    cache = {}
    def stato(cik, periodo, o, e):
        """accessioni che formano il deposito di (gestore, trimestre) note a quel giorno: (base, aggiunte)"""
        k = (tuple(o), tuple(e))
        base = o[-1] if o else None; extra = []
        for acc, tipo in e:
            if tipo == "NEW HOLDINGS":
                if base: extra.append(acc)
            else: base, extra = acc, []
        return tuple([base] + extra) if base else ()
    mesi = sorted(U.s.unique())
    for n, s in enumerate(mesi):
        s = pd.Timestamp(s); u = U[U.s == s].reset_index(drop=True); N = len(u)
        cus = {}
        for i, r in u.iterrows():
            if isinstance(r.cusip, str): cus[r.cusip] = i
        for i, r in u.iterrows():                                      # altri CUSIP dello stesso simbolo negli ultimi 180 giorni
            for a in r.alias.split(","):
                y = FK.get(a.replace(".", ""))
                if y is not None:
                    for c in y[(y.g <= s) & (y.g > s - pd.Timedelta(days=180))].cusip.unique(): cus.setdefault(c, i)
        q = pd.Timestamp(s) + pd.offsets.QuarterEnd(0); q = q if q <= s else q - pd.offsets.QuarterEnd(1)
        qq = [q - pd.offsets.QuarterEnd(k) for k in range(5)]
        O, E = {}, {}
        x = orig[(orig.data <= s) & (orig.periodo.isin(qq))]
        for r in x.itertuples(): O.setdefault((r.cik, r.periodo), []).append(r.acc)
        x = em[(em.data <= s) & (em.periodo.isin(qq))]
        for r in x.itertuples(): E.setdefault((r.cik, r.periodo), []).append((r.acc, r.emenda))
        A = {k: stato(*k, O.get(k, []), E.get(k, [])) for k in set(O) | set(E)}; A = {k: v for k, v in A.items() if v}
        ultimo = {}
        for cik, p in A:
            if (s - p).days <= 140 and (cik not in ultimo or p > ultimo[cik]): ultimo[cik] = p
        def posizioni(chiavi):
            P = [per_acc[a].assign(cik=cik) for cik, p in chiavi for a in A.get((cik, p), ()) if a in per_acc]
            if not P: return pd.DataFrame(columns=["cik", "i", "val", "q"])
            d = pd.concat(P); d["i"] = d.cusip.map(cus); d = d.dropna(subset=["i"]); d["i"] = d.i.astype(int)
            return d.groupby(["cik", "i"], as_index=False)[["val", "q"]].sum()
        ora = posizioni(list(ultimo.items())); conta = ora.groupby("cik").size(); utili = conta[(conta >= 20) & (conta <= 200)].index
        ora = ora[ora.cik.isin(utili)]
        prima = posizioni([(c, ultimo[c] - pd.offsets.QuarterEnd(1)) for c in utili])
        risultati[s] = dict(ora=ora, prima=prima, periodo={c: ultimo[c] for c in utili})
        abbinati = u.cusip.notna(); in13f = u.index.isin(set(ora.i))
        controllo.append(dict(s=s, gestori_noti=len(ultimo), gestori_utili=len(utili), quota_scambi_con_cusip=float(u.dol[abbinati].sum() / u.dol.sum()), quota_scambi_con_cusip_in_13f=float(u.dol[in13f].sum() / u.dol.sum()), quota_titoli_con_settore=float(u.sic2.notna().mean())))
        if n % 12 == 0: print(s.date(), controllo[-1]["gestori_utili"], round(controllo[-1]["quota_scambi_con_cusip_in_13f"], 3), flush=True)
    pd.to_pickle(risultati, DATI / "posizioni.pkl"); c = pd.DataFrame(controllo); c.to_csv(QUI / "controllo_dati.csv", index=False); pd.Series(unita).to_csv(QUI / "controllo_unita.csv", header=False)
    ok = bool((c.quota_scambi_con_cusip_in_13f >= .9).all() and (c.gestori_utili >= 100).all())
    print("minimi: utili", c.gestori_utili.min(), "cusip", round(c.quota_scambi_con_cusip.min(), 4), "cusip in 13F", round(c.quota_scambi_con_cusip_in_13f.min(), 4), "CONTROLLO", "PASSA" if ok else "FALLISCE")

if __name__ == "__main__":
    main()
