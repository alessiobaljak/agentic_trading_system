"""Prova 042 (regole: REGOLE.md; letture: AMBIGUITA.md).  python3 -m forex.ricerca.prova_042.prova controllo | calcolo"""
import random
import sys
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import spese, esame, vault
from forex.ricerca.prova_042 import controlli as C, differenze as D

QUI = Path(__file__).parent; DP = C.DP; LEVA = 5; SEME = 1; CINQUE = pd.Timedelta(minutes=5)
S = spese.scarto("USDJPY")
SCENARI = ("allora", "oggi_x2", "senza_scarto", "diff_doppia", "vecchia_spesa")
M = C.minuti(); IDX = M.index; APRE = M["o"].to_numpy(float)
ALLORA = D.tabella()
OGGI2 = spese._tabella()["USDJPY"][:108].mean(axis=0) * 2            # media 2016-2024 della differenza di mercato (senza commissione), per 2


def prezzo(t, limite=True):
    i = IDX.searchsorted(t)
    if i >= len(IDX) or (limite and IDX[i] - t > CINQUE): return None, None
    return IDX[i], APRE[i]


def ny(t):
    return t.tz_localize("UTC").tz_convert("America/New_York")


def costi(scen, ta, fine_mese):
    """(differenza tutta, scarto dell'acquisto, scarto della vendita). La vendita di ogni tratto è l'ordine delle 9:55."""
    n = ny(ta); m = 3 if fine_mese else 1
    dm = float(OGGI2[n.dayofweek, n.hour] if scen == "oggi_x2" else ALLORA[ta.year - 2000][n.dayofweek, n.hour])
    if scen == "diff_doppia": dm *= 2
    d = (dm + 0.0001) * m if scen == "vecchia_spesa" else dm * m + spese.RICARICO
    s = 0.0 if scen == "senza_scarto" else S
    return d, s, s * m


def operazioni(giorni):
    righe, saltati, senza_vendita = [], [], []
    for g in giorni:
        te, pe = prezzo(C.utc(g, "08:00"))
        if te is None: saltati.append(g); continue
        t955 = C.utc(g, "09:55"); tu, pu = prezzo(t955, limite=False)
        gambe = [(1, te, pe, tu, pu)]
        if tu - t955 <= CINQUE:
            tf, pf = prezzo(C.utc(g, "11:00"), limite=False)
            gambe.append((-1, tu, pu, tf, pf))
        else:
            senza_vendita.append(g)
        for lato, a, x, b, y in gambe:
            if (ny(a) + pd.Timedelta(hours=7)).date() != (ny(b) + pd.Timedelta(hours=7)).date():
                raise RuntimeError(f"un'operazione passa le 17:00 di New York: {g.date()}")
            dentro = M.loc[a:b - pd.Timedelta(minutes=1)]
            contro = (dentro["l"].min() / x - 1) if lato > 0 else -(dentro["h"].max() / x - 1)
            ta, pa, pv = (a, x, y) if lato > 0 else (b, y, x)
            r = dict(giorno=g, lato=lato, entrata_utc=a, uscita_utc=b, lordo=lato * (y - x) / y, fine_mese=int(g.is_month_end),
                     peggiore=min(0.0, float(contro)))
            for sc in SCENARI:
                d, sa, sv = costi(sc, ta, g.is_month_end)
                r["netto_" + sc] = (pv * (1 - sv) - pa * (1 + d) * (1 + sa)) / y
                r["diff_" + sc] = pa * d / y
            righe.append(r)
    return pd.DataFrame(righe), saltati, senza_vendita


def calendario():
    g = pd.bdate_range(C.INIZIO, C.FINE)
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def serie(op, colonna):
    cal = calendario()
    r = (1 + LEVA * op[colonna]).groupby(op["giorno"]).prod() - 1
    dove = cal[cal.searchsorted(r.index)]
    r = (1 + r).groupby(dove).prod() - 1
    return r.reindex(cal, fill_value=0.0)


def misure(x):
    conto = np.cumprod(1 + x.to_numpy()); somma = x.groupby(x.index.year).sum(); comp = (1 + x).groupby(x.index.year).prod() - 1
    return dict(somma=float(x.sum()), finale=float(conto[-1]), annuo=float(conto[-1] ** (260 / len(x)) - 1), sharpe=esame.sharpe(x),
                discesa=float((conto / np.maximum(1, np.maximum.accumulate(conto)) - 1).min()), per_anno=comp,
                in_perdita=[int(a) for a in somma.index if not (somma[a] > 0 and comp[a] > 0)], mesi=esame.mesi_in_guadagno(x))


