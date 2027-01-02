"""Prova 068: serie, esame e tabelle dalle operazioni calcolate. Scrive file di numeri, nessun testo."""
import gzip, io, os
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.prova_068.motore import GRUPPO, ALTRE, CORSE, TMP, QUI, VERSIONI, SPECIALE
from forex.ricerca.prova_068.corri import giorno_di_scambio, BASE, N
from forex.ricerca.prova_068.registra import registra

TUTTE = GRUPPO + ALTRE
cal = dati.calendario(); giorni = (cal.values.astype("datetime64[D]")).astype(np.int64); n = len(cal); anni = n / 260
GRUPPI = {"28": GRUPPO, "20": ALTRE, "48": TUTTE}


def posto(g):
    return np.minimum(np.searchsorted(giorni, g), n - 1)


serie = {}; sola = {}; stat = []; speciale = {}; operazioni = {v: [] for v in VERSIONI}; leva = []
for c in TUTTE:
    t = pd.read_parquet(TMP + f"tmp/op_{c}.parquet"); p = pd.read_parquet(TMP + f"tmp/pz_{c}.parquet")
    for v in VERSIONI:
        for corsa in CORSE:
            d = t[(t.versione == v) & (t.corsa == corsa)].reset_index(drop=True); z = p[(p.versione == v) & (p.corsa == corsa)]
            k = z.k.to_numpy(); ok = z.g.to_numpy() != SPECIALE; taglia = d.taglia.to_numpy(float)
            r = z.r.to_numpy(float); idx = posto(z.g.to_numpy())
            x = np.bincount(idx[ok], (taglia[k] * r)[ok], n); serie[c, v, corsa] = x
            sola[c, v, corsa] = np.bincount(idx[ok], r[ok], n)
            speciale[c, v, corsa] = float((taglia[k] * r)[~ok].sum())
            y = d[d.giorno != SPECIALE]; iy = posto(((y.giorno).to_numpy()))
            if corsa == "netto":
                serie[c, v, "lira"] = x + np.bincount(iy, (y.taglia * y.lira).to_numpy(float), n)
                s = y[~y.stretta.astype(bool)]
                serie[c, v, "senza_strette"] = x - np.bincount(posto(y[y.stretta.astype(bool)].giorno.to_numpy()), (y.taglia * y.r)[y.stretta.astype(bool)].to_numpy(float), n)
                operazioni[v].append(pd.DataFrame(dict(coppia=c, entrata=y.entrata.to_numpy(), uscita=y.uscita.to_numpy(), lato=y.lato.to_numpy(),
                                                       netto_posizione=y.r.to_numpy(float), netto_conto=(y.taglia * y.r).to_numpy(float))))
                leva.append(pd.DataFrame(dict(coppia=c, versione=v, entrata=y.entrata, uscita=y.uscita, taglia=y.taglia)))
            ritardo = y.ritardo.to_numpy() >= 5
            stat.append(dict(coppia=c, versione=v, corsa=corsa, operazioni=len(y), vinte=int((y.r > 0).sum()), somma_r=float(y.r.sum()), somma_multipli=float((y.r / y.R).sum()),
                             differenza=float((y.taglia * y.differenza).sum()), scarto=float((y.taglia * y.scarto).sum()), notte_pagata=float((y.taglia * y.notte_neg).sum()),
                             notte_incassata=float((y.taglia * y.notte_pos).sum()), protezione=int((y.motivo == 0).sum()), obiettivo=int((y.motivo == 1).sum()), ora=int((y.motivo >= 2).sum()),
                             fine_dati=int((y.motivo == 3).sum()), slittate=int(ritardo.sum()), slittate_conto=float((y.taglia * y.r)[ritardo].sum()), oltre_17=int(((y.notte_neg + y.notte_pos) != 0).sum()),
                             subito=int(y.subito.sum()), strette=int(y.stretta.astype(bool).sum()), conto=float((y.taglia * y.r).sum()), taglia=float(y.taglia.sum()),
                             taglia_al_tetto=int((y.taglia >= 0.0999999).sum())))
