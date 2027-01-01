"""Prova 028: calcolo di tutte le versioni. Scrive serie, operazioni e numeri; nessun risultato in questo file."""
import json
import pandas as pd
from forex.ricerca import esame as E
from forex.ricerca.prova_028 import motore as M

Q = M.QUI
USCITE = dict(A=(16, 0), B=(16, 0), C=(13, 55))
ADESSO = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")


def pesi(v, coppie, de, peso_solo=None):
    """Peso di ogni coppia (frazione del conto) nel giorno di entrata de."""
    if v != "B":
        return {c: peso_solo or 3 / len(coppie) for c in coppie}
    t = M.tassi(de.year < 2016).loc[de]
    su = [c for c in coppie if t[M.valuta(c)] > t["USD"]]
    return {c: peso_solo or min(3 / len(su), 1.0) for c in su}


def serie(righe, prima=False, doppia=False):
    """Guadagno del conto giorno per giorno da righe pesate (una per coppia e decisione)."""
    x = pd.Series(0.0, index=M.calendario(prima))
    for _, g in righe.groupby("data"):
        netto = (g.peso * g["netto_doppia" if doppia else "netto"]).sum()
        g1 = (g.peso * g["g1_doppia" if doppia else "g1"]).sum()
        a, b = g.giorno_entrata.min(), g.giorno_uscita.max()
        x[a] += g1
        x[b] += (netto - g1) / (1 + g1)
    return x


def dentro_il_giorno(righe):
    """Perdita peggiore dentro un giorno di scambio (dalle 17:00), minuto per minuto."""
    peggio = (0.0, None)
    for d, g in righe.groupby("data"):
        p = pd.concat([r.percorso * r.peso for r in g.itertuples()], axis=1).sort_index().ffill().fillna(0).sum(axis=1)
        t17 = g.t17.iloc[0]
        prima, dopo = p[p.index <= t17], p[p.index > t17]
        base = float(prima.iloc[-1]) if len(prima) else 0.0
        for quale, v in (("entrata", prima.min()), ("uscita", (dopo.min() - base) / (1 + base))):
            if v < peggio[0]:
                peggio = (float(v), f"{d.date()} ({quale})")
    return peggio


def scorri(coppie, giorni, prima=False, percorso=False, uscite=("A", "C")):
    """Operazioni per uscita: A (16:00, serve anche a B) e C (13:55)."""
    out = {u: [] for u in uscite}
    saltate = []
    for c in coppie:
        for u in uscite:
            for de, du in giorni:
                r = M.operazione(c, de, du, USCITE[u], prima, percorso)
                if r is None:
                    saltate.append((c, str(du.date()), u))
                else:
                    r["de"] = de
                    out[u].append(r)
    return {u: pd.DataFrame(v) for u, v in out.items()}, saltate


def versione(v, ops, coppie, peso_solo=None):
    t = ops["C" if v == "C" else "A"]
    w = {de: pesi(v, coppie, de, peso_solo) for de in t.de.unique()}
    p = pd.Series([w[r.de].get(r.coppia, 0.0) if r.coppia in coppie else 0.0 for r in t.itertuples()], index=t.index, dtype=float)
    return t.assign(peso=p)[p > 0]


def registra(righe):
    f = Q / "varianti.csv"
    pd.DataFrame(righe).assign(ora=ADESSO).to_csv(f, mode="a", header=not f.exists(), index=False)


def riassunto(r, x, prima=False):
    """Somme in frazione del conto."""
    d = dict(operazioni=len(r), netto_somma=float(x.sum()))
    for k in ("lordo", "differenza", "scarto", "netto"):
        d[k] = float((r.peso * r[k]).sum())
    d["notte_pagata"] = float((r.peso * r.notte.clip(upper=0)).sum())
    d["notte_incassata"] = float((r.peso * r.notte.clip(lower=0)).sum())
    return d


