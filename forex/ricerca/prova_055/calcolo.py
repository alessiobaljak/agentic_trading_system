"""Prova 055: le tre versioni, le coppie sole, le letture accanto, i file salvati e il registro delle versioni (in sola aggiunta)."""
import csv, datetime, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_055")
from forex.ricerca import coppie, dati
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.vault import controlla_serie
import motore as m

ANNI, P = 9, len(m.COPPIE)
REG = m.QUI / "varianti.csv"
USCITA = []


def dico(*x):
    USCITA.append(" ".join(str(i) for i in x))


def registra(versione, descrizione, stato, e=None):
    nuovo = not REG.exists()
    with REG.open("a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow("ora_utc versione descrizione stato rendimento_annuo sharpe t_robusto probabilita discesa_max anni_in_perdita".split())
        num = ["", "", "", "", "", ""] if e is None else [f"{e['rendimento_annuo']:.5f}", f"{e['sharpe']:.3f}", f"{e['t_robusto']:.3f}", f"{e['probabilita']:.3f}", f"{e['discesa_max']:.4f}", " ".join(map(str, e["anni_in_perdita"]))]
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), versione, descrizione, stato] + num)


def serie(x):
    s = pd.Series(x, index=m.CAL, name="netto"); controlla_serie(s); return s


def riassunto(nome, e, r, s):
    somma = {k: r[k].sum() / ANNI * 100 for k in ("prezzo", "differenza", "scarto", "incassati", "pagati", "margine", "netto")}
    q = r["q"]; segni = np.sign(q)
    prima = np.vstack([np.zeros((1, q.shape[1])), segni[:-1]])
    posizioni = int(((segni != 0) & (segni != prima)).sum())
    ordini = len(r["log"]); giro = sum(abs(x[3]) for x in r["log"]) / ANNI
    dico(f"== {nome}", e["scritta"])
    dico(f"rend {e['rendimento_annuo'] * 100:.3f}% sharpe {e['sharpe']:.3f} t {e['t_robusto']:.3f} prob {e['probabilita']:.4f} discesa {e['discesa_max'] * 100:.2f}% mesi {e['mesi_in_guadagno']:.1f} giorni_eff {e['giorni_efficaci']} somma_netta_totale {s.sum() * 100:.2f}% composto {((1 + s).prod() - 1) * 100:.2f}%")
    dico("anni", {a: round(v * 100, 2) for a, v in e["per_anno"].items()})
    dico("media l'anno in % del conto", {k: round(v, 3) for k, v in somma.items()}, "interessi netti", round(somma["incassati"] + somma["pagati"], 3), "interessi senza margine", round(somma["incassati"] + somma["pagati"] - somma["margine"], 3))
    dico(f"ordini {ordini} ({ordini / ANNI:.0f}/anno) posizioni {posizioni} scambiato/conto l'anno {giro:.1f} leva max {r['leva'].max():.3f}")
    if posizioni:
        quota = np.abs(np.array([x[4] for x in r["log"] if x[4] != 0])).mean()
        lordo = r["prezzo"].sum() / posizioni / quota * 100; netto = r["netto"].sum() / posizioni / quota * 100
        dico(f"per posizione, in % del suo valore (quota media {quota:.3f}): prima delle spese {lordo:.4f} dopo {netto:.4f}")
    return posizioni


