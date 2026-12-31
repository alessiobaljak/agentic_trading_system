"""Prova 281, primo passo: universo, volume grezzo, rapporto mancate consegne / azioni scambiate. Nessun rendimento.
Uso: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_281.universo"""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_280.comune import D, C, FINE, sedute, aggregati, split
from stock.ricerca.prova_280.nomi import fondo, altro, estera
from stock.ricerca.prova_280.universo import bilanci, parole, date_ribilancio
from stock.ricerca.serie_complete import attacca_serie, barre, pulito

OUT = D / "p281"
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_281")


def volumi():
    """Volume grezzo (azioni) per (col, data)."""
    p = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "data", "c_orig", "c_r", "vw_a", "dollari", "v_a"])
    p = p[(p.v_a > 0) & (p.data <= FINE)]
    vw = (p.vw_a * p.c_r / p.c_orig).astype(float)
    vw = vw.where(vw > 0, p.c_r.astype(float))
    a = pd.DataFrame(dict(col=p.col, data=p.data, vol=p.dollari.astype(float) / vw))
    e = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "p272" / "giorni_*.parquet")))]).drop_duplicates(["sim", "g"])
    e = e[e.v > 0]
    b = pd.DataFrame(dict(col=e.sim + "~x", data=pd.to_datetime(e.g), vol=e.v.astype(float)))
    return pd.concat([a, b], ignore_index=True).drop_duplicates(["col", "data"])


