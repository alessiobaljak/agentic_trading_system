"""Verifiche della prova 140 (dopo il calcolo). Uso dalla radice:
    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_140.verifiche_prova140
Scrive solo risultati/verifiche.txt."""
import json
import math

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg, dati_comuni as dc
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.prova_134 import scarica as sc
from stock.ricerca.prova_140 import comune as co

RIS = co.QUI / "risultati"
ESITI = []


def verifica(nome, ok, dettaglio=""):
    ESITI.append((bool(ok), f"{'OK ' if ok else 'NO '} {nome} {dettaglio}"))


def rifai(universo, aggiunte, fino=None):
    """Seconda scrittura della notte della 13, con pandas e senza p13/p6: restituisce la serie netta."""
    d = dc.giornalieri_universo(500)[["simbolo", "ora", "Open", "Close", "Volume"]]
    n = aggiunte[aggiunte["col"].isin(set(universo["simbolo"]))]
    d = pd.concat([d, n.drop(columns="simbolo").rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"})[d.columns]])
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    cal = spy.index.tz_localize(None).normalize()
    cal = cal[cal <= (fino or cal[-1])]
    O, C, V = (d.pivot(index="ora", columns="simbolo", values=k).reindex(cal).sort_index(axis=1) for k in ("Open", "Close", "Volume"))
    notte = O.where(O > 0) / C.shift(1) - 1
    membri = universo.assign(v=True).pivot(index="mese", columns="simbolo", values="v").reindex(columns=C.columns).fillna(False).astype(bool)
    ins = membri.reindex(cal.to_period("M").to_timestamp()).fillna(False).astype(bool).set_axis(cal)
    elig = ins & (C >= 5) & (C.notna().cumsum() >= 60)
    scambi = (C * V).rolling(60, min_periods=30).median()
    segnale = notte.rolling(252, min_periods=227).mean()
    t = p13.tassi_da_costi()["1 C_posizioni"]
    out = {}
    for i in range(len(cal) - 1):
        e = elig.iloc[i]
        s = segnale.iloc[i][e].dropna()
        if len(s) < 100:
            continue
        lunghi = s.sort_values(ascending=False, kind="stable").index[:50]
        corti = s.sort_values(kind="stable").index[:50]
        top = set(scambi.iloc[i][e].fillna(-1).sort_values(ascending=False, kind="stable").index[:100])
        nt = notte.iloc[i + 1].fillna(0.0)
        costo = sum(sum(t["top100" if x in top else "altre"]) for x in list(lunghi) + list(corti)) * 0.01
        g = (cal[i + 1] - cal[i]).days
        out[cal[i + 1]] = 0.01 * (nt[lunghi].sum() - nt[corti].sum()) - costo - 0.0000206 - 0.03 / 365 * g * 0.5
    return pd.Series(out)


def main():
    R = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    sv, ch = R[R.index <= "2024-12-31"], R[R.index >= "2025-01-01"]
    for periodo, f, k, x in (("sviluppo", "serie_1.csv", "netto", sv), ("chiuso", "chiuso_2025_2026_serie.csv", "serie", ch)):
        v = pd.read_csv(p13.RIS / f, index_col=0, parse_dates=True)[k]
        d = (x["riferimento"].reindex(v.index) - v).abs().max()
        verifica(f"riferimento {periodo} uguale alla serie registrata della 13", len(v) == len(x) and d < 1e-12, f"(giorni {len(v)}, scarto {d:.1e})")
    verifica("date dentro i periodi", sv.index.max() <= pd.Timestamp("2024-12-31") and ch.index.min() >= cg.INIZIO and ch.index.max() <= cg.FINE,
             f"({sv.index.min().date()} - {ch.index.max().date()})")

    for periodo in ("sviluppo", "chiuso"):
        if periodo == "chiuso":
            cg.attiva()
        b, s = co.aggiunti(periodo)
        base = co.universo(periodo, co.righe_mensili(s.iloc[:0]))
        pd.testing.assert_frame_equal(base.reset_index(drop=True), dc.universo_mensile(500).reset_index(drop=True))
        verifica(f"{periodo}: senza aggiunte l'universo e' quello di dati_comuni", True, f"({len(base)} righe)")
        u = co.universo(periodo, co.righe_mensili(s))
        n = u.groupby("mese").simbolo.agg(["size", "nunique"])
        verifica(f"{periodo}: 500 titoli distinti ogni mese", (n["size"] == 500).all() and (n["nunique"] == 500).all())
        vecchi = set(zip(u.mese[~u.simbolo.str.contains("~")], u.simbolo[~u.simbolo.str.contains("~")]))
        verifica(f"{periodo}: aggiungere non fa entrare titoli vecchi nuovi", vecchi <= set(zip(base.mese, base.simbolo)))
        verifica(f"{periodo}: nessun fondo o collaudo tolto a mano nell'universo", not set(u.simbolo.str.split("~").str[0][u.simbolo.str.contains("~")]) & co.FUORI)
        stessi = {(m, a.split("~")[0]) for m, a in zip(u.mese, u.simbolo) if "~" in a} & vecchi
        dop = pd.read_csv(RIS / f"doppioni_{periodo}.csv")
        veri = dop[dop.aggiunta.str.startswith(("SQ~", "CENN~"))]
        verifica(f"{periodo}: nessun doppione SQ/XYZ o CENN", len(veri) == 0, f"(coppie-mese con stesso simbolo vecchio e aggiunto: {len(stessi)})")
        # solo le colonne che entrano nell'universo (fuori: GLOW e SPCK, una barra con prezzo medio zero il 20/11/2024, mai scelte)
        m = b[b.col.isin(set(u.simbolo))]
        buone = bool(m.dollari.gt(0).all() and m.o_a.gt(0).all() and m.c_a.gt(0).all())
        verifica(f"{periodo}: barre degli aggiunti nell'universo con controvalore non rettificato e prezzi sopra zero", buone,
                 f"(volume rettificato arrotondato a zero su {int(b.v_a.le(0).sum())} barre; barre a volume zero nei titoli vecchi: "
                 f"{int(dc.giornalieri_universo(500).Volume.le(0).sum())})")
        y = rifai(u, b)
        x = (sv if periodo == "sviluppo" else ch)["V1"].dropna()
        d = (y.reindex(x.index) - x).abs().max()
        verifica(f"{periodo}: V1 rifatta con una seconda scrittura", d < 1e-12, f"(giorni {len(x)}, scarto massimo {d:.1e})")
        if periodo == "sviluppo":
            taglio = pd.Timestamp("2020-06-30")
            o = co.mensili_vecchi(periodo)
            vera = dc.mensili_tutti
            tagliato = pd.concat([o, co.righe_mensili(s)])
            dc.mensili_tutti = lambda *a, **k: tagliato[tagliato.ora < taglio.replace(day=1)]
            u2 = dc.universo_mensile(500)
            dc.mensili_tutti = vera
            a = set(zip(u.mese[u.mese <= taglio], u.simbolo[u.mese <= taglio]))
            verifica("universo fino a giugno 2020 uguale con i mesi successivi tolti", a == set(zip(u2.mese, u2.simbolo)))
            z = rifai(u[u.mese <= taglio], b[b.data <= taglio], fino=taglio)
            d = (z - x.reindex(z.index)).abs().max()
            verifica("V1 fino al 30/6/2020 uguale con i dati tagliati", d < 1e-12, f"(giorni {len(z)}, scarto {d:.1e})")
        # notti degli aggiunti riscaricate da Alpaca
        p = pd.read_csv(RIS / f"posizioni_aggiunti_V1_{periodo}.csv.gz", parse_dates=["giorno"])
        ent = b.groupby("col").ent.first()
        cartella = co.P134 if periodo == "sviluppo" else co.QUI / "dati_chiuso"
        e = pd.read_csv(cartella / "entita.csv", keep_default_na=False).set_index("ent")
        campione = p.sample(12, random_state=140)
        uguali, righe = 0, []
        for r in campione.itertuples():
            q = e.loc[ent[r.col]]
            fine = "2024-12-31" if periodo == "sviluppo" else "2026-12-11"
            bb = sc.barre([q["simbolo"]], "1Day", "all", q["asof"], inizio=str((r.giorno - pd.Timedelta(days=12)).date()), fine=fine)
            bb = pd.DataFrame(bb, columns=sc.COL)
            i = bb.index[bb["data"] == str(r.giorno.date())]
            nt = float(bb.o[i[0]] / bb.c[i[0] - 1] - 1) if len(i) and i[0] > 0 else float("nan")
            ok = abs(nt - r.notte) < 0.002
            uguali += ok
            righe.append(f"    {r.col} {r.giorno.date()} usata {r.notte:+.4f} riscaricata {nt:+.4f}")
        verifica(f"{periodo}: 12 notti di titoli aggiunti riscaricate", uguali == 12, f"({uguali}/12)")
        ESITI.extend((True, x_) for x_ in righe)
    n_ok = sum(o for o, t in ESITI if t.startswith(("OK ", "NO ")))
    n = sum(1 for o, t in ESITI if t.startswith(("OK ", "NO ")))
    testo = "\n".join(t for _, t in ESITI) + f"\n{n_ok} su {n}\n"
    (RIS / "verifiche.txt").write_text(testo)
    print("\n".join(t for _, t in ESITI if not t.startswith("    ")))
    print(n_ok, "su", n)


if __name__ == "__main__":
    main()
