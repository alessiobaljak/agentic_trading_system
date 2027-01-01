"""Prova 001 (regole: REGOLE.md; letture: AMBIGUITA.md).  python3 -m forex.ricerca.prova_001.prova controllo | calcolo"""
import sys, random
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import dati, spese, esame, vault
from forex.ricerca.prova_001.dati_controllo import scadenze, utc, lavorativo

QUI = Path(__file__).parent; DP = QUI.parent / "dati/p001"; LEVA = 5; SEME = 1
VERS = {"A": ("08:00", False), "B": ("08:00", True), "C": ("09:00", False)}
M = dati.minuti("USDJPY"); IDX = M.index; APRE = M["o"].to_numpy(float); S = spese.scarto("USDJPY"); CINQUE = pd.Timedelta(minutes=5)


def prezzo(t, limite=True):
    i = IDX.searchsorted(t)
    if i >= len(IDX) or (limite and IDX[i] - t > CINQUE): return None, None
    return IDX[i], APRE[i]


def giro(lato, te, pe, tu, pu, notizia, doppia=1):
    """Un'andata e ritorno. Rende (netto, lordo, differenza, scarto, notte) in frazione del valore."""
    ta, pa, tv, pv = (te, pe, tu, pu) if lato > 0 else (tu, pu, te, pe)          # acquisto, vendita
    m = 3 if notizia else 1
    d = float(spese.differenza("USDJPY", [ta])[0]) * m * doppia; sa = S * (m if ta == tu else 1); sv = S * (m if tv == tu else 1)
    netto = (pv * (1 - sv) - pa * (1 + d) * (1 + sa)) / pu
    lordo = lato * (pu - pe) / pu
    diff = pa * d / pu
    ny = lambda t: (t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    a, b = ny(te), ny(tu)                                                    # giorni di scambio: una notte per ogni 17:00 passata
    notti = pd.bdate_range(a, b - pd.Timedelta(days=1)) if b > a else []
    notte = float(spese.notte("USDJPY", notti, lato).sum()) if len(notti) else 0.0
    return netto + notte, lordo, diff, lordo - diff - netto, notte


def operazioni(versione, giorni, doppia=1):
    ora, due = VERS[versione]; righe = []; saltati = []
    for g in giorni:
        te, pe = prezzo(utc(g, ora))
        if te is None: saltati.append(g); continue
        t955 = utc(g, "09:55"); tu, pu = prezzo(t955, limite=False)
        ultimo = g.is_month_end
        gambe = [(1, te, pe, tu, pu, ultimo)]
        if due and tu - t955 <= CINQUE:
            tf, pf = prezzo(utc(g, "11:00"), limite=False)
            gambe.append((-1, tu, pu, tf, pf, ultimo))
        for lato, a, x, b, y, nz in gambe:
            n, l, d, s, i = giro(lato, a, x, b, y, nz, doppia)
            dentro = M.loc[a:b - pd.Timedelta(minutes=1)]
            contro = (dentro["l"].min() / x - 1) if lato > 0 else -(dentro["h"].max() / x - 1)
            righe.append(dict(giorno=g, lato=lato, entrata_utc=a, uscita_utc=b, lordo=l, differenza=d, scarto=s, notte=i, netto=n,
                              notizia=int(nz), peggiore=min(0.0, float(contro))))
    return pd.DataFrame(righe), saltati


def serie(op):
    cal = dati.calendario()
    r = (1 + LEVA * op["netto"]).groupby(op["giorno"]).prod() - 1
    dove = cal[cal.searchsorted(r.index)]                                          # 25 dicembre: al primo giorno di calendario dopo
    r = (1 + r).groupby(dove).prod() - 1
    return r.reindex(cal, fill_value=0.0)


def controllo():
    gg = random.Random(SEME).sample(list(scadenze()), 3); out = []; priv = []
    grezzi = {a: pd.read_parquet(QUI.parent / f"dati/minuti/USDJPY_{a}.parquet") for a in sorted({g.year for g in gg} | {g.year - 1 for g in gg if g.month == 1})}
    tab = pd.read_csv(QUI.parent / "differenze.csv"); tab = tab[tab.coppia == "USDJPY"]
    for g, v in zip(sorted(gg), ("A", "B", "C")):
        op, _ = operazioni(v, [g])
        for _, r in op.iterrows():
            te, tu = r.entrata_utc, r.uscita_utc; raw = grezzi[te.year]
            pe, pu = float(raw.loc[te, "o"]), float(raw.loc[tu, "o"])            # lettura diretta del file
            ta = te if r.lato > 0 else tu
            ny = ta.tz_localize("UTC").tz_convert("America/New_York")
            celle = tab[(tab.giorno == ny.dayofweek) & (tab.ora == ny.hour)].set_index("anno").media
            d = max(celle[ta.year], celle.median()) + 0.0001
            if r.notizia: d *= 3
            sa = sv = 0.00002
            if r.notizia: sa, sv = (sa * 3 if r.lato < 0 else sa), (sv * 3 if r.lato > 0 else sv)
            pa, pv = (pe, pu) if r.lato > 0 else (pu, pe)
            netto = (pv * (1 - sv) - pa * (1 + d) * (1 + sa)) / pu
            out.append(f"| {v} | {g.date()} | {'compra' if r.lato > 0 else 'vende'} | {te + pd.Timedelta(hours=9):%d/%m %H:%M} | {tu + pd.Timedelta(hours=9):%H:%M} | {ta.tz_localize('UTC').tz_convert('America/New_York'):%a %H:%M} | "
                       f"{r.lordo*1e4:+.2f} | {d*1e4:.3f} | {(sa+sv)*1e4:.2f} | {r.notte*1e4:.2f} | {netto*1e4:+.2f} | {r.netto*1e4:+.2f} |")
            priv.append(f"{v} {g.date()} lato {r.lato} entrata {te} {pe:.3f} uscita {tu} {pu:.3f} differenza {d:.8f} netto {netto:.8f}")
            assert abs(netto - r.netto) < 2e-7, (g, netto, r.netto)
    (DP / "controllo_a_mano.txt").write_text("\n".join(priv) + "\n")
    (QUI / "controllo_a_mano.md").write_text("| versione | giorno | verso | entrata (Tokyo) | uscita (Tokyo) | ora dell'acquisto a New York | lordo pb | differenza pb | scarto pb | interessi pb | netto a mano pb | netto programma pb |\n|" + "---|" * 12 + "\n" + "\n".join(out) + "\n")
    print("\n".join(out)); print("\n".join(priv))


def registra(v, esito, r=None, n=None):
    f = QUI / "varianti.csv"
    if not f.exists(): f.write_text("ora_utc,versione,seme,esito,operazioni,sharpe,rendimento_annuo,discesa_max,t_robusto,probabilita,nota\n")
    vals = [pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%S"), v, SEME, esito]
    vals += [n, f"{r['sharpe']:.4f}", f"{r['rendimento_annuo']:.5f}", f"{r['discesa_max']:.5f}", f"{r['t_robusto']:.3f}", f"{r['probabilita']:.4f}", r["scritta"].replace(",", ";")] if r else [n or "", "", "", "", "", "", ""]
    with f.open("a") as h: h.write(",".join(map(str, vals)) + "\n")


def calcolo():
    sc = scadenze(); ops, sr, salt = {}, {}, {}
    try:
        for v in VERS:
            ops[v], salt[v] = operazioni(v, sc); sr[v] = serie(ops[v]); vault.controlla_serie(sr[v])
    except Exception as e:
        registra(v, "errore " + type(e).__name__); raise
    sh = [esame.sharpe(sr[v]) for v in VERS]
    for v in VERS:
        r = esame.esame(sr[v], sh); op = ops[v]; registra(v, "calcolata", r, len(op))
        sr[v].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.8f")
        op.drop(columns=["peggiore"]).to_csv(QUI / f"operazioni_{v}.csv", index=False, float_format="%.8f", date_format="%Y-%m-%d %H:%M")
        g = sr[v]; anno = g.index.year; a = op.groupby(op.giorno.dt.year)
        print(f"== {v}: {r['scritta']}")
        print({k: round(r[k], 4) for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "giorni", "giorni_efficaci")}, "operazioni", len(op), "saltati", len(salt[v]))
        tab = pd.DataFrame({"rend%": {k: x * 100 for k, x in r["per_anno"].items()}, "op": a.size(), "lordo_pb": a.lordo.mean() * 1e4, "diff_pb": a.differenza.mean() * 1e4, "scarto_pb": a.scarto.mean() * 1e4,
                            "netto_pb": a.netto.mean() * 1e4, "saltati": pd.Series([x.year for x in salt[v]]).value_counts()}).fillna({"saltati": 0})
        print(tab.round(2).to_string())
        print("medie pb: lordo", round(op.lordo.mean() * 1e4, 3), "diff", round(op.differenza.mean() * 1e4, 3), "scarto", round(op.scarto.mean() * 1e4, 3), "netto", round(op.netto.mean() * 1e4, 3),
              "| positivi%", round(100 * (op.netto > 0).mean(), 1), "| notte", op.notte.sum(), "| notizie", op.notizia.sum(), "| peggiore dentro x5 %", round(op.peggiore.min() * 500, 2), op.loc[op.peggiore.idxmin(), "giorno"].date())
        for lato, x in op.groupby("lato"): print("  lato", lato, "n", len(x), "lordo", round(x.lordo.mean() * 1e4, 3), "netto", round(x.netto.mean() * 1e4, 3))
        d2, _ = operazioni(v, sc, doppia=2); r2 = esame.esame(serie(d2), sh)
        print("  differenza doppia:", round(r2["rendimento_annuo"] * 100, 2), "% anno; Sharpe", round(r2["sharpe"], 2), "; anni in perdita", r2["anni_in_perdita"])
        print("  giorni:", {d: (round(float(g[d]) * 100, 2), "scadenza" if pd.Timestamp(d) in sc else "no") for d in ("2016-10-07", "2019-01-03", "2024-08-05")})
        top = g.sort_values(); print("  peggiori%", {str(k.date()): round(x * 100, 2) for k, x in top.head(3).items()}, "migliori%", {str(k.date()): round(x * 100, 2) for k, x in top.tail(3).items()})
        print("  25 dicembre:", round(5e2 * op[(op.giorno.dt.month == 12) & (op.giorno.dt.day == 25)].netto.sum(), 2), "% somma; ritardo uscita >5 min:", int(sum((op.uscita_utc - pd.to_datetime([utc(x, "11:00" if l < 0 else "09:55") for x, l in zip(op.giorno, op.lato)]).values) > CINQUE)))
    altri = pd.DatetimeIndex([g for g in pd.date_range("2016-01-01", "2024-12-31") if lavorativo(g) and g not in sc])
    for v in VERS:
        o, _ = operazioni(v, altri)
        for lato, x in o.groupby("lato"):
            y = ops[v][ops[v].lato == lato]
            print(f"confronto {v} lato {lato}: scadenze lordo {y.lordo.mean()*1e4:.3f} pb (n {len(y)}), altri giorni {x.lordo.mean()*1e4:.3f} pb (n {len(x)})")
    print("differenza media entrata/uscita A (pb):", round(float(spese.differenza("USDJPY", ops["A"].entrata_utc).mean()) * 1e4, 3), round(float(spese.differenza("USDJPY", ops["A"].uscita_utc).mean()) * 1e4, 3))


if __name__ == "__main__":
    {"controllo": controllo, "calcolo": calcolo}[sys.argv[1]]()
