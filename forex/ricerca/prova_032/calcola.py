"""Calcolo delle versioni e delle letture. Prima: estrai.py. Le regole sono in REGOLE.md, le letture in AMBIGUITA.md."""
import datetime as dt
import subprocess
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.dati import calendario, guadagno, minuti, in_dollari
from forex.ricerca.esame import esame, sharpe, mesi_in_guadagno

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati" / "p032"
GRUPPO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in GRUPPO]
VALUTE = ["USD", "EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]
PRINCIPALE = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "CAD": ("USDCAD", -1)}
NY = "America/New_York"

T = {c: pd.read_parquet(DATI / f"ore_{c}.parquet") for c in TUTTE}
for _t in T.values():
    _t["p0"] = _t["p15"].shift(1)                # il giorno lun-ven precedente

# ---- finestre "per 3"
banche = pd.read_csv(QUI.parent / "banche_centrali.csv")
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
RIUNIONI = np.sort(np.array([pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(FUSI[r.banca]).tz_convert("UTC").tz_localize(None).value for r in banche.itertuples()], dtype="int64"))


def tripla(istanti):
    t = pd.DatetimeIndex(istanti).as_unit("ns")
    u = t.tz_localize("UTC")
    out = np.zeros(len(t), bool)

    def vicino(fuso, ora, minuto, valido):
        loc = u.tz_convert(fuso)
        m = loc.hour * 60 + loc.minute + loc.second / 60
        return (np.abs(np.asarray(m) - (ora * 60 + minuto)) <= 5) & valido

    sempre = np.ones(len(t), bool)
    for ora, mi in ((8, 30), (10, 0), (14, 0)):
        out |= vicino(NY, ora, mi, sempre)
    dal2020 = np.asarray(u.tz_convert("Europe/London").year >= 2020)
    out |= vicino("Europe/London", 7, 0, dal2020)
    out |= vicino("Europe/London", 9, 30, ~dal2020)
    out |= vicino("Europe/London", 12, 0, sempre)
    prima = np.asarray(t < pd.Timestamp("2022-07-01"))
    out |= vicino("Europe/Berlin", 13, 45, prima)
    out |= vicino("Europe/Berlin", 14, 15, ~prima)
    x = t.asi8
    i = np.searchsorted(RIUNIONI, x)
    for j in (np.clip(i - 1, 0, len(RIUNIONI) - 1), np.clip(i, 0, len(RIUNIONI) - 1)):
        out |= np.abs(x - RIUNIONI[j]) <= 5 * 60 * 10**9
    return out


# ---- segnale
def forze():
    r = pd.DataFrame({"USD": 0.0}, index=T["EURUSD"].index)
    for v, (c, s) in PRINCIPALE.items():
        r[v] = s * np.log(T[c]["p1"] / T[c]["p0"])
    return r[VALUTE].dropna()                    # solo i giorni validi


def soglia(x):
    return x.rolling(60).quantile(2 / 3).shift(1)


def incrocio(perdente, vincitrice):
    return (perdente + vincitrice, 1) if perdente + vincitrice in GRUPPO else (vincitrice + perdente, -1)


def scelte(versione):
    r = forze()
    ordine = np.argsort(r.to_numpy(), axis=1, kind="stable")
    v = r.to_numpy()
    d = pd.Series(v.max(1) - v.min(1), index=r.index)
    q = soglia(d)
    opera = (d > q) if versione != "B" else q.notna()
    coppie_ = [(0, -1), (1, -2)] if versione == "C" else [(0, -1)]
    peso = 1.5 if versione == "C" else 3.0
    righe = []
    for n, g in enumerate(r.index):
        if not opera.iloc[n]:
            continue
        for basso, alto in coppie_:
            c, lato = incrocio(VALUTE[ordine[n, basso]], VALUTE[ordine[n, alto]])
            righe.append((g, c, lato, peso))
    return pd.DataFrame(righe, columns=["giorno", "coppia", "lato", "peso"])


def scelte_sola(c):
    x = np.log(T[c]["p1"] / T[c]["p0"]).dropna()
    q = soglia(x.abs())
    s = x[(x.abs() > q) & (x != 0)]
    return pd.DataFrame({"giorno": s.index, "coppia": c, "lato": -np.sign(s.to_numpy()).astype(int), "peso": 1.0})


