"""Prova 029: calcolo intero. Scrive serie, operazioni e numeri; nessun risultato in questo file."""
import json
import pandas as pd
from forex.ricerca import esame as E
from forex.ricerca.prova_029 import motore as M

Q = M.QUI
ADESSO = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")


def giorni_e_prima(giorni):
    cal = M.calendario()
    return [(cal[cal.get_loc(d) - 1], d) for d in giorni if cal.get_loc(d) > 0]


def scorri(giorni, percorso=False):
    out = []
    for c in M.GRUPPO:
        for de, du in giorni:
            r = M.operazione(c, de, du, percorso)
            if r is not None:
                r["de"] = de
                out.append(r)
        print(".", end="", flush=True)
    return pd.DataFrame(out)


def pesa(t, v):
    """Versione A: un terzo per coppia presente. Versione B: solo tasso sopra quello americano, 3 volte in parti uguali, al massimo 1."""
    if v == "A":
        return t.assign(peso=1 / 3)
    tassi = M.tassi()
    su = pd.Series([bool(tassi.at[r.de, M.valuta(r.coppia)] > tassi.at[r.de, "USD"]) for r in t.itertuples()], index=t.index)
    s = t[su]
    n = s.groupby("data").coppia.transform("size")
    return s.assign(peso=(3 / n).clip(upper=1.0))


def eventi(r, giorni, v=2):
    """Per giorno: somme in frazione del conto e quota investita; zero dove non c'è nessuna operazione."""
    k = dict(lordo=r.lordo, netto=r[f"netto{v}"], notte=r.notte, differenza=r[f"differenza{v}"], scarto=r[f"scarto{v}"])
    for n in ("lordo_prima", "lordo_dopo"):
        if n in r:
            k[n] = r[n]
    t = pd.DataFrame({n: x * r.peso for n, x in k.items()}).assign(data=r.data, quota=r.peso, coppie=1)
    return t.groupby("data").sum().reindex(pd.DatetimeIndex(giorni), fill_value=0.0)


def unita(e, col):
    """Guadagno per unità di conto investita; zero se non c'è niente di investito."""
    return (e[col] / e.quota).where(e.quota > 0, 0.0)


def confronto(a, b):
    return dict(riunioni=float(a.mean()), altri=float(b.mean()), differenza=float(a.mean() - b.mean()),
                t=float((a.mean() - b.mean()) / (a.var() / len(a) + b.var() / len(b)) ** .5))