stat = pd.DataFrame(stat); stat.to_csv(TMP + "stat.csv", index=False)
conte = pd.concat([pd.read_csv(TMP + f"tmp/conta_{c}.csv") for c in TUTTE]); conte.to_csv(TMP + "conte.csv", index=False)

# gruppi ed esame
righe = []; per_anno = []
for nome, coppie in GRUPPI.items():
    S = {(v, corsa): pd.Series(sum(serie[c, v, corsa] for c in coppie), index=cal) for v in VERSIONI for corsa in list(CORSE) + ["lira", "senza_strette"]}
    for corsa in list(CORSE) + ["lira", "senza_strette"]:
        sh = [esame.sharpe(S[v, corsa]) for v in VERSIONI]
        for v in VERSIONI:
            e = esame.esame(S[v, corsa], sh)
            u = stat[(stat.versione == v) & (stat.corsa == ("netto" if corsa not in CORSE else corsa)) & stat.coppia.isin(coppie)]
            r = dict(gruppo=nome, versione=v, corsa=corsa, **{k: e[k] for k in ("scritta", "rendimento_annuo", "sharpe", "t_robusto", "probabilita", "discesa_max", "mesi_in_guadagno")},
                     somma=float(S[v, corsa].sum()))
            if corsa in CORSE:
                o = u.operazioni.sum()
                r.update(operazioni=int(o), vinte_su_100=100 * u.vinte.sum() / o, medio_pb=1e4 * u.somma_r.sum() / o, medio_R=u.somma_multipli.sum() / o)
                for k in ("differenza", "scarto", "notte_pagata", "notte_incassata"): r[k + "_anno"] = u[k].sum() / anni
                for k in ("protezione", "obiettivo", "ora", "fine_dati", "slittate", "slittate_conto", "oltre_17", "subito", "strette", "taglia_al_tetto"): r[k] = u[k].sum()
            for g in ("2016-06-24", "2016-10-07", "2019-01-03", "2024-08-05"):
                r["g" + g] = float(S[v, corsa].get(pd.Timestamp(g), np.nan))
            if corsa in CORSE: r["g2015-01-15"] = sum(speciale[c, v, corsa] for c in coppie)
            righe.append(r)
            per_anno += [dict(gruppo=nome, versione=v, corsa=corsa, anno=a, rendimento=q) for a, q in e["per_anno"].items()]
    if nome == "28":
        for v in VERSIONI:
            controllo = S[v, "netto"].rename("netto").rename_axis("giorno"); controllo.to_csv(QUI + f"serie_{v}.csv", float_format="%.9g")
pd.DataFrame(righe).to_csv(QUI + "gruppi.csv", index=False, float_format="%.6g")
pd.DataFrame(per_anno).to_csv(QUI + "per_anno.csv", index=False, float_format="%.6g")

# coppie
sole = pd.DataFrame({c: sola[c, "A", "netto"] for c in TUTTE}, index=cal).rename_axis("giorno")
sole.to_csv(QUI + "serie_coppie_A.csv.gz", float_format="%.8g", compression={"method": "gzip", "mtime": 0})
sh48 = [esame.sharpe(sole[c]) for c in TUTTE]; righe = []
for c in TUTTE:
    e = esame.esame(sole[c], sh48); lo = pd.Series(sola[c, "A", "lordo"], index=cal); el = esame.esame(lo, sh48)
    r = dict(coppia=c, gruppo="28" if c in GRUPPO else "20", sola_rendimento_anno=e["rendimento_annuo"], sola_sharpe=e["sharpe"], sola_t=e["t_robusto"], sola_probabilita=e["probabilita"],
             sola_discesa=e["discesa_max"], sola_anni_in_guadagno=9 - len(e["anni_in_perdita"]), sola_mesi=e["mesi_in_guadagno"], sola_esame=e["scritta"], sola_lordo_anno=el["rendimento_annuo"])
    for v in VERSIONI:
        u = stat[(stat.coppia == c) & (stat.versione == v)].set_index("corsa")
        r.update({f"{v}_contributo_anno": u.conto["netto"] / anni, f"{v}_contributo_lordo_anno": u.conto["lordo"] / anni, f"{v}_operazioni": int(u.operazioni["netto"]),
                  f"{v}_differenza_anno": u.differenza["netto"] / anni, f"{v}_notte_anno": (u.notte_pagata["netto"] + u.notte_incassata["netto"]) / anni})
    righe.append(r)
