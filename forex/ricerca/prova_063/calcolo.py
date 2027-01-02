"""Prova 63: le versioni A, B, C, le letture accanto, le 48 coppie da sole e le tabelle. Scrive solo tabelle."""
import json
import sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.esame import esame, mesi_in_guadagno, sharpe
from forex.ricerca.prova_063 import motore as M
from forex.ricerca.prova_063.schemi import leggi_tk, schemi

GIORNI = 260
SPECIALI = ["2016-10-07", "2019-01-03", "2024-08-05"]


def registra(versione, tipo, e=None, nota=""):
    f = M.QUI / "varianti.csv"
    nuovo = not f.exists()
    with open(f, "a") as x:
        if nuovo:
            x.write("quando_utc,versione,tipo,sharpe,t_robusto,probabilita,rendimento_annuo,discesa_max,nota\n")
        val = ",".join(f"{e[k]:.5f}" for k in "sharpe t_robusto probabilita rendimento_annuo discesa_max".split()) if e else ",,,,"
        x.write(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S},{versione},{tipo},{val},{nota}\n")


def riassunto(r, nome):
    n = len(r["netto"])
    anni = n / GIORNI
    v = {k: d.sum(axis=1) for k, d in r["voci"].items()}
    out = {k: float(s.sum() / anni) for k, s in v.items()}
    out = {f"{k}_anno": x for k, x in out.items()}
    x = r["netto"]
    taglio = x.index < "2018-03-01"
    out.update(sharpe=sharpe(x), mesi=mesi_in_guadagno(x), discesa=float(((1 + x).cumprod() / np.maximum(1, (1 + x).cumprod().cummax()) - 1).min()),
               prima_mar2018=float((1 + x[taglio]).prod() ** (GIORNI / taglio.sum()) - 1), da_mar2018=float((1 + x[~taglio]).prod() ** (GIORNI / (~taglio).sum()) - 1),
               peggior_giorno=float(x.min()), peggior_giorno_data=str(x.idxmin().date()), ordini=len(r["ordini"]),
               posizioni=sum(int(sum(1 for i, e in enumerate(ev) if e[1] != 0 and (i == 0 or np.sign(ev[i - 1][1]) != np.sign(e[1])))) for ev in r["eventi"]),
               ordini_in_finestra=sum(o[7] for o in r["ordini"]), leva_apertura=r["leva_apertura"], leva_sera=r["leva_sera"], non_eseguite=r["saltate"])
    for g in SPECIALI:
        out[f"giorno_{g}"] = float(x.loc[g])
    return out