def registra(v, esito, n="", m=None, nota=""):
    f = QUI / "varianti.csv"
    vals = [pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%S"), v, SEME, esito, n]
    vals += [f"{m['sharpe']:.4f}", f"{m['annuo']:.5f}", f"{m['discesa']:.5f}"] if m else ["", "", ""]
    with f.open("a") as h: h.write(",".join(map(str, vals + [nota.replace(",", ";")])) + "\n")


def controllo():
    op, _, _ = operazioni(C.scadenze()); rnd = random.Random(SEME)
    scelte = [rnd.choice(list(op.index[op.lato == 1])), rnd.choice(list(op.index[op.lato == -1])), rnd.choice(list(op.index[op.fine_mese == 1]))]
    anni = list(range(2000, 2016))
    tabelle = {a: pd.read_csv(D.usato(a)[1]).set_index(["giorno", "ora"])["media"].to_dict() for a in anni}

    def cella(a, g, h):
        if (g, h) in tabelle[a]: return tabelle[a][(g, h)]
        vicine = [tabelle[a][(k, h)] for k in range(4) if (k, h) in tabelle[a]]
        return sum(vicine) / len(vicine) if g < 4 and vicine else None

    out, priv = [], []
    for i in scelte:
        r = op.loc[i]; te, tu = r.entrata_utc, r.uscita_utc
        grezzi = pd.read_parquet(QUI.parent / f"dati/minuti/USDJPY_{te.year}.parquet")
        pe, pu = float(grezzi.loc[te, "o"]), float(grezzi.loc[tu, "o"])
        ta = te if r.lato > 0 else tu; n = ta.tz_localize("UTC").tz_convert("America/New_York")
        valori = [v for v in (cella(a, n.dayofweek, n.hour) for a in anni) if v is not None]
        mediana = float(np.median(valori)); dell_anno = cella(ta.year, n.dayofweek, n.hour)
        dm = max(mediana, dell_anno if dell_anno is not None else mediana)
        m = 3 if r.fine_mese else 1; d = dm * m + 0.00007; sa, sv = 0.00002, 0.00002 * m
        pa, pv = (pe, pu) if r.lato > 0 else (pu, pe)
        netto = (pv * (1 - sv) - pa * (1 + d) * (1 + sa)) / pu
        out.append(f"| {r.giorno.date()} | {'compra' if r.lato > 0 else 'vende'} | {te + pd.Timedelta(hours=9):%d/%m %H:%M} | {tu + pd.Timedelta(hours=9):%H:%M} | {n:%a %H:%M} | "
                   f"{'sì' if r.fine_mese else 'no'} | {r.lordo * 1e4:+.3f} | {d * 1e4:.3f} | {(sa + sv) * 1e4:.2f} | {netto * 1e4:+.3f} | {r.netto_allora * 1e4:+.3f} |")
        priv.append(f"{r.giorno.date()} lato {r.lato} entrata {te} {pe:.3f} uscita {tu} {pu:.3f} differenza {d:.8f} netto {netto:.8f}")
        assert abs(netto - r.netto_allora) < 2e-7, (r.giorno, netto, r.netto_allora)
    (DP / "controllo_a_mano.txt").write_text("\n".join(priv) + "\n")
    (QUI / "controllo_a_mano.md").write_text("| giorno | verso | entrata (Tokyo) | uscita (Tokyo) | acquisto (New York) | fine mese | lordo pb | differenza pb | scarto pb | netto a mano pb | netto programma pb |\n|" + "---|" * 11 + "\n" + "\n".join(out) + "\n")
    print("\n".join(out))


def ore_forti(t):
    """Quanti ordini cadono entro 5 minuti dalle ore della scheda con la spesa per 3, e quanti fra le 16:55 e le 17:00 di New York."""
    n = 0; u = t.tz_localize("UTC")
    for fuso, ore in (("America/New_York", (510, 600, 840)), ("Europe/London", (570, 720)), ("Europe/Berlin", (825,))):
        x = u.tz_convert(fuso); m = x.hour * 60 + x.minute
        for o in ore: n += int((abs(m - o) <= 5).sum())
    x = u.tz_convert("America/New_York")
    return n, int(((x.hour == 16) & (x.minute >= 55)).sum())


def welch(a, b):
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))