pd.DataFrame(righe).to_csv(QUI + "per_coppia.csv", index=False, float_format="%.6g")

# leva
lv = pd.concat(leva); righe = []
for v in VERSIONI:
    for nome, coppie in GRUPPI.items():
        y = lv[(lv.versione == v) & lv.coppia.isin(coppie)]
        def massimo(m):
            t = np.concatenate([m.uscita.to_numpy(), m.entrata.to_numpy()]); q = np.concatenate([-m.taglia.to_numpy(float), m.taglia.to_numpy(float)])
            o = np.lexsort((q, t)); return float(np.cumsum(q[o]).max())
        val = {k: massimo(y[y.coppia.str[:3].eq(k) | y.coppia.str[3:].eq(k)]) for k in sorted(set(y.coppia.str[:3]) | set(y.coppia.str[3:]))}
        righe.append(dict(gruppo=nome, versione=v, leva_massima=massimo(y), valuta_piu_esposta=max(val, key=val.get), leva_valuta=max(val.values())))
# perdita peggiore dentro il giorno (gruppo 28)
A = np.load(TMP + "tmp/giorno.npy"); g = giorno_di_scambio(); inizi = np.flatnonzero(np.r_[True, g[1:] != g[:-1]])
for k, v in enumerate(VERSIONI):
    U = A[2 * k].astype(np.float64); C = np.cumsum(A[2 * k + 1].astype(np.float64)); C -= np.repeat(np.r_[0.0, C][inizi], np.diff(np.r_[inizi, N]))
    m = np.minimum.reduceat(U + C, inizi); q = int(np.argmin(m))
    r = next(x for x in righe if x["gruppo"] == "28" and x["versione"] == v)
    r.update(peggiore_dentro_il_giorno=float(m[q]), quando=str(pd.Timestamp(int(g[inizi[q]]), unit="D").date()))
pd.DataFrame(righe).to_csv(QUI + "leva.csv", index=False, float_format="%.6g")

# operazioni
def ora(s): return pd.to_datetime(s.astype(np.int64), unit="m").dt.strftime("%Y-%m-%d %H:%M")
for v in VERSIONI:
    o = pd.concat(operazioni[v], ignore_index=True); o["entrata"] = ora(o.entrata); o["uscita"] = ora(o.uscita)
    o.to_csv(QUI + f"operazioni_{v}.csv.gz", index=False, float_format="%.5g", compression={"method": "gzip", "mtime": 0})
g = pd.read_csv(QUI + "gruppi.csv")
for r in g[g.corsa == "netto"].itertuples():
    registra(versione=r.versione, lettura=f"{r.gruppo} coppie", stato="conclusa", esame=r.scritta, rendimento_annuo=f"{r.rendimento_annuo:.5f}", sharpe=f"{r.sharpe:.3f}",
             t_robusto=f"{r.t_robusto:.3f}", probabilita=f"{r.probabilita:.3f}", discesa=f"{r.discesa_max:.5f}", operazioni=int(r.operazioni))
for v in VERSIONI:
    registra(versione=v, lettura="ognuna delle 48 da sola" if v == "A" else "48 coppie: contributo per coppia", stato="conclusa", nota="per_coppia.csv")
print("fatto")