def main():
    OUT.mkdir(exist_ok=True)
    K = sedute()
    b = barre(["col", "simbolo", "data", "c_r", "dollari"])
    b = b[b.data <= FINE]
    simboli = b.drop_duplicates("col").set_index("col").simbolo.to_dict()
    vita = b.groupby("col").data.max()
    D60 = b.pivot(index="data", columns="col", values="dollari").reindex(K).astype("float32")
    CR = b.pivot(index="data", columns="col", values="c_r").reindex(K).astype("float32")
    k = b[["col", "data"]].merge(volumi(), on=["col", "data"], how="left")
    del b
    senza_vol = float(k.vol.isna().mean())
    V = k.pivot(index="data", columns="col", values="vol").reindex(index=K, columns=D60.columns).astype("float32")
    del k
    conta = D60.notna().cumsum()
    media = D60.fillna(0).rolling(60).mean()
    _, forme = bilanci()
    nomi_alpaca = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    nomi_c = pd.read_parquet(C / "nomi_cusip.parquet"); nomi_c = dict(zip(nomi_c.cusip, nomi_c.nome))
    a = aggregati(); L = pd.read_parquet(C / "legame_cusip.parquet")[["cusip", "col"]]
    f = a.merge(L, on="cusip"); f["nome"] = f.cusip.map(nomi_c).fillna("")
    cusip_nome = f.drop_duplicates("col").set_index("col").nome.to_dict()
    ftd = f.groupby(["meta", "col"]).agg(q=("q", "sum"), giorni=("giorni", "first"), sim=("sim", "first"))
    fine_meta = a.drop_duplicates("meta").set_index("meta").fine.to_dict()
    S = {s: list(zip(g.g, g.molt)) for s, g in split().groupby("sim")}
    forme = forme.sort_values("accettato")
    info = forme.drop_duplicates("cik", keep="last").set_index("cik")
    annuali = forme[forme.form.str.match(r"(10-K|20-F|40-F)")]
    ann = {int(c): (g.accettato.to_numpy(), g.form.to_numpy()) for c, g in annuali.groupby("cik")}
    sic = info.sic.to_dict(); ragione = info["name"].to_dict()
    nomi_societa = {int(c): set().union(*[parole(n) for n in g["name"].unique()]) for c, g in forme.groupby("cik")}
    nomi_col = f[f.nome != ""].groupby("col").nome.unique().to_dict()
    legame = pd.read_parquet(D / "legame_serie.parquet")
    U, fondi_tolti, scartate = [], {}, {}
    for r, meta, prima in date_ribilancio():
        i = K.get_loc(r) - 1
        if i < 59 or meta not in fine_meta or prima not in fine_meta:
            continue
        fine = pd.Timestamp(fine_meta[meta]); e = K.searchsorted(fine, "right") - 1
        if e < 59:
            continue
        t = K[i]; p = CR.iloc[i]
        d = pd.DataFrame(dict(col=p.index, c_r=p.values, dol=media.iloc[i].values, dol_t=D60.iloc[i].values, barre=conta.iloc[e].values))
        d = d[(d.c_r >= 5) & (d.dol > 0) & (d.barre >= 60)].sort_values("dol", ascending=False)
        d = d.drop_duplicates(["c_r", "dol_t"]).assign(data=t)
        d = attacca_serie(d, legame).dropna(subset=["cik"])
        righe = []
        for x in d.itertuples():
            if len(righe) >= 1500:
                break
            cik = int(x.cik); s = simboli[x.col]
            nome = " | ".join([str(nomi_alpaca.get(s, "")), str(ragione.get(cik, "")), str(cusip_nome.get(x.col, ""))])
            z = ann.get(cik); forma = ""
            if z is not None:
                j = np.searchsorted(z[0], t.to_datetime64(), "right")
                forma = z[1][j - 1] if j else z[1][0]
            sc = pd.to_numeric(sic.get(cik), errors="coerce"); sc = int(sc) if pd.notna(sc) else 0
            motivo = ("fondo" if sc in (6221, 6722, 6726) or fondo(nome) else "non ordinaria" if altro(str(nomi_alpaca.get(s, "")) + " " + str(cusip_nome.get(x.col, ""))) or s.endswith((".WS", ".U", ".PR")) or ".PR" in s
                      else "estera" if estera(nome) or forma.startswith(("20-F", "40-F")) else "")
            if motivo:
                fondi_tolti[s] = (motivo, nome); continue
            titolo = set().union(*[parole(n) for n in nomi_col.get(x.col, [])], parole(nomi_alpaca.get(s, "")))
            if titolo and nomi_societa.get(cik) and not titolo & nomi_societa[cik]:
                scartate[s] = nome; continue
            ft = ftd.loc[(meta, x.col)] if (meta, x.col) in ftd.index else None
            sim_ftd = ft.sim if ft is not None else pulito(s)
            vol = V[x.col].iloc[e - 59:e + 1].fillna(0).to_numpy(float).copy()
            giorni = K[e - 59:e + 1]; molti = 1.0
            for g, molt in set(S.get(pulito(s), []) + S.get(sim_ftd, [])):
                if giorni[0] < g <= fine:
                    vol[giorni < g] *= molt; molti *= molt
            media_vol = vol.sum() / 60
            q = float(ft.q / ft.giorni) if ft is not None else 0.0
            rap = q / media_vol if media_vol > 0 else 0.0
            righe.append((r, meta, x.col, s, cik, nome, float(x.dol), float(x.c_r), media_vol, q, rap, ft is not None, sim_ftd, molti, int((vol > 0).sum()), int(x.barre)))
        u = pd.DataFrame(righe, columns=["giorno", "meta", "col", "simbolo", "cik", "nome", "dol", "c_r", "volume", "media_ftd", "rapporto", "in_ftd", "sim_ftd", "fraz", "giorni_vol", "barre"])
        u["quinto"] = np.ceil((np.arange(len(u)) + 1) / len(u) * 5).astype(int)
        u["uscita"] = u.col.map(vita).lt(pd.Timestamp("2024-12-20"))
        rk = u[u.rapporto > 0].sort_values(["rapporto", "dol"], ascending=False).index
        u["posto"] = 0
        u.loc[rk, "posto"] = np.arange(1, len(rk) + 1)
        U.append(u)
    U = pd.concat(U, ignore_index=True)
    U.to_parquet(OUT / "universo.parquet", index=False)
    pd.DataFrame([(z, *v) for z, v in sorted(fondi_tolti.items())], columns=["simbolo", "motivo", "nome"]).to_csv(QUI / "fondi_esclusi.csv", index=False)
    pd.Series(scartate, name="nomi", dtype=object).to_csv(QUI / "societa_scartate.csv")
    # primo passo: fermata del 5%
    U["anno"] = U.giorno.dt.year
    con = set(L.col)
    anni_ftd = set(zip(f.col, f.meta.str[:4].astype(int)))
    m = U.drop_duplicates(["anno", "col"])
    fer = pd.DataFrame(dict(senza_codice=m.assign(z=~m.col.isin(con)).groupby("anno").z.mean(),
                            senza_righe_nell_anno=m.assign(z=[(c, y) not in anni_ftd for c, y in zip(m.col, m.anno)]).groupby("anno").z.mean(),
                            serie=m.groupby("anno").col.size()))
    fer.to_csv(QUI / "fermata_5.csv")
    R = U[U.posto.between(1, 20)].groupby(["giorno", "meta"]).apply(lambda g: pd.Series(dict(r10=g.rapporto[g.posto == 10].max(), r20=g.rapporto[g.posto == 20].max(),
                                                                                       uscite10=int(g.uscita[g.posto <= 10].sum()), uscite20=int(g.uscita.sum()))), include_groups=False).reset_index()
    R.to_csv(QUI / "rapporti_10_20.csv", index=False)
    top = U.sort_values("rapporto", ascending=False).head(60)
    top.drop(columns=["anno"]).to_csv(QUI / "rapporti_alti.csv", index=False)
    print("ribilanciamenti", len(R), R.giorno.min().date(), R.giorno.max().date(), "| universo", U.groupby("giorno").size().min(), "-", U.groupby("giorno").size().max(), "| barre senza volume", round(senza_vol, 4))
    print(fer.round(4).T.to_string())
    print("r10 min/mediana/max", [round(v, 4) for v in (R.r10.min(), R.r10.median(), R.r10.max())], "| r20", [round(v, 4) for v in (R.r20.min(), R.r20.median(), R.r20.max())])
    print("scelti da societa' uscite: top10", int(R.uscite10.sum()), "su", 10 * len(R), "| top20", int(R.uscite20.sum()), "su", 20 * len(R), "| scartate per nome", len(scartate))


if __name__ == "__main__":
    main()
