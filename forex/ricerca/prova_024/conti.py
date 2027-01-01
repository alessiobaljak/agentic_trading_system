"""Prova 024: calcolo intero delle tre versioni e delle coppie da sole; scrive serie, operazioni, registro e tabelle grezze."""
from __future__ import annotations
import subprocess, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, vault
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_024 import motore as m

QUI = Path(__file__).parent
FUORI = QUI.parent / "dati" / "p024"
FUORI.mkdir(parents=True, exist_ok=True)
PESO = 3 / 17
REG = QUI / "varianti.csv"
CAMPI = "ora_utc commit versione parametri esito operazioni rendimento_annuo discesa sharpe t_robusto probabilita nota".split()


def registra(**k):
    riga = {c: "" for c in CAMPI}
    riga.update(ora_utc=pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"),
                commit=subprocess.check_output(["git", "log", "-1", "--format=%h"], cwd=QUI, text=True).strip(), **k)
    pd.DataFrame([riga])[CAMPI].to_csv(REG, mode="a", header=not REG.exists(), index=False)


def corsa():
    ops, sole, doppie, saltati, senza = {}, {}, {}, [], 0
    griglie = {v: np.zeros((len(m.CAL), 1440)) for v in "ABC"}
    aperte = {v: np.zeros((len(m.CAL), 1440), np.int16) for v in "ABC"}
    for c in m.GRUPPO + m.A_PARTE:
        d = dati.minuti(c)
        vers = "ABC" if c in m.GRUPPO else "A"
        fatti, fatti2 = {}, {}
        for t in ("europeo", "altro") if c in m.GRUPPO else ("europeo",):
            fatti[t], n, s = m.operazioni(c, t, d)
            fatti2[t] = m.operazioni(c, t, d, molt_diff=2.0)[0]
            saltati.append((c, m.tratto_vero(c, t), n)); senza += s
        for v in vers:
            op = pd.concat([fatti[t] for t in m.VERSIONI[v]]).sort_values("entrata").reset_index(drop=True)
            op2 = pd.concat([fatti2[t] for t in m.VERSIONI[v]]).sort_values("entrata").reset_index(drop=True)
            ops[c, v] = op
            sole[c, v] = m.serie(op, d)
            doppie[c, v] = m.serie(op2, d)
            if c in m.GRUPPO:
                m.percorso(op, d, PESO, griglie[v], aperte[v])
    return ops, sole, doppie, saltati, senza, griglie, aperte


