"""Prova 280: ribilanciamenti, universo e rapporto mancate consegne / azioni. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_280.universo"""
import glob, re
import numpy as np, pandas as pd
from stock.ricerca.prova_280.comune import *
from stock.ricerca.prova_280.nomi import fondo, altro, estera
from stock.ricerca.serie_complete import attacca_serie

VECCHIO = pd.Timedelta(540, "D")
TAG = ["CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]


def date_ribilancio():
    """(giorno, meta' nota, meta' di prima)."""
    K = sedute(); R = []
    for m in pd.period_range("2016-01", "2024-12", freq="M"):
        dentro = K[K.to_period("M") == m]; p = (m - 1).strftime("%Y%m")
        R.append((dentro[2], p + "a", (m - 2).strftime("%Y%m") + "b"))
        R.append((dentro[dentro.day > 20][0], p + "b", p + "a"))
    return R


def bilanci():
    T, F = [], []
    for f in sorted(glob.glob(str(D / "conti" / "*.parquet"))):
        if not "2014q1" <= f[-14:-8] <= "2024q4":
            continue
        d = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "name", "sic", "form", "accettato"])
        d = d[d.accettato <= FINE + pd.Timedelta(1, "D")]
        F.append(d[["cik", "name", "sic", "form", "accettato", "adsh"]].drop_duplicates("adsh"))
        T.append(d[d.tag.isin(TAG) & (d.uom == "shares") & (d.value > 0)][["cik", "tag", "ddate", "qtrs", "value", "accettato", "form", "sic"]])
    return pd.concat(T, ignore_index=True), pd.concat(F, ignore_index=True).drop_duplicates("adsh")


def numeri():
    """Per ogni societa': tabelle (noto_dal, data del numero, data per i frazionamenti, valore) dal frontespizio, da CommonStockSharesOutstanding e dalla media."""
    a = pd.read_parquet(D / "azioni_frontespizio.parquet")
    a["data"] = pd.to_datetime(a.data)
    noto = a.depositato.dt.normalize().fillna(a.data + pd.Timedelta(75, "D"))
    T, forme = bilanci()
    sett = forme.drop_duplicates("adsh").set_index("adsh").sic
    f = pd.DataFrame(dict(cik=a.cik, noto=noto, data=a.data, rif=a.data, v=a.azioni, fonte="frontespizio", scatola=a.adsh.map(sett).astype(str).str.startswith("6770")))
    T = T[T.form.str.match(r"10-[KQ]")]                                   # non i numeri storici di S-1, S-4, 8-K (lettura 21)
    T["data"] = pd.to_datetime(T.ddate.astype(str), errors="coerce", format="mixed")
    T = T.dropna(subset=["data"])
    T["noto"] = T.accettato.dt.normalize()
    parti = [f]
    for tag, fonte in ((TAG[0], "conti"), (TAG[1], "conti_media")):
        x = T[(T.tag == tag) & ((T.qtrs == 0) if tag == TAG[0] else True)]
        x = x.sort_values(["cik", "noto", "data"]).drop_duplicates(["cik", "noto"], keep="last")   # il periodo piu' recente di ogni deposito
        parti.append(pd.DataFrame(dict(cik=x.cik, noto=x.noto, data=x.data, rif=x.noto, v=x.value, fonte=fonte, scatola=x.sic.astype(str).str.startswith("6770"))))
    N = {}
    for p in parti:
        p = p[p.v >= 1e6].sort_values(["cik", "noto", "data"])        # sotto un milione: numero finto (lettura 20)
        N[p.fonte.iloc[0]] = {int(c): (g.noto.to_numpy(), g.data.to_numpy(), g.rif.to_numpy(), g.v.to_numpy(float), g.scatola.to_numpy(bool)) for c, g in p.groupby("cik")}
    return N, forme


def parole(x):
    via = set("INC INCORPORATED CORP CORPORATION CO COMPANY LTD LIMITED PLC SA NV AG THE NEW CL CLASS COM COMMON STOCK SHS SHARES HLDGS HLDG HOLDINGS HOLDING GROUP GRP DE OF AND".split())
    w = [z for z in re.sub(r"[^A-Z0-9 ]", " ", str(x).upper().replace("'", "")).split() if z not in via]
    return ({z[:4] for z in w} | ({"".join(w)[:4]} if w else set()))


def numero(N, cik, t, oggi_scatola=False):
    for fonte in ("frontespizio", "conti", "conti_media"):
        z = N[fonte].get(cik)
        if z is None:
            continue
        noto, data, rif, v, scatola = z
        ok = (noto <= t.to_datetime64()) & (data >= (t - VECCHIO).to_datetime64()) & (~scatola | oggi_scatola)
        if not ok.any():
            continue
        i = np.flatnonzero(ok); j = i[np.argmax(data[i])]
        j = i[data[i] == data[j]][-1]
        return v[j], pd.Timestamp(rif[j]), fonte
    return np.nan, None, ""