def per_valuta(r):
    valute = sorted({c[:3] for c in m.COPPIE} | {c[3:] for c in m.COPPIE})
    netto = r["netto"].sum(axis=0); tot = netto.sum()
    tutto = {v: sum(netto[j] for j, c in enumerate(m.COPPIE) if v in (c[:3], c[3:])) for v in valute}
    meta = {v: tutto[v] / 2 for v in valute}
    esp = {v: np.sum([(r["esposizione"][:, j] * (1 if c[:3] == v else -1)) for j, c in enumerate(m.COPPIE) if v in (c[:3], c[3:])], axis=0) for v in valute}
    dico("per valuta, metà coppia a ciascuna, somma % 2016-2024:", {v: round(meta[v] * 100, 2) for v in sorted(meta, key=meta.get, reverse=True)})
    primo = max(tutto, key=tutto.get); ultimo = min(tutto, key=tutto.get)
    dico(f"quota da una sola valuta (coppie che la contengono / totale): più alta {primo} {tutto[primo] * 100:.2f}% su totale {tot * 100:.2f}% ; più bassa {ultimo} {tutto[ultimo] * 100:.2f}%")
    dico("esposizione netta massima per valuta, volte il conto:", {v: round(float(np.abs(esp[v]).max()), 2) for v in sorted(esp, key=lambda v: -np.abs(esp[v]).max())[:8]})


