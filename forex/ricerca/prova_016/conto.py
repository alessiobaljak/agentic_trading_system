"""Prova 016: il conto del gruppo e di ogni coppia, l'esame e i file di uscita. Uso: python3 -m forex.ricerca.prova_016.conto"""
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.esame import esame, sharpe

Q = Path(__file__).parent
TMP = Q.parent / "dati" / "p016" / "tmp"
VERS = {"A": 1, "B": 2, "C": 4}
GRUPPI = {"28": sorted(PRINCIPALI + INCROCI), "altre20": sorted(set(TUTTE) - set(PRINCIPALI + INCROCI))}
CAL = pd.bdate_range("2016-01-01", "2024-12-31")
CAL = CAL[~(((CAL.month == 12) & (CAL.day == 25)) | ((CAL.month == 1) & (CAL.day == 1)))]
CASSA = 10000.0


def quota(r):
    return min(1.0, 0.005 / r["dist"]) if r["dist"] > 0 else 1.0


def scegli(trade, limiti):
    """Quali operazioni entrano: una per coppia e, per il gruppo, i limiti di leva e di valuta."""
    pnl = np.zeros(len(CAL)); libera, aperte, prese, saltate = {}, [], [], 0
    for r in sorted(trade, key=lambda r: (r["entrata"], r["coppia"])):
        cp, g = r["coppia"], r["g"]
        if r["segnale"] < libera.get(cp, np.datetime64("1900-01-01", "ns")): continue
        aperte = [a for a in aperte if a[0] >= r["entrata"]]
        conto = CASSA + pnl[:g[0]].sum(); q = quota(r); val = q * conto
        if limiti:
            netto = {}
            for _, c2, lato, v in aperte:
                netto[c2[:3]] = netto.get(c2[:3], 0) + lato * v; netto[c2[3:]] = netto.get(c2[3:], 0) - lato * v
            troppo = sum(a[3] for a in aperte) + val > 5 * conto * (1 + 1e-9)
            for valuta, d in ((cp[:3], r["lato"] * val), (cp[3:], -r["lato"] * val)):
                prima = netto.get(valuta, 0); dopo = prima + d
                if abs(dopo) > 2 * conto * (1 + 1e-9) and abs(dopo) > abs(prima): troppo = True
            if troppo: saltate += 1; continue
        np.add.at(pnl, g, val * r["netto"])
        libera[cp] = r["uscita"]; aperte.append((r["uscita"], cp, r["lato"], val)); prese.append(r)
    return prese, saltate


def serie(prese, modo="base"):
    """Rendimento netto del conto per ogni giorno di calendario, guadagni in dollari per operazione e leva massima."""
    pnl, aperto, dollari = np.zeros(len(CAL)), np.zeros(len(CAL)), []
    for r in sorted(prese, key=lambda r: (r["entrata"], r["coppia"])):
        g = r["g"]; val = quota(r) * (CASSA + pnl[:g[0]].sum())
        x = r["netto"] - r["spesa"] if modo == "doppia" else r["netto"] + r["lira"] if modo == "lira" else r["netto"]
        np.add.at(pnl, g, val * x); aperto[g[0]:g[-1]] += val; dollari.append(val * x.sum())
    fine = CASSA + np.cumsum(pnl); prima = np.concatenate([[CASSA], fine[:-1]])
    return pd.Series(pnl / prima, index=CAL), np.array(dollari), float((aperto / fine).max())


def medie(prese):
    if not prese: return dict(operazioni=0)
    a = lambda k: float(np.mean([r[k] for r in prese]) * 100)
    d = dict(operazioni=len(prese), lordo_pct=a("lordo"), differenza_pct=a("differenza"), scarto_pct=a("scarto"), int_pag_pct=a("int_pag"), int_inc_pct=a("int_inc"))
    d["dopo_spese_pct"] = d["lordo_pct"] - d["differenza_pct"] - d["scarto_pct"]
    d["netto_pct"] = d["dopo_spese_pct"] + d["int_pag_pct"] + d["int_inc_pct"]
    return d