def main():
    K = sedute()
    b = barre(["col", "simbolo", "data", "c_r", "dollari"])
    vita = b.groupby("col").data.max()
    N, forme = numeri()
    nomi_alpaca = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    nomi_c = pd.read_parquet(C / "nomi_cusip.parquet"); nomi_c = dict(zip(nomi_c.cusip, nomi_c.nome))
    a = aggregati(); L = pd.read_parquet(C / "legame_cusip.parquet")[["cusip", "col"]]
    f = a.merge(L, on="cusip")
    f["nome"] = f.cusip.map(nomi_c).fillna("")
    cusip_nome = f.drop_duplicates("col").set_index("col").nome.to_dict()
    ftd = f.groupby(["meta", "col"]).agg(q=("q", "sum"), giorni=("giorni", "first"), fine=("fine", "first"), sim=("sim", "first"))
    fine_meta = a.drop_duplicates("meta").set_index("meta").fine.to_dict()
    S = {s: list(zip(g.g, g.molt)) for s, g in split().groupby("sim")}
    # fondi per codice di settore o nome, societa' estere per l'ultimo bilancio annuale
    forme = forme.sort_values("accettato")
    info = forme.drop_duplicates("cik", keep="last").set_index("cik")
    annuali = forme[forme.form.str.match(r"(10-K|20-F|40-F)")]
    ann = {int(c): (g.accettato.to_numpy(), g.form.to_numpy()) for c, g in annuali.groupby("cik")}
    sic = info.sic.to_dict(); ragione = info["name"].to_dict()
    storia = {int(c): (g.accettato.to_numpy(), g.sic.astype(str).to_numpy()) for c, g in forme.groupby("cik")}
    nomi_societa = {int(c): set().union(*[parole(n) for n in g["name"].unique()]) for c, g in forme.groupby("cik")}
    nomi_col = f[f.nome != ""].groupby("col").nome.unique().to_dict()
    scartate = {}
    simboli = b.drop_duplicates("col").set_index("col").simbolo.to_dict()
    legame = pd.read_parquet(D / "legame_serie.parquet")
    D60 = b.pivot(index="data", columns="col", values="dollari").reindex(K).astype("float32")
    CR = b.pivot(index="data", columns="col", values="c_r").reindex(K).astype("float32")
    del b
    media = D60.fillna(0).rolling(60).mean()
    U, fondi_tolti, conti = [], {}, []
    for r, meta, prima in date_ribilancio():
        i = K.get_loc(r) - 1
        if i < 59 or meta not in fine_meta or prima not in fine_meta:
            continue
        t = K[i]
        p = CR.iloc[i]
        d = pd.DataFrame(dict(col=p.index, c_r=p.values, dol=media.iloc[i].values, dol_t=D60.iloc[i].values))
        d = d[(d.c_r >= 5) & (d.dol > 0)].sort_values("dol", ascending=False)
        d = d.drop_duplicates(["c_r", "dol_t"]).assign(data=t)        # stessa serie sotto due nomi: una volta sola
        d = attacca_serie(d, legame).dropna(subset=["cik"])
        righe = []
        for x in d.itertuples():
            if len(righe) >= 1500:
                break
            cik = int(x.cik); s = simboli[x.col]
            nome = " | ".join([str(nomi_alpaca.get(s, "")), str(ragione.get(cik, "")), str(cusip_nome.get(x.col, ""))])
            z = ann.get(cik); forma = ""
            if z is not None:
                k = np.searchsorted(z[0], t.to_datetime64(), "right")
                forma = z[1][k - 1] if k else z[1][0]
            sc = pd.to_numeric(sic.get(cik), errors="coerce"); sc = int(sc) if pd.notna(sc) else 0
            motivo = ("fondo" if sc in (6221, 6722, 6726) or fondo(nome) else "non ordinaria" if altro(str(nomi_alpaca.get(s, "")) + " " + str(cusip_nome.get(x.col, ""))) or s.endswith((".WS", ".U", ".PR")) or ".PR" in s
                      else "estera" if estera(nome) or forma.startswith(("20-F", "40-F")) else "")
            if motivo:
                fondi_tolti[s] = (motivo, nome); continue
            titolo = set().union(*[parole(n) for n in nomi_col.get(x.col, [])], parole(nomi_alpaca.get(s, "")))
            if titolo and nomi_societa.get(cik) and not titolo & nomi_societa[cik]:        # societa' sbagliata (lettura 21b)
                scartate[s] = nome; continue
            meta_fine = fine_meta[meta]
            z = storia.get(cik); ora = False
            if z is not None:
                k = np.searchsorted(z[0], t.to_datetime64(), "right"); ora = k > 0 and z[1][k - 1].startswith("6770")
            v, rif, fonte = numero(N, cik, t, ora)
            if not v > 0:
                continue
            ft = ftd.loc[(meta, x.col)] if (meta, x.col) in ftd.index else None
            sim_ftd = ft.sim if ft is not None else s
            def azioni_a(fine, v, rif):
                m = 1.0
                for g, molt in set(S.get(pulito(s), []) + S.get(sim_ftd, [])):
                    if rif < g <= fine:
                        m *= molt
                    elif fine < g <= rif:
                        m /= molt
                return v * m
            az = azioni_a(meta_fine, v, rif)
            rap = float(ft.q / ft.giorni / az) if ft is not None else 0.0
            fp = ftd.loc[(prima, x.col)] if (prima, x.col) in ftd.index else None
            rap_p = float(fp.q / fp.giorni / azioni_a(fine_meta[prima], v, rif)) if fp is not None else 0.0
            righe.append((r, meta, x.col, s, cik, nome, float(x.dol), float(x.c_r), az, v, rif, fonte, float(ft.q / ft.giorni) if ft is not None else 0.0, rap, rap_p, ft is not None or fp is not None, sim_ftd))
        u = pd.DataFrame(righe, columns=["giorno", "meta", "col", "simbolo", "cik", "nome", "dol", "c_r", "azioni", "azioni_scritte", "rif", "fonte", "media_ftd", "rapporto", "rapporto_prima", "in_ftd", "sim_ftd"])
        u["quinto"] = np.ceil((np.arange(len(u)) + 1) / len(u) * 5).astype(int)
        u["uscita"] = u.col.map(vita).lt(pd.Timestamp("2024-12-20"))
        U.append(u)
    U = pd.concat(U, ignore_index=True)
    pd.Series(scartate, name="nomi", dtype=object).to_csv(QUI / "societa_scartate.csv")
    print("serie scartate per nome diverso dalla societa':", len(scartate), list(scartate)[:12])
    U.to_parquet(C / "universo.parquet", index=False)
    pd.DataFrame([(k, *v) for k, v in sorted(fondi_tolti.items())], columns=["simbolo", "motivo", "nome"]).to_csv(QUI / "fondi_esclusi.csv", index=False)
    g = U.assign(sopra=U.rapporto >= 0.002).assign(su=lambda z: z.sopra & z.uscita, due=lambda z: z.sopra & (z.rapporto_prima >= 0.002)).groupby(["giorno", "meta"])
    T = g.agg(universo=("col", "size"), sopra_soglia=("sopra", "sum"), di_uscite_dalla_borsa=("su", "sum"), sopra_due_volte=("due", "sum"), senza_righe_sec=("in_ftd", lambda z: int((~z).sum()))).reset_index()
    T.to_csv(QUI / "conteggi.csv", index=False)
    x = U[U.rapporto >= 0.002]
    print("ribilanciamenti", len(T), T.giorno.min().date(), T.giorno.max().date(), "| universo", T.universo.min(), "-", T.universo.max())
    print("sopra soglia per meta' mese: min", T.sopra_soglia.min(), "mediana", int(T.sopra_soglia.median()), "max", T.sopra_soglia.max(), "| sotto 10:", int((T.sopra_soglia < 10).sum()), "sotto 20:", int((T.sopra_soglia < 20).sum()))
    print("uscite dalla borsa fra i sopra soglia", round(float(x.uscita.mean()), 3), "| senza righe SEC nell'universo", round(float(1 - U.in_ftd.mean()), 3), "| fonte del numero", U.fonte.value_counts(normalize=True).round(3).to_dict())
    print("esclusi", pd.Series([v[0] for v in fondi_tolti.values()]).value_counts().to_dict())
    y = x.sort_values("rapporto", ascending=False)
    y.head(400).to_csv(QUI / "rapporti_alti.csv", index=False)
    for z in y.head(20).itertuples():
        print(f"{z.meta} {z.simbolo}/{z.sim_ftd} {z.rapporto:.3f} ftd={z.media_ftd/1e6:.2f}M az={z.azioni/1e6:.1f}M scr={z.azioni_scritte/1e6:.1f}M@{z.rif.date()} {z.fonte[:5]} p={z.c_r:.0f} {z.nome.split('|')[1].strip()[:28]}")


if __name__ == "__main__":
    main()