def calcolo():
    try:
        sc = C.scadenze(); op, salt, senza = operazioni(sc)
        altri = pd.DatetimeIndex([g for g in pd.date_range(C.INIZIO, C.FINE) if C.lavorativo(g) and g not in sc])
        oa, _, _ = operazioni(altri)
        ver = {"B": op, "A": op[op.lato == 1]}
        tutte = {(v, s): serie(o, "netto_" + s) for v, o in ver.items() for s in SCENARI}
        for x in tutte.values(): vault.controlla_serie(x)
    except Exception as e:
        registra("B", "errore " + type(e).__name__, nota=str(e)[:100]); raise
    mis = {k: misure(x) for k, x in tutte.items()}
    for (v, s), m in mis.items():
        registra(v, "calcolata", len(ver[v]), m, ("spese di allora, giudicata" if v == "B" else "sola compra") if s == "allora" else "accanto: " + s)
    for v, nome in (("B", "serie_B"), ("A", "serie_A")):
        tutte[(v, "allora")].rename("netto").rename_axis("giorno").to_csv(QUI / f"{nome}.csv", float_format="%.8f")
    tutte[("B", "oggi_x2")].rename("netto").rename_axis("giorno").to_csv(QUI / "serie_B_oggi_x2.csv", float_format="%.8f")
    op.drop(columns=["peggiore"]).to_csv(QUI / "operazioni_B.csv.gz", index=False, float_format="%.8f", date_format="%Y-%m-%d %H:%M")

    giorno = lambda o: o.groupby("giorno").lordo.sum()
    g1, g2 = giorno(op), giorno(oa)
    pieni = lambda o: o.groupby("giorno").lordo.sum()[o.groupby("giorno").size() == 2]
    t3 = welch(g1, g2)
    c2 = {l: float(op[op.lato == l].lordo.mean()) for l in (1, -1)}
    out = [f"operazioni {len(op)} (compra {int((op.lato == 1).sum())}, vendi {int((op.lato == -1).sum())}); entrate mancanti {len(salt)}, vendite mancanti {len(senza)}",
           f"condizione 2: compra {c2[1] * 1e4:.3f} pb, vendi {c2[-1] * 1e4:.3f} pb (serve 2.000): {'passa' if min(c2.values()) >= 0.0002 else 'no'}",
           f"condizione 3: scadenze {g1.mean() * 1e4:.3f} pb ({len(g1)} giorni), altri {g2.mean() * 1e4:.3f} pb ({len(g2)}), t {t3:.2f}: {'passa' if g1.mean() > g2.mean() and t3 >= 2 else 'no'}",
           f"  solo giorni con i due tratti: {pieni(op).mean() * 1e4:.3f} contro {pieni(oa).mean() * 1e4:.3f} pb, t {welch(pieni(op), pieni(oa)):.2f}"]
    for l in (1, -1):
        out.append(f"  altri giorni, lato {l}: lordo {oa[oa.lato == l].lordo.mean() * 1e4:.3f} pb ({int((oa.lato == l).sum())})")
    for s in ("allora", "oggi_x2"):
        m = mis[("B", s)]
        out.append(f"{s}: condizione 1 somma {m['somma'] * 100:.1f}% conto finale x{m['finale']:.4f}: {'passa' if m['somma'] > 0 and m['finale'] > 1 else 'no'}; "
                   f"condizione 4 anni in perdita {len(m['in_perdita'])} {m['in_perdita']}: {'passa' if len(m['in_perdita']) <= 3 else 'no'}")
    for (v, s), m in mis.items():
        out.append(f"{v} {s}: annuo {m['annuo'] * 100:.2f}% sharpe {m['sharpe']:.2f} discesa {m['discesa'] * 100:.1f}% mesi su 100 {m['mesi']:.1f} anni in perdita {len(m['in_perdita'])} somma {m['somma'] * 100:.1f}% finale x{m['finale']:.4f}")
    anno = op.giorno.dt.year
    tab = pd.DataFrame({f"{v}_{s}%": mis[(v, s)]["per_anno"] * 100 for v in ver for s in ("allora", "oggi_x2")})
    for l, n in ((1, "C"), (-1, "V")):
        x = op[op.lato == l].groupby(anno)
        tab[n + "_lordo"] = x.lordo.mean() * 1e4; tab[n + "_netto"] = x.netto_allora.mean() * 1e4; tab[n + "_netto_o2"] = x.netto_oggi_x2.mean() * 1e4
    tab["diff_allora"] = op.groupby(anno).diff_allora.mean() * 1e4; tab["diff_o2"] = op.groupby(anno).diff_oggi_x2.mean() * 1e4
    tab["op"] = op.groupby(anno).size()
    tab["entrate_mancanti"] = pd.Series([g.year for g in salt], dtype=int).value_counts(); tab = tab.fillna({"entrate_mancanti": 0})
    out.append(tab.round(2).to_string())

    def pezzo(nome, filtro_op, filtro_giorni):
        o = op[filtro_op]; r = [f"{nome}: n {len(o)}"]
        for l in (1, -1):
            x = o[o.lato == l]
            r.append(f"lato {l} lordo {x.lordo.mean() * 1e4:.3f} netto {x.netto_allora.mean() * 1e4:.3f} netto_o2 {x.netto_oggi_x2.mean() * 1e4:.3f}")
        for s in ("allora", "oggi_x2"):
            y = tutte[("B", s)]; y = y[filtro_giorni(y.index)]
            r.append(f"{s} composto {((1 + y).prod() - 1) * 100:.1f}% annuo {((1 + y).prod() ** (260 / len(y)) - 1) * 100:.2f}%")
        return " | ".join(r)

    for nome, a, b in (("2000-2007", 2000, 2007), ("2008-2015", 2008, 2015), ("2014-2015", 2014, 2015)):
        out.append(pezzo(nome, anno.between(a, b), lambda i, a=a, b=b: (i.year >= a) & (i.year <= b)))
        h1 = g1[g1.index.year.isin(range(a, b + 1))]; h2 = g2[g2.index.year.isin(range(a, b + 1))]
        out.append(f"  scadenze contro altri {h1.mean() * 1e4:.3f} / {h2.mean() * 1e4:.3f} pb, t {welch(h1, h2):.2f}")
    out.append("tutto, per operazione (pb): " + " | ".join(f"lato {l}: lordo {x.lordo.mean() * 1e4:.3f} " + " ".join(f"netto_{s} {x['netto_' + s].mean() * 1e4:.3f}" for s in SCENARI)
                                                   + f" diff_allora {x.diff_allora.mean() * 1e4:.3f} diff_o2 {x.diff_oggi_x2.mean() * 1e4:.3f}" for l, x in op.groupby("lato")))
    for s in ("allora", "oggi_x2"):
        y = tutte[("B", s)]; top = y.nlargest(10)
        out.append(f"{s}: dieci giorni migliori somma {top.sum() * 100:.1f}% su totale {y.sum() * 100:.1f}%; senza di loro composto {((1 + y.drop(top.index)).prod() - 1) * 100:.2f}%; "
                   f"migliore {top.index[0].date()} {top.iloc[0] * 100:.2f}%; peggiore {y.idxmin().date()} {y.min() * 100:.2f}%")
    ds = op.groupby(["giorno"]).agg(l=("lordo", "sum"), a=("netto_allora", "sum"), o=("netto_oggi_x2", "sum"))
    nomi = ("lun", "mar", "mer", "gio", "ven")
    x = ds.groupby(ds.index.dayofweek).mean() * 1e4; n = ds.groupby(ds.index.dayofweek).size()
    out.append("giorno di Tokyo (pb al giorno lordo/allora/oggi_x2): " + "; ".join(f"{nomi[k]} n {n[k]} {r.l:.2f}/{r.a:.2f}/{r.o:.2f}" for k, r in x.iterrows()))
    j = op[op.giorno == pd.Timestamp("2015-01-15")]
    out.append("15 gennaio 2015: " + (", ".join(f"lato {r.lato} lordo {r.lordo * 1e4:.2f} netto {r.netto_allora * 1e4:.2f} pb peggiore {r.peggiore * 1e4:.1f} pb" for r in j.itertuples()) or "nessuna operazione")
               + f"; conto quel giorno {tutte[('B', 'allora')].get(pd.Timestamp('2015-01-15'), 0) * 100:.2f}%")
    w = op.loc[op.peggiore.idxmin()]
    out.append(f"perdita peggiore dentro l'operazione, x5: {w.peggiore * 500:.2f}% il {w.giorno.date()} lato {int(w.lato)}")
    prevista = pd.DatetimeIndex([C.utc(g, "09:55" if l > 0 else "11:00") for g, l in zip(op.giorno, op.lato)])
    rit = (pd.DatetimeIndex(op.uscita_utc) - prevista)
    out.append(f"uscite oltre 5 minuti {int((rit > CINQUE).sum())}, massimo {rit.max()}")
    forti, chiusura = ore_forti(pd.DatetimeIndex(list(op.entrata_utc) + list(op.uscita_utc)))
    out.append(f"ordini vicino alle ore per 3: {forti}; fra 16:55 e 17:00 NY: {chiusura}; notti 0 (altrimenti il programma si ferma)")
    m9 = op[(op.giorno >= "2009-05-01") & (op.giorno <= "2009-05-31")]
    out.append(f"maggio 2009: n {len(m9)}, somma netto allora x5 {m9.netto_allora.sum() * 500:.2f}%; operazioni di fine mese {int(op.fine_mese.sum())}")
    (DP / "uscita_calcolo.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    {"controllo": controllo, "calcolo": calcolo}[sys.argv[1]]()
