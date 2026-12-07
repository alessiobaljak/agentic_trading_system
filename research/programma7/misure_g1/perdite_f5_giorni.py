"""F5 giorno per giorno (misura descrittiva, 7 dicembre 2026, richiesta del proprietario). Nessuna variante.

Le quantita' di F5 restano ferme dal lunedi' al lunedi' dopo. Guadagno del giorno (in unita' del capitale del lunedi') = somma sulle monete di
peso x (valore relativo di fine giorno - valore relativo di inizio giorno) - peso x funding del giorno - spese a limite del lunedi' (tutte sul giorno del ribilancio).
Il rendimento del giorno e' il guadagno diviso per il valore del conto a inizio giorno (1 il lunedi'), cosi' i 7 giorni composti danno la settimana.
Uso: python3 -m research.programma7.misure_g1.perdite_f5_giorni   -> perdite_periodi_F5_giorni.csv, perdite_f5_giorni_numeri.json, perdite_f5_giorni_sezione.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7.misure_g1.perdite_famiglie import NOMI, famiglia

QUI = Path(__file__).resolve().parent
RIS_CF = QUI.parent / "risultati_capitale_finale"


def main() -> int:
    from research.programma6 import seconda as sc, sesta as se
    from research.programma7 import centosettantaquattresima as f5
    ctx = f5.contesto()
    pan, ps = ctx["pan"], ctx["ps"]
    simboli = list(ctx["simboli"])
    nomi = np.array(simboli)
    btc = simboli.index("BTCUSDT")
    lun = ps["lunedi"]
    righe = np.flatnonzero(lun >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    d1 = f5.conta(ctx, 1.0, nrow)
    sp_sett = d1["spese"].to_numpy()
    spm = d1["spese_mercato"].to_numpy()
    costo = ctx["costo"]
    Rg = sc.rendimenti(pan)
    Fg = np.nan_to_num(pan["funding"])
    W5 = ctx["W5"]
    out, par = [], []
    deriva = np.zeros(W5.shape[1])
    # la deriva serve solo per ripartire le spese del lunedi' fra i lati: la prendo come te.conto
    R0w, Fw = np.nan_to_num(ctx["R"]), np.nan_to_num(ctx["F"])
    for w in range(nrow):
        x = W5[w]
        dd = np.abs(x - deriva)
        prec = deriva.copy()
        sp_i = dd * costo
        nm = (x * R0w[w]).sum() - sp_i.sum() - (x * Fw[w]).sum()
        deriva = x * (1 + R0w[w]) / (1 + nm) if 1 + nm > 0 else np.zeros(len(x))
        if w < righe[0]:
            continue
        L, S = x > 0, x < 0
        scal = sp_sett[w] / sp_i.sum() if sp_i.sum() > 0 else 0.0
        Lc, Sc = (x > 0) | ((x == 0) & (prec > 0)), (x < 0) | ((x == 0) & (prec < 0))   # chi esce paga sul lato in cui era
        spl, sps = float(sp_i[Lc].sum() * scal), float(sp_i[Sc].sum() * scal)
        m = int(lun[w])
        U = ps["U"][w]
        cum = np.ones(len(x))
        V = 1.0
        for i in range(7):
            idx = m + i - pan["t0"]
            r = Rg[idx]
            nuovo = cum * (1 + r)
            pz = x * (nuovo - cum)
            fu = -x * Fg[idx]
            c_l, c_s = (spl, sps) if i == 0 else (0.0, 0.0)
            tot = pz + fu
            g = tot.sum() - c_l - c_s
            tot_m = tot.copy()
            row = {"data": sc.data(m + i), "settimana": sc.data(m), "netto": g / V, "prezzo_comprato": pz[L].sum() / V, "prezzo_venduto": pz[S].sum() / V,
                   "funding_comprato": fu[L].sum() / V, "funding_venduto": fu[S].sum() / V, "spese": (c_l + c_s) / V, "spese_comprato": c_l / V, "spese_venduto": c_s / V,
                   "btc": float(r[btc]), "mercato_100": float(np.mean(r[U])) if U.any() else np.nan, "monete": int((x != 0).sum())}
            for lato, mask in (("venduta", S), ("comprata", L)):
                idxs = np.flatnonzero(mask)
                j = idxs[np.argmin(pz[idxs])] if len(idxs) else None
                row[f"peggiore_{lato}"] = nomi[j] if j is not None else ""
                row[f"peggiore_{lato}_rend"] = float(r[j]) if j is not None else 0.0
                row[f"peggiore_{lato}_peso"] = float(abs(x[j]) * cum[j] / V) if j is not None else 0.0
                row[f"peggiore_{lato}_prezzo"] = float(pz[j] / V) if j is not None else 0.0
            o = np.argsort(tot_m)[:3]
            row["peggiori_3"] = ";".join(f"{nomi[j]}({'V' if x[j] < 0 else 'C'}{abs(x[j]) * 100:.0f}%,{r[j] * 100:+.0f}%,{tot_m[j] / V * 100:+.2f})" for j in o if tot_m[j] < 0)
            out.append(row)
            V += g
            cum = nuovo
        par.append((sc.data(m), V - 1, d1["netto"].iloc[w]))
    df = pd.DataFrame(out)
    df.to_csv(QUI / "perdite_periodi_F5_giorni.csv", index=False)
    # parita': V - 1 = netto della settimana, e confronto con il file committato
    pa = pd.DataFrame(par, columns=["lunedi", "da_giorni", "da_motore"])
    ref = pd.read_csv(RIS_CF / "settimane_F5_F5_senza_stop.csv.gz")["netto"].to_numpy()
    n = min(len(ref), len(pa))
    dif_ref = float(np.abs(pa.da_giorni.values[:n] - ref[:n]).max())
    dif_mot = float(np.abs(pa.da_giorni - pa.da_motore).max())
    # composto dei giorni per settimana dal rendimento giornaliero
    comp = df.groupby("settimana").netto.apply(lambda s: float(np.prod(1 + s.values) - 1))
    dif_comp = float(np.abs(comp.values[:n] - ref[:n]).max())
    print(f"giorni {len(df)}, settimane {len(pa)}; parita': |somma giorni - motore| max {dif_mot:.2e}; |composto giorni - serie committata| max {dif_comp:.2e}")
    num = {"giorni": int(len(df)), "settimane": int(len(pa)), "parita_max_diff_composto_vs_committata": dif_comp, "parita_max_diff_vs_motore": dif_mot}
    # ------------- analisi
    df["anno"] = df.data.str[:4].astype(int)
    df["fam"] = df.apply(famiglia, axis=1)
    g1 = pd.read_csv(QUI / "perdite_periodi_G1.csv")
    assert (g1.data.values[: len(df)] == df.data.values).all()
    p = df[df.netto < 0]
    tot = -p.netto.sum()
    num["F5_giorni"] = {"in_perdita": int(len(p)), "perdita_pt": float(tot * 100), "guadagno_pt": float(df[df.netto > 0].netto.sum() * 100),
                        "perdita_media_pt": float(-p.netto.mean() * 100), "peggiore_pt": float(p.netto.min() * 100),
                        "quota_20_peggiori": float(-p.netto.nsmallest(20).sum() / tot)}
    fams = {}
    for nome, q in (("2021-2023", df[df.anno <= 2023]), ("2024-oggi", df[df.anno >= 2024]), ("tutto", df)):
        pq = q[q.netto < 0]
        tq = -pq.netto.sum()
        fams[nome] = {k: {"periodi": int((pq.fam == k).sum()), "perdita_pt": float(-pq[pq.fam == k].netto.sum() * 100),
                          "quota": float(-pq[pq.fam == k].netto.sum() / tq)} for k in NOMI}
    num["famiglie"] = fams
    # confronto sugli stessi giorni
    c = pd.DataFrame({"g1": g1.netto.values[: len(df)], "f5": df.netto.values, "data": df.data.values})
    def riga(s):
        q = s[s < 0]
        return {"giorni_in_perdita": int(len(q)), "su": int(len(s)), "perdita_media_pt": float(-q.mean() * 100), "peggiore_pt": float(s.min() * 100),
                "perdita_totale_pt": float(-q.sum() * 100), "media_giorno_pt": float(s.mean() * 100), "deviazione_pt": float(s.std() * 100)}
    num["confronto"] = {"G1": riga(c.g1), "F5": riga(c.f5), "tutti_e_due_in_perdita": int(((c.g1 < 0) & (c.f5 < 0)).sum()),
                        "solo_G1": int(((c.g1 < 0) & (c.f5 >= 0)).sum()), "solo_F5": int(((c.g1 >= 0) & (c.f5 < 0)).sum()),
                        "nessuno": int(((c.g1 >= 0) & (c.f5 >= 0)).sum()), "correlazione": float(np.corrcoef(c.g1, c.f5)[0, 1])}
    cc = num["confronto"]
    # il giorno del ribilancio (lunedi') contro gli altri per F5
    df["giorno_sett"] = pd.to_datetime(df.data).dt.dayofweek
    per_gs = {int(k): {"in_perdita": float((x.netto < 0).mean()), "media_pt": float(x.netto.mean() * 100)} for k, x in df.groupby("giorno_sett")}
    num["F5_per_giorno_della_settimana"] = per_gs
    # moneta venduta che corre, soglia giornaliera 20% e +15%
    mk = {}
    for sg in (0.15, 0.20):
        for nome, q in (("2021-2023", df[df.anno <= 2023]), ("2024-oggi", df[df.anno >= 2024])):
            pq = q[q.netto < 0]
            m_ = pq.peggiore_venduta_rend > sg
            sup = q.peggiore_venduta_rend > sg
            mk[f"{nome}_{int(sg * 100)}"] = {"giorni_soglia": int(sup.sum()), "quota_perdite": float(-pq[m_].netto.sum() / -pq.netto.sum()),
                                           "netto_medio_soglia_pt": float(q[sup].netto.mean() * 100), "netto_medio_altri_pt": float(q[~sup].netto.mean() * 100)}
    num["moneta_venduta_che_corre_giorno"] = mk
    (QUI / "perdite_f5_giorni_numeri.json").write_text(json.dumps(num, indent=1, ensure_ascii=False))
    # ------------- sezione per il rapporto
    L = ["\n## 8. F5 giorno per giorno (aggiunta del 7 dicembre: «confrontare G1 e F5 sulla performance giornaliera»)\n"]
    L.append("Misura descrittiva, nessuna variante. Le quantità di F5 restano ferme dal lunedì al lunedì dopo; il guadagno del giorno è la somma su ogni moneta di quantità × variazione del prezzo del giorno (apertura su apertura, come il motore), "
             "meno il funding del giorno, meno le spese a limite del lunedì messe tutte sul giorno del ribilancio; il rendimento del giorno è dato sul valore del conto a inizio giorno. Script `perdite_f5_giorni.py`, righe in `perdite_periodi_F5_giorni.csv`, numeri in `perdite_f5_giorni_numeri.json`. "
             "Le famiglie sono le stesse di prima (stesse regole, stesso codice).\n")
    L.append(f"**Parità**: {len(df)} giorni in {len(pa)} settimane. Il composto dei sette giorni di ogni settimana ridà la settimana delle serie committate (`risultati_capitale_finale/settimane_F5_F5_senza_stop.csv.gz`) con differenza massima **{dif_comp:.1e}** "
             f"(tolleranza dichiarata 1e-9; sul motore stesso {dif_mot:.1e}).\n")
    f_ = num["F5_giorni"]
    L.append(f"**F5 giornaliera**: {f_['in_perdita']} giorni in perdita su {len(df)} ({f_['in_perdita'] / len(df) * 100:.0f}%), perdite sommate {f_['perdita_pt']:.1f} punti (guadagni {f_['guadagno_pt']:.1f}), perdita media {f_['perdita_media_pt']:.2f}, "
             f"giorno peggiore {f_['peggiore_pt']:.2f}, le 20 peggiori valgono il {f_['quota_20_peggiori'] * 100:.0f}% delle perdite.\n")
    L.append("### Famiglie di causa (F5 giorno per giorno)")
    L.append("| famiglia | giorni | perdita (punti) | **peso** tutto | peso 2021-2023 | peso 2024-oggi |\n|---|---|---|---|---|---|")
    for k in NOMI:
        t = fams["tutto"][k]
        L.append(f"| {k} {NOMI[k]} | {t['periodi']} | {t['perdita_pt']:.1f} | **{t['quota'] * 100:.0f}%** | {fams['2021-2023'][k]['quota'] * 100:.0f}% | {fams['2024-oggi'][k]['quota'] * 100:.0f}% |")
    L.append("\n### G1 e F5 sugli stessi giorni (4 gennaio 2021 - 29 novembre 2026)")
    L.append("| | G1 | F5 |\n|---|---|---|")
    for k, t in (("giorni_in_perdita", "giorni in perdita"), ("perdita_media_pt", "perdita media (punti)"), ("peggiore_pt", "giorno peggiore (punti)"), ("perdita_totale_pt", "perdite sommate (punti)"),
                 ("media_giorno_pt", "guadagno medio al giorno (punti)"), ("deviazione_pt", "deviazione del giorno (punti)")):
        a, b = cc["G1"][k], cc["F5"][k]
        L.append(f"| {t} | {a:.0f} su {cc['G1']['su']} | {b:.0f} su {cc['F5']['su']} |" if k == "giorni_in_perdita" else f"| {t} | {a:.2f} | {b:.2f} |")
    L.append(f"\nGiorni in cui **perdono tutte e due**: {cc['tutti_e_due_in_perdita']}; solo G1: {cc['solo_G1']}; solo F5: {cc['solo_F5']}; nessuna delle due: {cc['nessuno']}. Correlazione dei rendimenti giornalieri G1-F5: {cc['correlazione']:.2f}.\n")
    L.append("F5 per giorno della settimana (lunedì = giorno del ribilancio con le spese): " + "; ".join(
        f"{['lun', 'mar', 'mer', 'gio', 'ven', 'sab', 'dom'][k]} {v['in_perdita'] * 100:.0f}% in perdita, media {v['media_pt']:+.2f}" for k, v in per_gs.items()) + ".\n")
    L.append("### Le 20 giornate peggiori di F5")
    L.append("Punti di capitale (sul valore del conto a inizio giorno). Colonne come la sezione 4.\n")
    L.append("| data | netto | prezzo comprato | prezzo venduto | funding | spese | Bitcoin | 100 monete | fam. | monete peggiori |\n|---|---|---|---|---|---|---|---|---|---|")
    w = df.nsmallest(20, "netto")
    for _, d in w.iterrows():
        L.append(f"| {d.data} | {d.netto * 100:+.2f} | {d.prezzo_comprato * 100:+.2f} | {d.prezzo_venduto * 100:+.2f} | {(d.funding_comprato + d.funding_venduto) * 100:+.2f} | {-d.spese * 100:+.2f} | "
                 f"{d.btc * 100:+.1f} | {d.mercato_100 * 100:+.1f} | {d.fam} | {d.peggiori_3} |")
    L.append("\nFamiglie delle 20 peggiori: " + ", ".join(f"{k} {v}" for k, v in w.fam.value_counts().items()) + ".")
    m15, m20 = mk["2021-2023_15"], mk["2021-2023_20"]
    L.append(f"\n### La moneta venduta che corre, in giorni (per la soglia della variante B di F5)\nSulla giornata di F5 la moneta venduta peggiore sopra +20% pesa nel 2021-2023 il {m20['quota_perdite'] * 100:.0f}% delle perdite (netto medio {m20['netto_medio_soglia_pt']:+.2f} nei {m20['giorni_soglia']} giorni "
             f"contro {m20['netto_medio_altri_pt']:+.2f} negli altri); sopra +15%: {m15['quota_perdite'] * 100:.0f}% ({m15['giorni_soglia']} giorni, {m15['netto_medio_soglia_pt']:+.2f} contro {m15['netto_medio_altri_pt']:+.2f}). "
             f"Nel 2024-oggi: +20% {mk['2024-oggi_20']['quota_perdite'] * 100:.0f}%, +15% {mk['2024-oggi_15']['quota_perdite'] * 100:.0f}%.")
    (QUI / "perdite_f5_giorni_sezione.md").write_text("\n".join(L) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