def riassunto(x, r, e, v=2, soli_presenti=False):
    conto = (1 + x).cumprod()
    comp = (1 + x).groupby(x.index.year).prod() - 1
    somma = x.groupby(x.index.year).sum()
    con = set(r.data.dt.year)
    anni = {int(a): float(comp[a]) for a in comp.index}
    perdita = [int(a) for a in comp.index if (a in con or not soli_presenti) and not (comp[a] > 0 and somma[a] > 0)]
    ee = e[e.quota > 0] if soli_presenti else e
    sh, n = E.sharpe(x), E.giorni_efficaci(x.to_numpy(float))
    d = dict(operazioni=len(r), netto_somma=float(x.sum()), conto_finale=float(conto.iloc[-1]), rendimento_annuo=float(conto.iloc[-1] ** (260 / len(x)) - 1),
             discesa_max=float((conto / conto.cummax().clip(lower=1) - 1).min()), sharpe=sh, t=sh * (n / 260) ** .5, mesi_in_guadagno=E.mesi_in_guadagno(x),
             per_anno=anni, anni_in_perdita=perdita, anni_senza_operazioni=sorted(int(a) for a in set(x.index.year) - con),
             eventi=len(ee), eventi_con_prezzi=int((e.quota > 0).sum()), eventi_in_guadagno=int((e.netto > 0).sum()),
             evento_lordo_unita=float(unita(ee, "lordo").mean()), evento_netto_unita=float(unita(ee, "netto").mean()),
             evento_lordo_conto=float(ee.lordo.mean()), evento_netto_conto=float(ee.netto.mean()),
             evento_lordo_unita_solo_con_prezzi=float(unita(e[e.quota > 0], "lordo").mean()))
    for k in ("lordo", "differenza", "scarto", "netto"):
        d["somma_" + k] = float((r.peso * r[k if k == "lordo" else f"{k}{v}"]).sum())
    d["notte_pagata"] = float((r.peso * r.notte.clip(upper=0)).sum())
    d["notte_incassata"] = float((r.peso * r.notte.clip(lower=0)).sum())
    if "lordo_prima" in e:
        d["prima_annuncio_unita"] = float(unita(ee, "lordo_prima").mean())
        d["dopo_annuncio_unita"] = float(unita(ee, "lordo_dopo").mean())
    d["meta"] = {}
    for nome, a, b in (("2000-2006", 2000, 2006), ("2007-2012", 2007, 2012)):
        s = e[(e.index.year >= a) & (e.index.year <= b)]
        s = s[s.quota > 0] if soli_presenti else s
        y = x[(x.index.year >= a) & (x.index.year <= b)]
        d["meta"][nome] = dict(eventi=len(s), lordo_unita=float(unita(s, "lordo").mean()), netto_unita=float(unita(s, "netto").mean()),
                               netto_somma=float(y.sum()), rendimento_annuo=float((1 + y).prod() ** (260 / len(y)) - 1))
    d["per_anno_eventi"] = {int(a): dict(riunioni=len(g), con_prezzi=int((g.quota > 0).sum()), coppie=float(g[g.quota > 0].coppie.mean()) if (g.quota > 0).any() else 0.0,
                                         lordo_unita=float(unita(g, "lordo").mean()), netto_unita=float(unita(g, "netto").mean())) for a, g in e.groupby(e.index.year)}
    o = e.netto.sort_values(ascending=False)
    tot = float(e.netto.sum())
    d["cinque_migliori"] = dict(eventi={str(k.date()): float(v_) for k, v_ in o.head(5).items()}, somma=float(o.head(5).sum()), somma_tutti=tot, senza=tot - float(o.head(5).sum()))
    d["cinque_peggiori"] = {str(k.date()): float(v_) for k, v_ in o.tail(5).items()}
    return d