def dentro_il_giorno(risultati, d):
    n = len(m.CAL); griglie = {k: np.zeros((n, 1440)) for k in risultati}
    for j, c in enumerate(m.COPPIE):
        mi = dati.minuti(c); ind = mi.index.as_unit("ns")
        loc = ind.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
        g = loc.normalize(); minuto = ((loc - g) // pd.Timedelta(minutes=1)).to_numpy()
        e = m.CAL.get_indexer(g); ok = e >= 0
        e, minuto, prezzi, tempi = e[ok], minuto[ok], mi["c"].to_numpy()[ok], ind.to_numpy()[ok]
        inizio = np.searchsorted(e, np.arange(n)); fine = np.searchsorted(e, np.arange(n), side="right")
        for nome, r in risultati.items():
            prima_c = np.concatenate([d["chiusura"][:1, j], d["chiusura"][:-1, j]])
            val = r["q_prima"][e, j] * (prezzi - prima_c[e]) * d["fx"][e, j]
            for giorno, lista in r["ordini"].items():
                for p, k, fr in lista:
                    if p != j: continue
                    a, b = inizio[giorno], fine[giorno]
                    dopo = np.arange(a, b)[tempi[a:b] >= d["ora"][k, j]]
                    Pex = d["prezzo"][k, j]
                    costo = -(r["differenza"][giorno, j] + r["scarto"][giorno, j]) * r["E_prima"][giorno]
                    val[dopo] = (r["q_prima"][giorno, j] * (Pex - prima_c[giorno]) + r["q"][giorno, j] * (prezzi[dopo] - Pex)) * d["fx"][giorno, j] - costo
            t = np.full((n, 1440), np.nan); t[e, minuto] = val / r["E_prima"][e]
            t[:, 0] = np.where(np.isnan(t[:, 0]), 0.0, t[:, 0])
            dove = np.where(~np.isnan(t), np.arange(1440)[None, :], 0); np.maximum.accumulate(dove, axis=1, out=dove)
            griglie[nome] += np.take_along_axis(t, dove, axis=1)
        del mi
    return griglie


def main():
    T, sole = m.bersagli(); d = m.carica()
    descr = {"A": "stesso mese degli anni passati (fissata)", "B": "stessa parte del mese", "C": "A e B insieme, 0,1 ciascuna"}
    ris, ss = {}, {}
    for v in "ABC":
        try:
            ris[v] = m.conto(T[v], d); ss[v] = serie(ris[v]["netto"].sum(axis=1))
        except Exception as errore:
            registra(v, descr[v], f"errore {type(errore).__name__}"); raise
    sh = [sharpe(ss[v]) for v in "ABC"]
    es = {v: esame(ss[v], sh) for v in "ABC"}
    for v in "ABC":
        registra(v, descr[v], "calcolata", es[v]); ss[v].rename_axis("giorno").to_csv(m.QUI / f"serie_{v}.csv", float_format="%.10f")
        riassunto(v, es[v], ris[v], ss[v]); per_valuta(ris[v])
    # letture accanto
    for v in "ABC":
        for nome, kw in (("differenza doppia", {"doppia": 2.0}), ("lira +20 punti", {"lira": True}), ("senza spese né interessi", {"senza_spese": True})):
            r = m.conto(T[v], d, **kw); s = serie(r["netto"].sum(axis=1)); e = esame(s, sh)
            registra(v, f"accanto: {nome}", "calcolata", e)
            dico(f"-- {v} {nome}: rend {e['rendimento_annuo'] * 100:.3f}% t {e['t_robusto']:.3f} prob {e['probabilita']:.3f} discesa {e['discesa_max'] * 100:.2f}% mesi {e['mesi_in_guadagno']:.1f} negativi {e['anni_in_perdita']}")
        for nome, gruppo in (("le 28", coppie.PRINCIPALI + coppie.INCROCI), ("le altre 20", [c for c in m.COPPIE if c not in coppie.PRINCIPALI + coppie.INCROCI])):
            j = [m.COPPIE.index(c) for c in gruppo]; s = serie(ris[v]["netto"][:, j].sum(axis=1)); e = esame(s, sh)
            registra(v, f"accanto: parte di {nome} ({len(j)} coppie)", "calcolata", e)
            g = {k: round(ris[v][k][:, j].sum() / ANNI * 100, 3) for k in ("prezzo", "differenza", "scarto", "incassati", "pagati", "margine")}
            dico(f"-- {v} {nome} ({len(j)}): rend {e['rendimento_annuo'] * 100:.3f}% t {e['t_robusto']:.3f} prob {e['probabilita']:.3f} discesa {e['discesa_max'] * 100:.2f}% mesi {e['mesi_in_guadagno']:.1f} negativi {e['anni_in_perdita']} voci {g}")
    # coppie sole
    uno = {}
    for j, c in enumerate(m.COPPIE):
        Tj = {k: x for k, x in sole.items()}
        uno[c] = m.conto(Tj, d, colonne=[j])
    sc = {c: serie(uno[c]["netto"][:, 0]) for c in m.COPPIE}; shc = [sharpe(sc[c]) for c in m.COPPIE]
    righe = []
    A = ris["A"]
    for j, c in enumerate(m.COPPIE):
        e = esame(sc[c], shc); u = uno[c]
        registra("A", f"coppia da sola {c}", "calcolata", e)
        righe.append({"coppia": c, "sola_rendimento_annuo": e["rendimento_annuo"], "sola_sharpe": e["sharpe"], "sola_t": e["t_robusto"], "sola_probabilita": e["probabilita"],
                      "sola_discesa": e["discesa_max"], "sola_anni_in_perdita": len(e["anni_in_perdita"]), "sola_passa": e["passa"],
                      **{f"sola_{k}_annuo": u[k].sum() / ANNI for k in ("prezzo", "differenza", "scarto", "incassati", "pagati", "margine")},
                      **{f"gruppo_{k}_somma": A[k][:, j].sum() for k in ("prezzo", "differenza", "scarto", "incassati", "pagati", "netto")},
                      "gruppo_giorni_in_posizione": int((A["q"][:, j] != 0).sum())})
    pc = pd.DataFrame(righe); pc.to_csv(m.QUI / "per_coppia.csv", index=False, float_format="%.6f")
    o = pc.sort_values("sola_rendimento_annuo", ascending=False)
    dico("coppie sole in guadagno:", int((pc.sola_rendimento_annuo > 0).sum()), "su", P, "passano l'esame:", int(pc.sola_passa.sum()), "senza anni in perdita:", int((pc.sola_anni_in_perdita == 0).sum()), "migliore t", round(pc.sola_t.max(), 2), "migliore prob", round(pc.sola_probabilita.max(), 3))
    for nome, x in (("prime", o.head(5)), ("ultime", o.tail(5))):
        dico(nome, [(r.coppia, round(r.sola_rendimento_annuo * 100, 2), round(r.sola_t, 2), r.sola_anni_in_perdita) for r in x.itertuples()])
    dico("nel gruppo: coppie con netto positivo", int((pc.gruppo_netto_somma > 0).sum()))
    pd.DataFrame(A["netto"], index=m.CAL, columns=m.COPPIE).rename_axis("giorno").to_csv(m.FUORI / "serie_coppie_A.csv.gz", float_format="%.8g")
    pd.DataFrame(A["netto"], index=m.CAL, columns=m.COPPIE).rename_axis("giorno").to_csv(m.QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
    # operazioni: solo ore, coppia, quantità in frazione del conto e guadagni in frazione
    for v in "ABC":
        r = ris[v]; da = np.zeros(P); inte = np.zeros(P); ultimo = 0 * da
        tot = r["incassati"] + r["pagati"]
        prima_c = np.vstack([d["chiusura"][:1], d["chiusura"][:-1]])
        righe_op = []; per = {}
        for x in r["log"]:
            per[(x[0], x[2])] = x
        for e in range(len(m.CAL)):
            vecchio = np.zeros(P)
            for p, k, fr in r["ordini"].get(e, []):
                vecchio[p] = r["q_prima"][e, p] * (d["prezzo"][k, p] - prima_c[e, p]) * d["fx"][e, p] / r["E_prima"][e]
                if (e, p) in per:
                    x = per[(e, p)]
                    righe_op.append((pd.Timestamp(d["ora"][k, p]).strftime("%Y-%m-%d %H:%M"), m.COPPIE[p], x[3], fr, x[5], da[p] + vecchio[p], inte[p]))
                    da[p] = -vecchio[p]; inte[p] = 0
            da += r["prezzo"][e]; inte += tot[e]
        pd.DataFrame(righe_op, columns="ora_utc coppia quantita_frazione posizione_frazione spesa_frazione guadagno_dal_precedente interessi_dal_precedente".split()).to_csv(m.QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
    # dentro il giorno e giorni da guardare
    g = dentro_il_giorno(ris, d)
    for v in "ABC":
        minimi = g[v].min(axis=1); i = int(minimi.argmin())
        scarto_chiusura = np.abs(g[v][:, -1] - ris[v]["netto"].sum(axis=1) + (ris[v]["incassati"] + ris[v]["pagati"]).sum(axis=1)).max()
        dico(f"{v} perdita peggiore dentro il giorno {minimi[i] * 100:.2f}% il {m.CAL[i].date()} ; peggior giorno a chiusura {ss[v].min() * 100:.2f}% il {ss[v].idxmin().date()} ; controllo chiusura-griglia {scarto_chiusura:.2e}")
        for giorno in ("2016-10-07", "2019-01-03", "2024-08-05"):
            k = m.CAL.get_loc(giorno)
            dico(f"   {v} {giorno}: netto {ss[v].iloc[k] * 100:.3f}% minimo dentro il giorno {minimi[k] * 100:.3f}%")
    # dati
    rit = d["ritardo"]; usati = sorted({k for k in T["B"]})
    dico("ordini A eseguiti oltre 5 minuti dopo le 15:", sum(1 for e, l in ris["A"]["ordini"].items() for p, k, f in l if rit[k, p] > 5), "B:", sum(1 for e, l in ris["B"]["ordini"].items() for p, k, f in l if rit[k, p] > 5), "in giorni diversi dal deciso (B):", sum(1 for e, l in ris["B"]["ordini"].items() for p, k, f in l if e != k))
    dico("scambi alle decisioni con notizia forte (B):", int(d["forte"][usati].sum()), "su", len(usati) * P, "giorni:", sorted({str(m.CAL[k].date()) for k in usati if d["forte"][k].any()})[:40])
    (m.FUORI / "uscita.txt").write_text("\n".join(USCITA) + "\n")
    print("righe scritte:", len(USCITA))


if __name__ == "__main__":
    main()