def main():
    ops, sole, doppie, saltati, senza, griglie, aperte = corsa()
    gruppo = {v: sum(PESO * sole[c, v] for c in m.GRUPPO) for v in "ABC"}
    gruppo2 = {v: sum(PESO * doppie[c, v] for c in m.GRUPPO) for v in "ABC"}
    sh = [sharpe(gruppo[v]) for v in "ABC"]
    out = []
    p = lambda *a: out.append(" ".join(str(z) for z in a))
    for v in "ABC":
        x = gruppo[v]
        vault.controlla_serie(x)
        e = esame(x, sh)
        x.rename_axis("giorno").rename("netto").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        op = pd.concat([ops[c, v] for c in m.GRUPPO]).sort_values(["entrata", "coppia"]).reset_index(drop=True)
        col = op.rename(columns={"entrata": "entrata_utc", "uscita": "uscita_utc", "diff": "differenza"})
        col[["giorno", "entrata_utc", "uscita_utc", "coppia", "lato", "tratto", "lordo", "differenza", "scarto", "incassati", "pagati", "netto"]].to_csv(
            QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.7f")
        registra(versione=v, parametri="17 coppie, 3x in parti uguali, tratti " + "+".join(m.VERSIONI[v]), esito=e["scritta"], operazioni=len(op),
                 rendimento_annuo=round(e["rendimento_annuo"], 5), discesa=round(e["discesa_max"], 5), sharpe=round(e["sharpe"], 3),
                 t_robusto=round(e["t_robusto"], 3), probabilita=round(e["probabilita"], 4), nota="fissata" if v == "A" else "")
        anni = len(x) / 260
        p(f"\n===== VERSIONE {v} =====", e["scritta"])
        p({k: round(e[k], 4) for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "mesi_in_guadagno")}, "giorni efficaci", e["giorni_efficaci"])
        p("conto finale da 10000:", round(10000 * float((1 + x).prod())))
        anno = op["giorno"].dt.year
        lordo_anno = (PESO * op.lordo).groupby(anno).sum()
        p("anno netto_composto netto_somma lordo_somma differenza scarto operazioni")
        for a in range(2016, 2025):
            s = anno == a
            p(a, f"{e['per_anno'][a]*100:.2f}", f"{x[x.index.year == a].sum()*100:.2f}", f"{lordo_anno[a]*100:.2f}",
              f"{PESO*op['diff'][s].sum()*100:.2f}", f"{PESO*op.scarto[s].sum()*100:.2f}", int(s.sum()))
        p("per anno (medie, % del conto): lordo", round(PESO * op.lordo.sum() / anni * 100, 2), "differenza", round(PESO * op["diff"].sum() / anni * 100, 2),
          "scarto", round(PESO * op.scarto.sum() / anni * 100, 2), "interessi incassati", round(PESO * op.incassati.sum() / anni * 100, 4),
          "pagati", round(PESO * op.pagati.sum() / anni * 100, 4), "netto somma", round(x.sum() / anni * 100, 2))
        p("giro medio (% posizione): tratto n lordo differenza scarto netto lordo_positivi_su100 netti_positivi_su100")
        for t, g in op.groupby("tratto"):
            p(t, len(g), *(f"{g[k].mean()*100:.4f}" for k in ("lordo", "diff", "scarto", "netto")), f"{(g.lordo>0).mean()*100:.1f}", f"{(g.netto>0).mean()*100:.1f}")
        p("operazioni con spesa per 3:", int(op.per_tre.sum()), "di cui per tratto", op[op.per_tre].tratto.value_counts().to_dict())
        dol = op.coppia.str.contains("USD")
        for nome, s in (("con dollaro", dol), ("senza dollaro", ~dol)):
            p(nome, "coppie", op.coppia[s].nunique(), "giro medio lordo", f"{op.lordo[s].mean()*100:.4f}", "netto", f"{op.netto[s].mean()*100:.4f}",
              "lordo anno", f"{PESO*op.lordo[s].sum()/anni*100:.2f}", "netto anno", f"{PESO*op.netto[s].sum()/anni*100:.2f}")
        p("per coppia nel gruppo (% del conto l'anno): coppia lordo netto")
        pc = pd.DataFrame({"lordo": PESO * op.groupby("coppia").lordo.sum() / anni * 100, "netto": PESO * op.groupby("coppia").netto.sum() / anni * 100})
        p(pc.round(2).to_string())
        p("per valuta (somma delle coppie con la valuta, % del conto l'anno): lordo netto")
        for val in sorted({c[:3] for c in m.GRUPPO} | {c[3:] for c in m.GRUPPO}):
            s = op.coppia.str.contains(val)
            p(val, f"{PESO*op.lordo[s].sum()/anni*100:.2f}", f"{PESO*op.netto[s].sum()/anni*100:.2f}")
        for g in ("2016-10-07", "2019-01-03", "2024-08-05"):
            p("giorno", g, f"{x[g]*100:.3f}%")
        p("giorno peggiore", x.idxmin().date(), f"{x.min()*100:.3f}%", "migliore", x.idxmax().date(), f"{x.max()*100:.3f}%")
        peggio = griglie[v].min(axis=1)
        p("perdita peggiore dentro il giorno", m.CAL[peggio.argmin()].date(), f"{min(peggio.min(), 0)*100:.3f}%", "leva massima aperta", round(float(aperte[v].max()) * PESO, 3))
        x2 = gruppo2[v]
        e2 = esame(x2, sh)
        p("differenza doppia: rendimento", round(e2["rendimento_annuo"] * 100, 2), "sharpe", round(e2["sharpe"], 2), "anni in perdita", e2["anni_in_perdita"])
        buco = (x.index >= "2023-02-20") & (x.index <= "2023-07-28")
        y = x[~buco]
        p("senza 20 feb-28 lug 2023: rendimento anno", round((float((1 + y).prod()) ** (260 / len(y)) - 1) * 100, 2), "sharpe", round(sharpe(y), 2),
          "2023 intero", round(e["per_anno"][2023] * 100, 2), "2023 senza buchi", round((float((1 + y[y.index.year == 2023]).prod()) - 1) * 100, 2),
          "solo mesi coi buchi", round((float((1 + x[buco]).prod()) - 1) * 100, 2))
        p("uscite in ritardo oltre 5 minuti:", int((op.ritardo > 5).sum()), "con notti:", int((op.notti > 0).sum()), "massimo ritardo minuti", int(op.ritardo.max()))
    # esposizione netta per valuta
    p("\nesposizione netta per valuta (multipli del conto, con tutte le coppie presenti)")
    for t in ("europeo", "altro"):
        for sotto in (("europeo",) if t == "europeo" else ("americano", "asiatico")):
            netto = {}
            for c in m.GRUPPO:
                if m.tratto_vero(c, t) != sotto: continue
                l = m.lato(c, t)
                netto[c[:3]] = netto.get(c[:3], 0) + l * PESO
                netto[c[3:]] = netto.get(c[3:], 0) - l * PESO
            p(sotto, {k: round(z, 2) for k, z in sorted(netto.items())})
    # coppie da sole
    tutte = list(sole)
    sh_sole = [sharpe(sole[k]) for k in tutte]
    righe = []
    for (c, v), x in sole.items():
        e = esame(x, sh_sole); op = ops[c, v]; anni = len(x) / 260
        righe.append(dict(coppia=c, versione=v, gruppo="gruppo" if c in m.GRUPPO else "a parte", operazioni=len(op), rendimento_annuo=e["rendimento_annuo"],
                          lordo_annuo=op.lordo.sum() / anni, differenza_annua=op["diff"].sum() / anni, scarto_annuo=op.scarto.sum() / anni,
                          incassati_annui=op.incassati.sum() / anni, pagati_annui=op.pagati.sum() / anni, giro_lordo=op.lordo.mean(), giro_netto=op.netto.mean(),
                          discesa=e["discesa_max"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"], mesi_in_guadagno=e["mesi_in_guadagno"],
                          anni_in_perdita=len(e["anni_in_perdita"]), passa=e["passa"]))
        if "TRY" in c and op.notti.sum():
            lunga = x.copy()
            for r in op[(op.notti > 0) & (op.lato == 1)].itertuples():
                lunga[r.giorno_uscita] -= 0.20 * r.notti / 360
            p("lira con 20 punti in più", c, v, round(esame(lunga, sh_sole)["rendimento_annuo"] * 100, 3), "contro", round(e["rendimento_annuo"] * 100, 3))
    t = pd.DataFrame(righe)
    t.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame({c: sole[c, "A"] for c in m.GRUPPO + m.A_PARTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    registra(versione="coppie da sole", parametri=f"{len(tutte)} serie a 1x (17 in A B C, 7 a parte in A)", esito=f"passano {int(t.passa.sum())}", operazioni=int(t.operazioni.sum()), nota="vedi per_coppia.csv")
    p("\ncoppie da sole: serie", len(tutte), "passano", int(t.passa.sum()))
    for g in ("gruppo", "a parte"):
        a = t[(t.versione == "A") & (t.gruppo == g)].sort_values("rendimento_annuo", ascending=False)
        p("VERSIONE A", g, "in guadagno", int((a.rendimento_annuo > 0).sum()), "su", len(a), "| lordo positivo", int((a.lordo_annuo > 0).sum()))
    a = t[t.versione == "A"].sort_values("rendimento_annuo", ascending=False)
    p("VERSIONE A tutte: in guadagno", int((a.rendimento_annuo > 0).sum()), "su", len(a))
    p(a[["coppia", "gruppo", "rendimento_annuo", "lordo_annuo", "differenza_annua", "sharpe", "t_robusto", "probabilita", "anni_in_perdita", "discesa"]].round(4).to_string(index=False))
    for v in "BC":
        a = t[t.versione == v]
        p("VERSIONE", v, "in guadagno", int((a.rendimento_annuo > 0).sum()), "su", len(a), "migliore", a.coppia[a.rendimento_annuo.idxmax()], round(a.rendimento_annuo.max() * 100, 2))
    p("\ngiorni senza entrata per coppia e tratto (su", len(m.CAL), "):", saltati)
    p("operazioni senza prezzo di uscita (escluse):", senza)
    (FUORI / "tabelle.txt").write_text("\n".join(out) + "\n")
    print("fatto")


try:
    main()
except Exception as ex:
    registra(versione="errore", esito=type(ex).__name__, nota=str(ex)[:200])
    traceback.print_exc(); sys.exit(1)