def main():
    T = {cp: pickle.load(open(TMP / f"{cp}.pkl", "rb")) for cp in TUTTE}
    R, righe_g, per_anno, coppie, serie_c, sh144 = {}, [], [], [], {}, []
    for v, n in VERS.items():
        tutte_op = []; in_gruppo = set()
        for nome, lista in GRUPPI.items():
            trade = [r for cp in lista for r in T[cp][n][0]]
            prese, saltate = scegli(trade, True)
            x, doll, leva = serie(prese)
            R[nome, v] = dict(x=x, prese=prese, dollari=doll, leva=leva, saltate=saltate,
                              doppia=serie(prese, "doppia")[0], lira=serie(prese, "lira")[0])
            in_gruppo |= {(r["coppia"], r["entrata"]) for r in prese}
            f = f"serie_{v}.csv" if nome == "28" else f"serie_altre_{v}.csv"
            x.rename("netto").rename_axis("giorno").to_csv(Q / f, float_format="%.10g")
        for cp in TUTTE:
            prese, _ = scegli(T[cp][n][0], False)
            x, doll, _ = serie(prese)
            serie_c[cp, n] = (x, prese, doll); sh144.append(sharpe(x))
            for r in prese:
                tutte_op.append(dict(coppia=cp, segnale_new_york=pd.Timestamp(r["segnale"]) - pd.Timedelta(hours=7),
                    entrata_new_york=pd.Timestamp(r["entrata"]) - pd.Timedelta(hours=7), uscita_new_york=pd.Timestamp(r["uscita"]) - pd.Timedelta(hours=7),
                    lato=r["lato"], motivo=r["motivo"], quota=round(quota(r), 5), lordo=r["lordo"], differenza=r["differenza"], scarto=r["scarto"],
                    interessi_pagati=r["int_pag"], interessi_incassati=r["int_inc"], netto=r["netto"].sum(), da_sola=1,
                    nel_gruppo=int((cp, r["entrata"]) in in_gruppo)))
        # operazioni del gruppo che da sole non ci sono (liberate da un salto per i limiti)
        viste = {(o["coppia"], o["entrata_new_york"]) for o in tutte_op}
        for nome in GRUPPI:
            for r in R[nome, v]["prese"]:
                k = (r["coppia"], pd.Timestamp(r["entrata"]) - pd.Timedelta(hours=7))
                if k not in viste:
                    tutte_op.append(dict(coppia=k[0], segnale_new_york=pd.Timestamp(r["segnale"]) - pd.Timedelta(hours=7), entrata_new_york=k[1],
                        uscita_new_york=pd.Timestamp(r["uscita"]) - pd.Timedelta(hours=7), lato=r["lato"], motivo=r["motivo"], quota=round(quota(r), 5),
                        lordo=r["lordo"], differenza=r["differenza"], scarto=r["scarto"], interessi_pagati=r["int_pag"], interessi_incassati=r["int_inc"],
                        netto=r["netto"].sum(), da_sola=0, nel_gruppo=1))
        pd.DataFrame(tutte_op).sort_values(["entrata_new_york", "coppia"]).to_csv(Q / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
    pd.DataFrame({cp: serie_c[cp, 4][0] for cp in TUTTE}).rename_axis("giorno").to_csv(Q / "serie_coppie_C.csv.gz", float_format="%.8g")

    for nome in GRUPPI:
        sh = [sharpe(R[nome, v]["x"]) for v in VERS]
        for v, n in VERS.items():
            d = R[nome, v]; e = esame(d["x"], sh)
            riga = dict(gruppo=nome, versione=v, ore=n, **medie(d["prese"]), saltate_limiti=d["saltate"], leva_massima=d["leva"],
                        **{k: e[k] for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "giorni_efficaci")},
                        netto_totale_pct=float(((1 + d["x"]).prod() - 1) * 100), anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), esame=e["scritta"])
            for modo in ("doppia", "lira"):
                em = esame(d[modo], sh); riga[f"{modo}_rendimento"] = em["rendimento_annuo"]; riga[f"{modo}_esame"] = em["scritta"]
            for g in ("2016-10-07", "2019-01-03", "2024-08-05"): riga["g_" + g] = float(d["x"][g] * 100)
            righe_g.append(riga)
            anni = pd.Series([pd.Timestamp(r["entrata"]).year for r in d["prese"]]).value_counts()
            per_anno += [dict(gruppo=nome, versione=v, anno=a, rendimento_pct=c * 100, somma_pct=float(d["x"][d["x"].index.year == a].sum() * 100),
                              operazioni=int(anni.get(a, 0))) for a, c in e["per_anno"].items()]
    for n in VERS.values():
        for cp in TUTTE:
            x, prese, _ = serie_c[cp, n]
            riga = dict(coppia=cp, ore=n, gruppo="28" if cp in GRUPPI["28"] else "altre20", **medie(prese))
            if prese:
                e = esame(x, sh144)
                riga.update(rendimento_annuo=e["rendimento_annuo"], discesa_max=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])),
                            t_robusto=e["t_robusto"], sharpe=e["sharpe"], netto_totale_pct=float(((1 + x).prod() - 1) * 100))
                if n == 4:
                    riga.update(probabilita=e["probabilita"], esame=e["scritta"])
                    if cp in ("USDTRY", "EURTRY"):
                        el = esame(serie(prese, "lira")[0], sh144); riga.update(lira_rendimento=el["rendimento_annuo"], lira_esame=el["scritta"])
            else: riga.update(rendimento_annuo=0, discesa_max=0, t_robusto=0, sharpe=0, netto_totale_pct=0, esame="esame intero: no (nessuna operazione)" if n == 4 else "")
            coppie.append(riga)
    G = pd.DataFrame(righe_g); G.to_csv(Q / "gruppi.csv", index=False, float_format="%.6g")
    pd.DataFrame(per_anno).to_csv(Q / "per_anno.csv", index=False, float_format="%.5g")
    pd.DataFrame(coppie).to_csv(Q / "per_coppia.csv", index=False, float_format="%.6g")
    var = G[["gruppo", "versione", "ore", "operazioni", "sharpe", "rendimento_annuo", "discesa_max", "t_robusto", "probabilita", "esame"]].copy()
    var.insert(0, "eseguita_utc", pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"))
    f = Q / "varianti.csv"; var.to_csv(f, mode="a", header=not f.exists(), index=False, float_format="%.6g")

    # accanto: quota delle valute, conta degli ordini
    val = []
    for nome in GRUPPI:
        d = R[nome, "C"]; tot = d["dollari"].sum()
        ordinate = sorted(d["prese"], key=lambda r: (r["entrata"], r["coppia"]))
        for x in sorted({c[i:i + 3] for c in GRUPPI[nome] for i in (0, 3)}):
            val.append(dict(gruppo=nome, valuta=x, dollari=float(sum(p for p, r in zip(d["dollari"], ordinate) if x in (r["coppia"][:3], r["coppia"][3:]))), totale=float(tot)))
    pd.DataFrame(val).to_csv(Q / "per_valuta.csv", index=False, float_format="%.6g")
    conta = []
    for v, n in VERS.items():
        for nome, lista in GRUPPI.items():
            c = [T[cp][n][1] for cp in lista]
            d = {k: sum(x[k] for x in c) for k in ("candele", "segnali", "ignorati", "buco", "non_scattati", "giorni_senza_candele")}
            anni = pd.DataFrame([x["candele_per_anno"] for x in c]).sum()
            d.update(gruppo=nome, versione=v, candele_2023=int(anni[2023]), candele_media_altri=float(anni.drop(2023).mean()))
            prese = R[nome, v]["prese"]
            for m in ("protezione", "obiettivo", "tempo", "fine"): d[m] = sum(r["motivo"] == m for r in prese)
            d["notizia"] = sum(r["notizia"] for r in prese)
            d["modo_meta_pct"] = float(np.mean([r["differenza_metà"] for r in prese]) * 100)
            d["modo_intero_pct"] = float(np.mean([r["differenza_intera"] for r in prese]) * 100)
            conta.append(d)
    pd.DataFrame(conta).to_csv(Q / "conta.csv", index=False, float_format="%.6g")
    print(G[["gruppo", "versione", "operazioni", "rendimento_annuo", "t_robusto", "probabilita"]].to_string(index=False))


if __name__ == "__main__":
    main()