def esito(x, r, sharpe, lista):
    e = E.esame(x, lista)
    e.update(riassunto(r, x))
    ev = r.assign(a=r.peso * r.netto, b=r.peso * r.lordo).groupby("data")[["b", "a"]].sum()
    e.update(eventi=len(ev), evento_lordo=float(ev.b.mean()), evento_netto=float(ev.a.mean()), eventi_in_guadagno=float((ev.a > 0).mean()))
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    con = sorted({(d.year, d.month) for d in ev.index})
    e["mesi_con_operazioni"], e["mesi_con_operazioni_in_guadagno"] = len(con), float((m.loc[con] > 0).mean() * 100)
    y = serie(r, doppia=True)
    e2 = E.esame(y, lista)
    e["differenza_doppia"] = {k: e2[k] for k in ("rendimento_annuo", "anni_in_perdita", "t_robusto", "probabilita")}
    e["giorni_difficili"] = {d: float(x.get(pd.Timestamp(d), 0.0)) for d in ("2016-10-07", "2019-01-03", "2024-08-05")}
    e["anno_evento"] = {int(a): dict(eventi=len(g), lordo=float(g.b.sum()), netto=float(g.a.sum())) for a, g in ev.groupby(ev.index.year)}
    t = r.assign(a=r.peso * r.netto, b=r.peso * r.lordo, v=r.coppia.map(M.valuta))
    e["per_valuta"] = {k: dict(lordo=float(g.b.sum()), netto=float(g.a.sum()), operazioni=len(g)) for k, g in t.groupby("v")}
    return e, ev


