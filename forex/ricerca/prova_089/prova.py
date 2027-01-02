"""Le tre versioni, le letture accanto, le coppie da sole e le misure. Scrive tabelle nella cartella della prova."""
import time

import numpy as np
import pandas as pd

from forex.ricerca import dati, esame, vault
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_089 import comune as C, comune_prova as P, motore as M, segnali as S

Q = C.QUI
VERSIONI = {"A": ("fissata: sedici segnali, soglia 1,5", tuple(range(16)), 1.5), "B": ("segnali 1-4, 7-10 e 12", tuple(S.B_SEGNALI), 1.5),
            "C": ("come A, soglia 3", tuple(range(16)), 3.0)}


def registra(nome, descrizione, stato, nota=""):
    with open(Q / "varianti.csv", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M', time.gmtime())},{nome},{descrizione.replace(',', ';')},{stato},{nota}\n")


def nel_periodo(op, g):
    return op[(g[op.d.to_numpy()] >= pd.Timestamp("2016-01-01"))]


def riassunto(op, serie, g, e, quota):
    m = 100
    x = {"operazioni": len(op), "per_anno_operazioni": round(len(op) / 9), "rendimento_annuo": e["rendimento_annuo"] * m, "discesa": e["discesa_max"] * m,
         "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "mesi_su_100": e["mesi_in_guadagno"],
         "media_prima": op.prima.mean() * m, "media_netta": op.netto.mean() * m, "in_guadagno_su_100": (op.netto > 0).mean() * m,
         "somma_prima": quota * op.prima.sum() * m, "differenza_pagata": quota * op.differenza.sum() * m, "scarto_pagato": quota * op.scarto.sum() * m,
         "notte_pagata": quota * op.notte.clip(upper=0).sum() * m, "notte_incassata": quota * op.notte.clip(lower=0).sum() * m,
         "lira_in_piu": quota * op.lira_in_piu.sum() * m, "slittate": int(op.slittata.sum()), "netto_slittate": quota * op.netto[op.slittata].sum() * m,
         "massimo_aperte": 0, "scritta": e["scritta"]}
    x.update({f"anno_{a}": v * m for a, v in e["per_anno"].items()})
    if len(op):
        ev = pd.concat([pd.Series(1, index=op.t_in.to_numpy()), pd.Series(-1, index=op.t_out.to_numpy())]).rename_axis("t").reset_index(name="v")
        x["massimo_aperte"] = int(ev.sort_values(["t", "v"]).v.cumsum().max())
    return x


def dentro_il_giorno(op, g, T, quota=0.5):
    """Perdita peggiore di ogni giorno rispetto al conto di inizio giornata, minuto per minuto (posizioni segnate sul prezzo di vendita)."""
    zero = T[:, 0] - 70
    v = np.zeros((len(g), 1440))
    for c, x in op.groupby("coppia"):
        d = dati.minuti(c, C.ANNI)
        ini, cl = C.minuti_int(d.index), d["c"].to_numpy(float)
        for o in x.itertuples():
            a = max(int(o.t_in - zero[o.d]), 0)
            b = min(int(o.t_out - zero[o.d]), 1440)
            t = zero[o.d] + np.arange(a, b)
            i = np.searchsorted(ini, t, "right") - 1
            prezzo = np.where(ini[np.maximum(i, 0)] >= o.t_in, cl[np.maximum(i, 0)], o.p_in)
            v[o.d, a:b] += quota * (o.lato * (prezzo - o.p_in) / o.p_in - o.differenza - o.scarto)
            if b < 1440:
                v[o.d, b:] += quota * (o.netto - o.netto_dopo)
            if o.netto_dopo != 0:
                v[o.d_dopo] += quota * o.netto_dopo
    s = pd.Series(np.minimum(v.min(1), 0), index=g)
    return s[s.index >= "2016-01-01"]


def gruppi(op, chiave, quota=0.5):
    t = op.groupby(chiave).agg(operazioni=("netto", "size"), media_prima=("prima", "mean"), media_netta=("netto", "mean"), somma_netta=("netto", "sum"))
    t[["media_prima", "media_netta"]] *= 100
    t["somma_netta"] *= 100 * quota
    return t


def segnale_pesante(op, c, W, mese):
    zero = np.zeros((1, 16))
    out = []
    for o in op.itertuples():
        a, b = M.lati(o.coppia)
        def parte(v):
            if v == C.DOLLARO:
                return zero[0]
            return c["S"][o.d, o.k_in, v] * np.nan_to_num(c["typ"][o.h][o.d, o.k_in, v])
        out.append(int(np.argmax(o.lato * (parte(a) - parte(b)) * W[mese[o.d], o.h]) + 1))
    return out


def salva_operazioni(op, g, nome, quota):
    t = pd.DataFrame({"entrata_utc": pd.to_datetime(op.t_in.to_numpy(np.int64) * 60, unit="s"), "uscita_utc": pd.to_datetime(op.t_out.to_numpy(np.int64) * 60, unit="s"),
                      "coppia": op.coppia.to_numpy(), "lato": op.lato.to_numpy(), "quota": quota, "prima": op.prima.to_numpy(), "differenza": op.differenza.to_numpy(),
                      "scarto": op.scarto.to_numpy(), "notte": op.notte.to_numpy(), "netto": op.netto.to_numpy()})
    vault.controlla_serie(pd.DatetimeIndex(t.entrata_utc))
    t.to_csv(Q / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")


def conto(F, valida, prezzi, coppie, g, serie, quota=0.5, doppia=1.0, **k):
    op = M.simula(F, valida, prezzi, coppie, g, quota=quota, **k)
    op = M.spese_di(op, serie, prezzi, g, doppia=doppia)
    return op, M.serie_giorno(op, g, quota)


def main():
    serie = S.serie_della_prova()
    c, ex, W, mese, F, valida = P.giro(serie)
    g, T = c["g"], c["T"]
    prezzi = M.prezzi(TUTTE, g, T)
    WB, _ = S.pesi(c, ex, list(S.B_SEGNALI))
    FB, vB = S.previsioni(c, WB, mese)
    dati_v = {"A": (F, valida, W), "B": (FB, vB, WB), "C": (F, valida, W)}
    ris = {}
    for n, (testo, _, soglia) in VERSIONI.items():
        f, v, _w = dati_v[n]
        op, x = conto(f, v, prezzi, M.SCELTE, g, serie, soglia=soglia)
        vault.controlla_serie(x)
        x.rename_axis("giorno").to_csv(Q / f"serie_{n}.csv", float_format="%.10f")
        ris[n] = (op, x)
        salva_operazioni(op, g, n, 0.5)
        print("versione", n, len(op), flush=True)
    sharpe = [esame.sharpe(ris[n][1]) for n in VERSIONI]
    tab, notte = {}, {}
    for n, (op, x) in ris.items():
        e = esame.esame(x, sharpe)
        r = riassunto(op, x, g, e, 0.5)
        giu = dentro_il_giorno(op, g, T)
        notte[n] = giu
        r["peggiore_dentro_il_giorno"] = giu.min() * 100
        r["giorno_del_peggiore"] = str(giu.idxmin().date())
        tab[n] = r
        registra(n, VERSIONI[n][0], "eseguita", f"operazioni {len(op)}; rendimento annuo {r['rendimento_annuo']:.3f}%; {e['scritta'].replace(',', '.')}")
    pd.DataFrame(tab).to_csv(Q / "versioni.csv")

    op, x = ris["A"]
    op = op.assign(segnale=segnale_pesante(op, c, W, mese), anno=g[op.d.to_numpy()].year)
    op["ora_ny"] = (18 + (10 + 30 * op.k_in) // 60) % 24
    gruppi(op, "segnale").to_csv(Q / "per_segnale.csv")
    gruppi(op, "ora_ny").to_csv(Q / "per_ora.csv")
    gruppi(op, "coppia").to_csv(Q / "per_coppia.csv")
    gruppi(op, "anno").to_csv(Q / "per_anno_operazioni.csv")
    gruppi(op, "lato").to_csv(Q / "per_lato.csv")
    doppio = pd.concat([op.assign(valuta=op.coppia.str[:3]), op.assign(valuta=op.coppia.str[3:])])
    gruppi(doppio, "valuta", 0.25).to_csv(Q / "per_valuta.csv")
    righe = []
    for n, w in (("A", W), ("B", WB), ("C", W)):
        for i, m in enumerate(np.unique(mese)):
            primo = g[np.searchsorted(mese, m)]
            if primo < pd.Timestamp("2013-08-01"):
                continue
            for h, nome_h in enumerate(("60 minuti", "3 ore")):
                for j in range(16):
                    righe.append((n, primo.strftime("%Y-%m"), nome_h, j + 1, w[i, h, j]))
    pw = pd.DataFrame(righe, columns=["versione", "mese", "orizzonte", "segnale", "peso"])
    pw[pw.versione != "C"].to_csv(Q / "pesi_imparati.csv", index=False, float_format="%.6f")

    extra = {}

    def lettura(nome, testo, opx, xx, quota=0.5, lista=None):
        e = esame.esame(xx, lista or (sharpe + [esame.sharpe(xx)]))
        extra[nome] = riassunto(opx, xx, g, e, quota)
        registra(nome, testo, "eseguita (lettura accanto)", f"operazioni {len(opx)}; rendimento annuo {extra[nome]['rendimento_annuo']:.3f}%")

    for nome, testo, k in (("A_senza_minuto_vuoto", "A con entrata a hh:10", {"ritardo": 0}), ("A_cinque_minuti", "A con entrata a hh:15", {"ritardo": 5}),
                           ("A_differenza_doppia", "A con differenza doppia", {"doppia": 2.0})):
        o2, x2 = conto(F, valida, prezzi, M.SCELTE, g, serie, **k)
        lettura(nome, testo, o2, x2)

    singole, serie_singole = {}, {}
    for coppia in TUTTE:
        try:
            o2, x2 = conto(F, valida, prezzi, [coppia], g, serie, quota=1.0, posti=1, tetto=99.0)
            singole[coppia], serie_singole[coppia] = o2, x2
        except Exception as errore:                                  # noqa: BLE001
            registra(coppia, "coppia da sola", "errore", repr(errore)[:100].replace(",", ";"))
    sh48 = [esame.sharpe(v) for v in serie_singole.values()]
    righe = []
    for coppia, o2 in singole.items():
        e = esame.esame(serie_singole[coppia], sh48)
        r = {"coppia": coppia, "scelta": coppia in M.SCELTE}
        if len(o2):
            r.update(riassunto(o2, serie_singole[coppia], g, e, 1.0))
        r.update({"operazioni": len(o2), "somma_netta": float(serie_singole[coppia].sum() * 100), "scritta": e["scritta"]})
        righe.append(r)
        registra(coppia, "coppia da sola: 1 volta il conto", "eseguita (lettura accanto)", f"operazioni {len(o2)}; somma netta {r['somma_netta']:.3f}%")
    pd.DataFrame(righe).to_csv(Q / "coppie_da_sole.csv", index=False)
    o2, x2 = conto(F, valida, prezzi, M.UNDICI, g, serie)
    lettura("altre_11", "le altre 11 coppie in un conto", o2, x2, lista=sh48 + [esame.sharpe(x2)])
    pd.DataFrame(extra).to_csv(Q / "letture.csv")

    giorni = []
    netto_lordo = ris["A"][1]
    for nome, dd in (("2016-10-07", ["2016-10-07"]), ("2016-11-09", ["2016-11-09"]), ("2019-01-03", ["2019-01-03"]), ("2024-08-05", ["2024-08-05"]),
                     ("marzo 2020", list(netto_lordo["2020-03"].index.strftime("%Y-%m-%d")))):
        i = pd.DatetimeIndex(dd)
        sel = op[np.isin(g[op.d.to_numpy()], i)]
        giorni.append({"quando": nome, "netto": ((1 + netto_lordo.reindex(i)).prod() - 1) * 100, "operazioni": len(sel),
                       "peggiore_dentro_il_giorno": notte["A"].reindex(i).min() * 100, "solo_prezzi": False})
    o15 = M.simula(F, valida, prezzi, M.SCELTE, g, da="2015-01-15", a="2015-01-15")
    o15 = M.spese_di(o15, serie, prezzi, g, senza=True)
    giorni.append({"quando": "2015-01-15", "netto": 0.5 * o15.prima.sum() * 100 if len(o15) else 0.0, "operazioni": len(o15), "solo_prezzi": True,
                   "peggiore_dentro_il_giorno": np.nan})
    registra("15_gennaio_2015", "A sul 15 gennaio 2015 con i soli prezzi", "eseguita (lettura accanto)", f"operazioni {len(o15)}")
    pd.DataFrame(giorni).to_csv(Q / "giorni_difficili.csv", index=False)
    print("finito", time.strftime("%H:%M", time.gmtime()))


if __name__ == "__main__":
    main()