# ---- operazioni
def cambio(valuta, giorni):
    if valuta == "USD":
        return np.ones(len(giorni))
    s = in_dollari(valuta)
    i = s.index.searchsorted(giorni) - 1         # il giorno prima
    return np.where(i >= 0, s.to_numpy()[np.maximum(i, 0)], np.nan)


def giorno_di_scambio(t):
    return (t.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def operazioni(s, doppia=1.0):
    """Aggiunge a ogni scelta entrata, uscita, spese e netto. Le scelte senza prezzo d'entrata restano fuori."""
    parti = []
    for c, g in s.groupby("coppia"):
        t = T[c].loc[g["giorno"]]
        g = g.assign(te=t["te"].to_numpy(), tx=t["tx"].to_numpy(), pe=t["e"].to_numpy(), px=t["x"].to_numpy())
        g = g[g["pe"].notna() & g["px"].notna()].copy()
        if not len(g):
            continue
        g["entrata"] = pd.to_datetime(g["te"].astype("int64"))
        g["uscita"] = pd.to_datetime(g["tx"].astype("int64"))
        te, tx, lungo = pd.DatetimeIndex(g["entrata"]), pd.DatetimeIndex(g["uscita"]), g["lato"].to_numpy() > 0
        me, mx = np.where(tripla(te), 3.0, 1.0), np.where(tripla(tx), 3.0, 1.0)
        acquisto = pd.DatetimeIndex(np.where(lungo, te, tx))
        d = spese.differenza(c, acquisto) * np.where(lungo, me, mx) * doppia
        se, sx = spese.scarto(c) * me, spese.scarto(c) * mx
        pe, px = g["pe"].to_numpy(), g["px"].to_numpy()
        entra = np.where(lungo, pe * (1 + d + se), pe * (1 - se))
        esce = np.where(lungo, px * (1 - sx), px * (1 + d + sx))
        k1, k2 = cambio(c[3:], giorno_di_scambio(te)), cambio(c[3:], giorno_di_scambio(tx))
        k1, k2 = np.where(np.isnan(k1), 1, k1), np.where(np.isnan(k2), 1, k2)
        lato = g["lato"].to_numpy()
        g["lordo"] = guadagno(c, pe, px, lato, k1, k2)
        netto = guadagno(c, entra, esce, lato, k1, k2)
        g["differenza"] = d
        g["scarto"] = g["lordo"] - netto - d
        notti = []
        for a, b, l in zip(giorno_di_scambio(te), giorno_di_scambio(tx), lato):
            giorni = pd.bdate_range(a, b - pd.Timedelta(days=1)) if b > a else []
            notti.append(float(spese.notte(c, giorni, int(l)).sum()) if len(giorni) else 0.0)
        g["notte"] = notti
        g["netto"] = netto + g["notte"]
        g["per3_entrata"], g["per3_uscita"] = me > 1, mx > 1
        g["d_acquisto_per3"] = np.where(lungo, me, mx) > 1
        parti.append(g.drop(columns=["te", "tx", "pe", "px"]))
    return pd.concat(parti).sort_values(["giorno", "coppia"]).reset_index(drop=True)


def serie(op, cal, colonne=False):
    """Serie giornaliera del conto; i giorni fuori calendario vanno al giorno dopo."""
    i = cal.searchsorted(op["giorno"])
    ok = (op["giorno"] >= cal[0]).to_numpy() & (i < len(cal))
    o = op[ok].assign(g=cal[i[ok]], v=(op["peso"] * op["netto"])[ok])
    if colonne:
        return o.pivot_table(index="g", columns="coppia", values="v", aggfunc="sum").reindex(index=cal, columns=GRUPPO).fillna(0.0)
    return o.groupby("g")["v"].sum().reindex(cal, fill_value=0.0)


def dentro_il_giorno(op):
    """La perdita peggiore dentro il giorno, minuto per minuto, in frazione del conto."""
    pezzi = {}
    for c, g in op.groupby("coppia"):
        m = minuti(c, range(2014, 2025))
        t = m.index.as_unit("ns")
        low, high = m["l"].to_numpy(), m["h"].to_numpy()
        a, b = t.searchsorted(g["entrata"]), t.searchsorted(g["uscita"])
        for (r, i, j) in zip(g.itertuples(), a, b):
            ist = t[i:j]
            if not len(ist):
                continue
            s = spese.scarto(c) * np.where(tripla(ist), 3.0, 1.0)
            pe = float(T[c].loc[r.giorno, "e"])
            if r.lato > 0:
                ingresso = pe * (1 + r.differenza + spese.scarto(c) * (3 if r.per3_entrata else 1))
                v = low[i:j] * (1 - s) / ingresso - 1
            else:
                ingresso = pe * (1 - spese.scarto(c) * (3 if r.per3_entrata else 1))
                v = -(high[i:j] * (1 + spese.differenza(c, ist) + s) / ingresso - 1)
            w = pd.Series(np.append(v, r.netto) * r.peso, index=ist.append(pd.DatetimeIndex([r.uscita]).as_unit("ns")))
            pezzi.setdefault(r.giorno, []).append(w)
    peggio = {}
    for g, l in pezzi.items():
        tab = pd.concat([w[~w.index.duplicated()] for w in l], axis=1).sort_index().ffill().fillna(0.0)
        peggio[g] = float(min(tab.sum(axis=1).min(), 0.0))
    return pd.Series(peggio).sort_index()


def salva_operazioni(op, nome):
    col = ["entrata", "uscita", "coppia", "lato", "peso", "lordo", "differenza", "scarto", "notte", "netto"]
    op[col].to_csv(QUI / nome, index=False, float_format="%.8f")


def registra(righe):
    f = QUI / "varianti.csv"
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    nuove = pd.DataFrame(righe).assign(quando=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), commit=commit, seme="nessun caso nel calcolo")
    nuove.to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    cal = calendario()
    ris, st, ops = {}, {}, {}
    nomi = {"A": "filtro sì, una coppia, 3x (fissata)", "B": "filtro no, una coppia, 3x", "C": "filtro sì, due coppie, 1,5x"}
    for v in "ABC":
        op = operazioni(scelte(v))
        ops[v] = op[(op["giorno"] >= "2016-01-01")]
        st[v] = serie(ops[v], cal)
    sh = [sharpe(st[v]) for v in "ABC"]
    for v in "ABC":
        e = esame(st[v], sh)
        ris[v] = e
        st[v].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        salva_operazioni(ops[v], f"operazioni_{v}.csv.gz")
    serie(ops["A"], cal, colonne=True).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
    registra([{"versione": v, "cosa": nomi[v], "operazioni": len(ops[v]), "sharpe": round(ris[v]["sharpe"], 3), "t": round(ris[v]["t_robusto"], 2),
               "probabilita": round(ris[v]["probabilita"], 3), "rendimento_annuo": round(ris[v]["rendimento_annuo"], 4), "esito": ris[v]["scritta"]} for v in "ABC"])

    # coppie da sole
    sole, sole_op = {}, {}
    for c in TUTTE:
        op = operazioni(scelte_sola(c))
        sole_op[c] = op[op["giorno"] >= "2016-01-01"]
        i = cal.searchsorted(sole_op[c]["giorno"])
        sole[c] = pd.Series(sole_op[c]["netto"].to_numpy(), index=cal[np.minimum(i, len(cal) - 1)]).groupby(level=0).sum().reindex(cal, fill_value=0.0)
    sole = pd.DataFrame(sole)
    sole.rename_axis("giorno").to_csv(QUI / "serie_coppie_sole.csv.gz", float_format="%.10f")
    sh48 = [sharpe(sole[c]) for c in TUTTE]
    righe = []
    for c in TUTTE:
        e, o = esame(sole[c], sh48), sole_op[c]
        x = {"coppia": c, "gruppo": "28" if c in GRUPPO else "altre 20", "operazioni": len(o), "lordo_medio": o.lordo.mean(), "netto_medio": o.netto.mean(),
             "differenza_totale": o.differenza.sum(), "scarto_totale": o.scarto.sum(), "notti_totale": o.notte.sum(), "rendimento_annuo": e["rendimento_annuo"],
             "guadagno_totale": float((1 + sole[c]).prod() - 1), "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "discesa": e["discesa_max"],
             "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "esame_passa": e["passa"]}
        for v in "ABC":
            y = ops[v][ops[v].coppia == c]
            x[f"operazioni_{v}"] = len(y)
            x[f"contributo_{v}"] = (y.peso * y.netto).sum()
        righe.append(x)
    pc = pd.DataFrame(righe)
    pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    panieri = {"paniere 28": sole[GRUPPO].mean(axis=1), "paniere altre 20": sole[ALTRE].mean(axis=1), "paniere 48": sole.mean(axis=1)}
    sh6 = sh + [sharpe(x) for x in panieri.values()]
    for n, x in panieri.items():
        ris[n] = esame(x, sh6)
    registra([{"versione": n, "cosa": "lettura in più (non decide)", "operazioni": int(sum(len(sole_op[c]) for c in l)), "sharpe": round(ris[n]["sharpe"], 3),
               "t": round(ris[n]["t_robusto"], 2), "probabilita": round(ris[n]["probabilita"], 3), "rendimento_annuo": round(ris[n]["rendimento_annuo"], 4), "esito": ris[n]["scritta"]}
              for n, l in (("paniere 28", GRUPPO), ("paniere altre 20", ALTRE), ("paniere 48", TUTTE))]
             + [{"versione": "48 coppie da sole", "cosa": "lettura in più, una riga per coppia in per_coppia.csv", "operazioni": int(pc.operazioni.sum()),
                 "esito": f"passano {int(pc.esame_passa.sum())} su 48"}])

    # ---- stampa su file
    with open(DATI / "esiti.txt", "w") as f:
        for n, e in ris.items():
            f.write(f"== {n}: {e['scritta']}\n sharpe {e['sharpe']:.3f} t {e['t_robusto']:.2f} prob {e['probabilita']:.3f} rend {e['rendimento_annuo']*100:.2f}% discesa {e['discesa_max']*100:.2f}% mesi {e['mesi_in_guadagno']:.1f} giorni_eff {e['giorni_efficaci']}\n")
            x = st[n] if n in st else panieri[n]
            f.write(" totale composto %.2f%% somma %.2f%%\n" % (((1 + x).prod() - 1) * 100, x.sum() * 100))
            f.write(" anni " + " ".join(f"{a}:{v*100:.2f}" for a, v in e["per_anno"].items()) + "\n")
        for v in "ABC":
            o = ops[v]
            op2 = operazioni(scelte(v), doppia=2.0)
            x2 = serie(op2[op2.giorno >= "2016-01-01"], cal)
            e2 = esame(x2, sh)
            p = dentro_il_giorno(o)
            f.write(f"\n##### {v}: operazioni {len(o)} (scelte {len(scelte(v).query('giorno >= \"2016-01-01\"'))}) giorni con operazioni {o.giorno.nunique()} comprate {int((o.lato>0).sum())}\n")
            f.write("media per operazione (1/10000 della posizione): lordo %.3f differenza %.3f scarto %.3f notte %.4f netto %.3f\n" % tuple(o[k].mean() * 1e4 for k in ("lordo", "differenza", "scarto", "notte", "netto")))
            f.write("somme sul conto %%: lordo %.2f differenza %.2f scarto %.2f notti pagate %.4f incassate %.4f netto %.2f\n" % tuple(z.sum() * 100 for z in
                    (o.peso * o.lordo, o.peso * o.differenza, o.peso * o.scarto, o.peso * o.notte.clip(upper=0), o.peso * o.notte.clip(lower=0), o.peso * o.netto)))
            f.write(f"per3 entrata {int(o.per3_entrata.sum())} uscita {int(o.per3_uscita.sum())} sulla differenza {int(o.d_acquisto_per3.sum())}; uscite dopo le 17: {int((giorno_di_scambio(pd.DatetimeIndex(o.uscita)) > giorno_di_scambio(pd.DatetimeIndex(o.entrata))).sum())}; uscite dopo le 15:05: {int((pd.DatetimeIndex(o.uscita).tz_localize('UTC').tz_convert(NY).strftime('%H%M') > '1505').sum())}\n")
            # quanto costa il per 3 di troppo
            extra = (o.peso * (np.where(o.d_acquisto_per3, o.differenza * 2 / 3, 0) + np.array([spese.scarto(c) for c in o.coppia]) * 2 * (o.per3_entrata.astype(float) + o.per3_uscita.astype(float)))).sum()
            f.write(f"costo aggiunto dal per 3: {extra*100:.2f}% del conto (somma)\n")
            f.write(f"differenza doppia: rend {e2['rendimento_annuo']*100:.2f}% sharpe {e2['sharpe']:.3f} t {e2['t_robusto']:.2f} prob {e2['probabilita']:.3f} totale {((1+x2).prod()-1)*100:.2f}% anni neg {e2['anni_in_perdita']}\n")
            f.write(f"dentro il giorno: peggio {p.min()*100:.2f}% il {p.idxmin().date()}\n")
            peg = st[v].nsmallest(1)
            f.write(f"giorno peggiore chiuso {peg.iloc[0]*100:.2f}% il {peg.index[0].date()}; migliore {st[v].max()*100:.2f}% il {st[v].idxmax().date()}; leva massima {o.groupby('giorno').peso.sum().max()}\n")
            anni = o.groupby(o.giorno.dt.year)
            f.write("ops per anno " + str(anni.size().to_dict()) + "\n")
            f.write("lordo medio per anno " + str((anni.lordo.mean() * 1e4).round(2).to_dict()) + "\n")
            f.write("netto medio per anno " + str((anni.netto.mean() * 1e4).round(2).to_dict()) + "\n")
            for g in ("2016-10-07", "2019-01-03", "2024-08-05"):
                y = o[o.giorno == g]
                f.write(f"{g}: {[(r.coppia, r.lato, round(r.peso*r.netto*100,3)) for r in y.itertuples()]}\n")
            s15 = scelte(v)
            inf = operazioni(s15[s15.giorno == pd.Timestamp("2015-01-15")])
            f.write(f"2015-01-15: {[(r.coppia, r.lato, round(r.peso*r.netto*100,3), str(r.uscita)) for r in inf.itertuples()] if len(inf) else 'nessuna operazione'}\n")
            cont = {k: (o.peso * o.netto)[o.coppia.str[:3].eq(k) | o.coppia.str[3:].eq(k)] for k in VALUTE}
            lor = {k: (o.peso * o.lordo)[o.coppia.str[:3].eq(k) | o.coppia.str[3:].eq(k)] for k in VALUTE}
            f.write("valute (metà risultato, netto somma %): " + " ".join(f"{k}:{z.sum()*50:.2f}({len(z)}; lordo {lor[k].sum()*50:.2f})" for k, z in cont.items()) + "\n")
            y = o.assign(v=o.peso * o.netto).groupby("coppia").v.sum().sort_values() * 100
            f.write("incroci: prime " + str(y.tail(5)[::-1].round(2).to_dict()) + " ultime " + str(y.head(5).round(2).to_dict()) + f" in guadagno {int((y>0).sum())} su {len(y)}\n")
            f.write("netto senza i 5 migliori giorni: %.2f%%\n" % ((st[v].sum() - st[v].nlargest(5).sum()) * 100))
        f.write(f"\n##### coppie sole: in guadagno {int((pc.guadagno_totale>0).sum())} su 48 (28: {int((pc[pc.gruppo=='28'].guadagno_totale>0).sum())}); passano {int(pc.esame_passa.sum())}; lordo positivo {int((pc.lordo_medio>0).sum())}\n")
        s = pc.sort_values("guadagno_totale", ascending=False)
        for r in pd.concat([s.head(5), s.tail(5)]).itertuples():
            f.write(f"{r.coppia} tot {r.guadagno_totale*100:.2f}% ann {r.rendimento_annuo*100:.2f}% t {r.t:.2f} p {r.probabilita:.3f} ops {r.operazioni} neg [{r.anni_in_perdita}]\n")
        tutte_op = pd.concat(sole_op.values())
        for n, l in (("28", GRUPPO), ("altre 20", ALTRE), ("48", TUTTE)):
            o = tutte_op[tutte_op.coppia.isin(l)]
            f.write(f"{n}: ops {len(o)} lordo {o.lordo.mean()*1e4:.3f} differenza {o.differenza.mean()*1e4:.3f} scarto {o.scarto.mean()*1e4:.3f} notte {o.notte.mean()*1e4:.4f} netto {o.netto.mean()*1e4:.3f}; uscite dopo le 17: {int((o.notte!=0).sum())}\n")
        f.write("sole lire con notte: %d\n" % int(((tutte_op.notte != 0) & tutte_op.coppia.str.contains("TRY")).sum()))
        # giorni saltati
        r = forze()
        g = T["EURUSD"].index
        g = g[(g >= "2016-01-01")]
        f.write("giorni lun-ven %d, non validi per anno %s\n" % (len(g), pd.Series(~g.isin(r.index), index=g).groupby(g.year).sum().to_dict()))


if __name__ == "__main__":
    main()