def salva_operazioni(r, nome):
    r[["entrata", "uscita", "coppia", "lato", "peso", "lordo", "differenza", "scarto", "notte", "netto"]].sort_values(["entrata", "coppia"]).to_csv(
        Q / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")


def principale():
    tutti = M.coppie_di_giorni(M.decisioni())
    num = {"decisioni": len(tutti)}

    # gruppo
    ops, saltate = scorri(M.GRUPPO, tutti, percorso=True)
    ver = {v: versione(v, ops, M.GRUPPO) for v in "ABC"}
    ser = {v: serie(r) for v, r in ver.items()}
    lista = [E.sharpe(ser[v]) for v in "ABC"]
    ev_tutti = []
    for v, r in ver.items():
        e, ev = esito(ser[v], r, E.sharpe(ser[v]), lista)
        e["dentro_il_giorno"] = dentro_il_giorno(r)
        e["notti_in_piu"] = int((r.notti > 1).sum()); e["uscite_in_ritardo_oltre_5_minuti"] = int((r.ritardo > 5).sum())
        e["ordini_per_tre"] = int(sum((a == 3) + (b == 3) for a, b in r.per3))
        num[v] = e
        ser[v].rename("netto").rename_axis("giorno").to_csv(Q / f"serie_{v}.csv", float_format="%.10f")
        salva_operazioni(r, v)
        ev_tutti.append(ev.rename(columns={"b": "lordo", "a": "netto"}).assign(versione=v))
        registra([dict(versione=v, coppie="gruppo 9", periodo="2016-2024", operazioni=len(r), sharpe=e["sharpe"], t=e["t_robusto"], probabilita=e["probabilita"],
                       rendimento_annuo=e["rendimento_annuo"], esito=e["scritta"])])
    pd.concat(ev_tutti).rename_axis("data").reset_index()[["data", "versione", "lordo", "netto"]].to_csv(Q / "per_evento.csv", index=False, float_format="%.8f")
    num["saltate_gruppo"] = saltate
    (Q / "numeri.json").write_text(json.dumps(num, indent=1, default=str))
    print("gruppo fatto", flush=True)

    # coppie da sole
    ops1, salt1 = scorri(M.COL_DOLLARO, tutti)
    sole = {(c, v): versione(v, ops1, [c], peso_solo=1.0) for c in M.COL_DOLLARO for v in "ABC"}
    xs = {k: serie(r) if len(r) else pd.Series(0.0, index=M.calendario()) for k, r in sole.items()}
    lista1 = [E.sharpe(x) for x in xs.values()]
    righe, reg = [], []
    for (c, v), x in xs.items():
        r, e = sole[c, v], E.esame(x, lista1)
        reg.append(dict(versione=v, coppie=c, periodo="2016-2024", operazioni=len(r), sharpe=e["sharpe"], t=e["t_robusto"], probabilita=e["probabilita"],
                        rendimento_annuo=e["rendimento_annuo"], esito=e["scritta"]))
        if v == "A":
            d = riassunto(r, x)
            righe.append(dict(coppia=c, valuta=M.valuta(c), **d, rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t=e["t_robusto"], probabilita=e["probabilita"],
                              discesa_max=e["discesa_max"], mesi_in_guadagno=e["mesi_in_guadagno"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), esito=e["scritta"]))
    registra(reg)
    pd.DataFrame(righe).sort_values("rendimento_annuo", ascending=False).to_csv(Q / "per_coppia.csv", index=False, float_format="%.6f")
    num["saltate_sole"] = salt1
    (Q / "numeri.json").write_text(json.dumps(num, indent=1, default=str))
    print("coppie fatte", flush=True)

    # gli altri giorni
    fed = set(M.decisioni())
    altri = M.coppie_di_giorni([d for d in M.calendario() if d not in fed])
    o, salt2 = scorri(M.GRUPPO, altri, uscite=("A",))
    r = o["A"].assign(peso=1 / 3)
    ev = r.assign(a=r.peso * r.netto, b=r.peso * r.lordo).groupby("data")[["b", "a"]].sum()
    a = pd.read_csv(Q / "per_evento.csv", parse_dates=["data"]).query("versione=='A'")
    diff = lambda x, y: dict(differenza=float(x.mean() - y.mean()), t=float((x.mean() - y.mean()) / (x.var() / len(x) + y.var() / len(y)) ** .5))
    num["altri_giorni"] = dict(giorni=len(ev), lordo=float(ev.b.mean()), netto=float(ev.a.mean()), in_guadagno=float((ev.a > 0).mean()), saltate=len(salt2),
                               confronto_lordo=diff(a.lordo, ev.b), confronto_netto=diff(a.netto, ev.a),
                               per_anno={int(k): dict(lordo=float(g.b.mean()), netto=float(g.a.mean())) for k, g in ev.groupby(ev.index.year)})
    registra([dict(versione="A, altri giorni (confronto)", coppie="gruppo 9", periodo="2016-2024", operazioni=len(r), rendimento_annuo="", esito="informa")])
    (Q / "numeri.json").write_text(json.dumps(num, indent=1, default=str))
    print("altri giorni fatti", flush=True)

    # 2013-2015
    M.minuti.cache_clear()
    prima = M.coppie_di_giorni(M.decisioni(True), prima=True)
    o, salt3 = scorri(M.GRUPPO, prima, prima=True, percorso=True, uscite=("A",))
    r = o["A"].assign(peso=1 / 3)
    x = serie(r, prima=True)
    ev = r.assign(a=r.peso * r.netto, b=r.peso * r.lordo).groupby("data")[["b", "a"]].sum()
    conto = (1 + x).cumprod()
    num["prima"] = dict(**riassunto(r, x), eventi=len(ev), evento_lordo=float(ev.b.mean()), evento_netto=float(ev.a.mean()), sharpe=E.sharpe(x),
                        rendimento_annuo=float(conto.iloc[-1] ** (260 / len(x)) - 1), discesa_max=float((conto / conto.cummax().clip(lower=1) - 1).min()),
                        per_anno={int(k): float((1 + g).prod() - 1) for k, g in x.groupby(x.index.year)}, mesi_in_guadagno=E.mesi_in_guadagno(x),
                        gennaio_2015_15=float(x[pd.Timestamp("2015-01-15")]), dentro_il_giorno=dentro_il_giorno(r), saltate=salt3)
    x.rename("netto").rename_axis("giorno").to_csv(Q / "serie_A_2013_2015.csv", float_format="%.10f")
    salva_operazioni(r, "A_2013_2015")
    registra([dict(versione="A, 2013-2015 (controllo)", coppie="gruppo 9", periodo="2013-2015", operazioni=len(r), sharpe=num["prima"]["sharpe"],
                   rendimento_annuo=num["prima"]["rendimento_annuo"], esito="informa")])
    (Q / "numeri.json").write_text(json.dumps(num, indent=1, default=str))
    print("fatto", flush=True)


if __name__ == "__main__":
    principale()