def salva_operazioni(r, nome):
    r = r.assign(netto=r.netto2, differenza=r.differenza2, scarto=r.scarto2)
    r[["entrata", "uscita", "coppia", "lato", "peso", "lordo", "differenza", "scarto", "notte", "netto"]].sort_values(["entrata", "coppia"]).to_csv(
        Q / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")


def registra(righe):
    f = Q / "varianti.csv"
    vecchie = pd.read_csv(f)
    nuove = pd.DataFrame(righe).assign(ora=ADESSO).reindex(columns=vecchie.columns)
    nuove.to_csv(f, mode="a", header=False, index=False)


def riga(versione, coppie, d, esito="informa"):
    return dict(versione=versione, coppie=coppie, periodo="2000-2012", operazioni=d.get("operazioni"), sharpe=round(d["sharpe"], 4) if "sharpe" in d else "", esito=esito)


def condizioni(d, cf):
    return dict(uno=dict(netto_somma=d["netto_somma"], conto_finale=d["conto_finale"], vale=bool(d["netto_somma"] > 0 and d["conto_finale"] > 1)),
                due=dict(lordo_unita=d["evento_lordo_unita"], altri=cf["altri"], t=cf["t"], vale=bool(d["evento_lordo_unita"] >= 0.0007 and cf["differenza"] > 0 and cf["t"] >= 1.65)),
                tre=dict(anni_in_perdita=d["anni_in_perdita"], vale=bool(len(d["anni_in_perdita"]) <= 4)))


def principale():
    decisioni = [pd.Timestamp(x) for x in M.riunioni().data]
    fed = set(decisioni)
    altri_g = [d for d in M.calendario()[1:] if d not in fed]
    t = scorri(giorni_e_prima(decisioni), percorso=True)
    o = scorri(giorni_e_prima(altri_g))
    print(flush=True)
    num, reg, per_evento = {"misura_differenza": {c: M.misura(c) for c in M.GRUPPO}}, [], []

    for v in "AB":
        r = pesa(t, v)
        x = M.serie(r)
        e = eventi(r, decisioni)
        d = riassunto(x, r, e)
        d["dentro_il_giorno"] = M.dentro_il_giorno(r)
        d["notti_in_piu"] = int((r.notti > 1).sum())
        d["uscite_in_ritardo_oltre_5_minuti"] = int((r.ritardo > 5).sum())
        ro = pesa(o, v)
        eo = eventi(ro, altri_g)
        d["altri_giorni"] = dict(giorni=len(eo), con_prezzi=int((eo.quota > 0).sum()), lordo=confronto(unita(e, "lordo"), unita(eo, "lordo")),
                                 netto=confronto(unita(e, "netto"), unita(eo, "netto")),
                                 lordo_solo_con_prezzi=confronto(unita(e[e.quota > 0], "lordo"), unita(eo[eo.quota > 0], "lordo")),
                                 per_anno={int(a): float(unita(g, "lordo").mean()) for a, g in eo.groupby(eo.index.year)})
        d["condizioni"] = condizioni(d, d["altri_giorni"]["lordo"])
        num[v] = d
        x.rename("netto").rename_axis("giorno").to_csv(Q / f"serie_{v}.csv", float_format="%.10f")
        salva_operazioni(r, v)
        per_evento.append(e[["lordo", "netto"]].assign(versione=v).rename_axis("data").reset_index())
        esito = ("confermata" if all(c["vale"] for c in d["condizioni"].values()) else "non confermata") if v == "A" else "informa"
        reg.append(riga(v, "gruppo 9", d, esito))
        reg.append(riga(f"{v}, altri giorni (confronto)", "gruppo 9", dict(operazioni=len(ro))))
        if v == "A":
            for volte, nome in ((3, "A, spese triple"), (6, "A, triple di quelle raddoppiate")):
                y = M.serie(r, volte)
                dd = riassunto(y, r, eventi(r, decisioni, volte), volte)
                num[nome] = dd
                reg.append(riga(nome, "gruppo 9", dd))
    pd.concat(per_evento)[["data", "versione", "lordo", "netto"]].to_csv(Q / "per_evento.csv", index=False, float_format="%.8f")

    # sole le coppie-anno della lettura alla lettera
    ok = pd.read_csv(Q / "orologio.csv")
    ok = {(r.coppia, r.anno) for r in ok[ok.dentro].itertuples()}
    filtro = lambda z: z[[(c, d.year) in ok for c, d in zip(z.coppia, z.data)]]
    r = filtro(pesa(t, "A"))
    x = M.serie(r)
    e = eventi(r, decisioni)
    d = riassunto(x, r, e, soli_presenti=True)
    eo = eventi(filtro(pesa(o, "A")), altri_g)
    d["altri_giorni"] = confronto(unita(e[e.quota > 0], "lordo"), unita(eo[eo.quota > 0], "lordo"))
    d["condizioni"] = condizioni(d, d["altri_giorni"])
    d["coppie_anno"] = len(ok)
    num["A, 62 coppie-anno"] = d
    reg.append(riga("A, sole coppie-anno alla lettera (confronto)", "gruppo 9", d))

    # coppie da sole, una volta il conto
    righe = []
    for c in M.GRUPPO:
        r = t[t.coppia == c].assign(peso=1.0)
        x = M.serie(r)
        e = eventi(r, decisioni)
        d = riassunto(x, r, e, soli_presenti=True)
        righe.append(dict(coppia=c, valuta=M.valuta(c), **{k: d[k] for k in ("operazioni", "netto_somma", "rendimento_annuo", "sharpe", "t", "discesa_max", "somma_lordo",
                                                                             "somma_differenza", "somma_scarto", "notte_pagata", "notte_incassata", "somma_netto",
                                                                             "evento_lordo_unita", "evento_netto_unita")},
                          primo_anno=int(r.data.dt.year.min()), anni_in_perdita=" ".join(map(str, d["anni_in_perdita"]))))
        reg.append(riga("A, coppia da sola", c, d))
    pd.DataFrame(righe).sort_values("rendimento_annuo", ascending=False).to_csv(Q / "per_coppia.csv", index=False, float_format="%.6f")
    (Q / "numeri.json").write_text(json.dumps(num, indent=1, default=str))
    registra(reg)
    print("fatto", flush=True)


if __name__ == "__main__":
    principale()