def scrivi_operazioni(r, nome):
    t = pd.DataFrame(r["ordini"], columns="giorno ora_utc coppia quantita_sul_conto guadagno_realizzato spesa_differenza spesa_scarto notizia".split())
    t.drop(columns="giorno").to_csv(M.QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.6f")


def per_coppia(r, nome):
    anni = len(r["netto"]) / GIORNI
    t = pd.DataFrame({f"{k}_anno": d.sum() / anni for k, d in r["voci"].items()})
    t.insert(0, "coppia", t.index)
    t.insert(0, "versione", nome)
    return t.reset_index(drop=True)


def valute(r):
    s = r["voci"]["netto"].sum()
    q = {}
    for c, x in s.items():
        vv = [v for v in (c[:3], c[3:]) if v != "USD"]
        for v in vv:
            q[v] = q.get(v, 0) + x / len(vv)
    return pd.Series(q).sort_values(ascending=False)


def esposizione(piano):
    righe = []
    for m, p in piano.items():
        if not (pd.Period("2016-01", "M") <= m <= pd.Period("2024-12", "M")):
            continue
        e = {}
        for c, (lato, q) in p.items():
            e[c[:3]] = e.get(c[:3], 0) + lato * q
            e[c[3:]] = e.get(c[3:], 0) - lato * q
        righe.append(e)
    return pd.DataFrame(righe).fillna(0)


def main():
    cal = dati.calendario()
    P = M.tutti_i_punti(cal, "sviluppo")
    S = schemi(leggi_tk(M.DATI / "tk.csv"))
    universi = {"A": M.A, "B": M.B, "C": M.C}
    R, E, tutto = {}, {}, {}
    for v, u in universi.items():
        try:
            R[v] = M.conto(S[v], u, P, cal)
        except Exception as err:
            registra(v, "versione", nota=f"errore {type(err).__name__}")
            raise
    sh = [sharpe(R[v]["netto"]) for v in universi]
    for v in universi:
        E[v] = esame(R[v]["netto"], sh)
        registra(v, "versione", E[v])
        tutto[v] = {"esame": E[v], **riassunto(R[v], v)}
        R[v]["netto"].rename("netto").rename_axis("giorno").to_csv(M.QUI / f"serie_{v}.csv", float_format="%.9f")
        scrivi_operazioni(R[v], v)
    R["A"]["voci"]["netto"].rename_axis("giorno").to_csv(M.QUI / "serie_coppie_A.csv.gz", float_format="%.9f")

    # accanto, senza decidere
    accanto = [(f"{v}_differenza_doppia", v, dict(doppia=2.0)) for v in universi] + [("B_lira_piu_20", "B", dict(lira=0.20))]
    for nome, v, k in accanto:
        r = M.conto(S[v], universi[v], P, cal, **k)
        s2 = list(sh)
        s2[list(universi).index(v)] = sharpe(r["netto"])
        e = esame(r["netto"], s2)
        registra(nome, "accanto", e)
        tutto[nome] = {"esame": e, **riassunto(r, nome)}

    # le 48 coppie da sole
    sole, serie_sole, voci = {}, {}, []
    for c in TUTTE:
        r = M.conto(S["sole"][c], [c], P, cal)
        sole[c] = r
        serie_sole[c] = r["netto"]
    sh48 = [sharpe(serie_sole[c]) for c in TUTTE]
    righe = []
    for c in TUTTE:
        e = esame(serie_sole[c], sh48)
        registra(f"sola_{c}", "sola", e)
        riga = {"versione": "sola", "coppia": c, "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                "probabilita": e["probabilita"], "discesa_max": e["discesa_max"], "passa": e["passa"], "anni_in_perdita": len(e["anni_in_perdita"]),
                "mesi_in_guadagno": e["mesi_in_guadagno"]}
        riga.update({f"{k}_anno": float(d.sum().sum() / (len(cal) / GIORNI)) for k, d in sole[c]["voci"].items()})
        righe.append(riga)
        if c in M.LIRA:
            r = M.conto(S["sole"][c], [c], P, cal, lira=0.20)
            s2 = list(sh48)
            s2[TUTTE.index(c)] = sharpe(r["netto"])
            e2 = esame(r["netto"], s2)
            registra(f"sola_{c}_lira_piu_20", "accanto", e2)
            tutto[f"sola_{c}_lira_piu_20"] = {"esame": e2}
    pd.DataFrame(serie_sole).rename_axis("giorno").to_csv(M.QUI / "serie_coppie_sole.csv.gz", float_format="%.9f")
    pd.concat([per_coppia(R[v], v) for v in universi] + [pd.DataFrame(righe)]).to_csv(M.QUI / "per_coppia.csv", index=False, float_format="%.6f")

    # tabelle per anno, per valuta, esposizione
    anni = []
    for v in universi:
        r = R[v]
        t = pd.DataFrame({k: d.sum(axis=1).groupby(cal.year).sum() for k, d in r["voci"].items()})
        t.insert(0, "composto", (1 + r["netto"]).groupby(cal.year).prod() - 1)
        t.insert(0, "versione", v)
        anni.append(t.rename_axis("anno").reset_index())
        tutto[v]["per_valuta"] = valute(r).to_dict()
        x = esposizione(S[v])
        tutto[v]["esposizione_media"] = x.mean().round(3).to_dict()
        tutto[v]["esposizione_massima_assoluta"] = x.abs().max().round(3).to_dict()
        ms = r["netto"]
        tutto[v]["mesi_numero"] = int(len(ms.groupby([cal.year, cal.month])))
        tutto[v]["dentro_il_giorno"] = {}
    pd.concat(anni).to_csv(M.QUI / "per_anno.csv", index=False, float_format="%.6f")

    for v in universi:
        d = M.dentro_il_giorno(R[v], P, cal)
        tutto[v]["dentro_il_giorno"] = {"peggiore": float(d.min()), "data": str(d.idxmin().date()), **{g: float(d.loc[g]) for g in SPECIALI}}

    # 15 gennaio 2015: prova di tenuta, senza interessi
    c15 = pd.bdate_range("2015-01-02", "2015-01-15")
    P15 = M.tutti_i_punti(c15, "2015")
    for v, u in universi.items():
        r = M.conto(S[v], u, P15, c15, interessi=False, chiusura=False)
        d = M.dentro_il_giorno(r, P15, c15)
        tutto[v]["franco_2015"] = {"giorno": float(r["netto"].iloc[-1]), "dentro_il_giorno": float(d.iloc[-1]),
                                   "dall_apertura": float(r["E"].iloc[-1] / M.E0 - 1),
                                   "posizioni": {c: lato for c, (lato, _) in S[v][pd.Period("2015-01", "M")].items()} if v != "C" else None}
        registra(f"{v}_gennaio_2015", "accanto", nota="prova di tenuta senza interessi")
    (M.QUI / "riassunto.json").write_text(json.dumps(tutto, indent=1, default=float))
    for v in universi:
        print(v, E[v]["scritta"], f"| anno {E[v]['rendimento_annuo']:+.4f} sharpe {E[v]['sharpe']:.3f} t {E[v]['t_robusto']:.2f} p {E[v]['probabilita']:.3f} mesi {E[v]['mesi_in_guadagno']:.1f} discesa {E[v]['discesa_max']:.3f}")


if __name__ == "__main__":
    main()
