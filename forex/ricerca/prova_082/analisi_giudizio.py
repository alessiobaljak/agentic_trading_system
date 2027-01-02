"""Conti di contorno del giudizio (prova 82). Non cambia le ricette: chiama `ricette.calcola` e ricostruisce il conto ora per ora dalle operazioni.
FOREX_GIUDIZIO=82 PYTHONPATH=. python3 -m forex.ricerca.prova_082.analisi_giudizio CARTELLA_DEL_TESTO   -> giudizio.csv qui accanto e il testo nella cartella."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.prova_082 import ricette as R

QUI = Path(__file__).parent
FUORI = Path(sys.argv[1]) / "analisi.txt"
righe, testo = [], []
PERIODI = {**{str(a): (f"{a}-01-01", f"{a}-12-31") for a in range(2016, 2025)}, "2016-2020": ("2016-01-01", "2020-12-31"), "2021-2022": ("2021-01-01", "2022-12-31"),
           "2023-2024": ("2023-01-01", "2024-12-31"), "2021-2024": ("2021-01-01", "2024-12-31"), "2016-2024": ("2016-01-01", "2024-12-31")}


def metti(ric, voce, periodo, valore):
    righe.append((ric, voce, periodo, round(float(valore), 6)))


def dici(*a):
    testo.append(" ".join(str(x) for x in a))


def misure(ric, x, suffisso=""):
    for k, (da, a) in PERIODI.items():
        v = x[da:a]; c = (1 + v).cumprod()
        metti(ric, "rendimento_punti" + suffisso, k, ((1 + v).prod() - 1) * 100)
        metti(ric, "rendimento_annuo_punti" + suffisso, k, (float((1 + v).prod()) ** (260 / len(v)) - 1) * 100)
        metti(ric, "sharpe" + suffisso, k, esame.sharpe(v))
        metti(ric, "discesa_punti" + suffisso, k, float((c / np.maximum(1, c.cummax()) - 1).min()) * 100)
        metti(ric, "mesi_in_guadagno_su_100" + suffisso, k, esame.mesi_in_guadagno(v))


def sotto(p0, coppie):
    j = [p0["coppie"].index(c) for c in coppie]
    return {k: (v[:, j] if k in ("c", "h", "l", "n", "x", "xm", "seg", "ult") else v) for k, v in p0.items() if k != "coppie"} | {"coppie": list(coppie)}


def coppie_di(pesi):
    c = list(dict.fromkeys(x for g in pesi for x in R.GAMBE[g][1])); return c + [x for x in R.MAGGIORI if x not in c]


P0 = R.carica(coppie_di(R.RICETTE[2]))
SERIE, ESAMI = {}, {}
for n in (1, 2, 3):
    pesi = R.RICETTE[n]; p = sotto(P0, coppie_di(pesi))
    x, a = R.calcola(n, p=p); SERIE[n] = x
    salvata = pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]
    dici(f"R{n} scarto massimo fra il ricalcolo e la serie lanciata", float((x - salvata).abs().max()))
    misure(n, x)
    # ---- ricostruzione ora per ora
    T, N = p["c"].shape; g = p["giorno"]; fine = np.r_[g[1:] != g[:-1], True]; inizio = int(np.where(g >= pd.Timestamp("2016-01-01"))[0][0])
    v2 = R.dollari(p); su, giu = R.notti(p); d, s = R.spese_ore(p); op = a["operazioni"]
    ti = p["t"].get_indexer(pd.to_datetime(op["ora_greenwich"])); ji = np.array([p["coppie"].index(c) for c in op["coppia"]]); assert (ti >= 0).all()
    per_ora = {}
    for i, t in enumerate(ti): per_ora.setdefault(int(t), []).append(i)
    dopo, spesa, quota = op["dopo"].to_numpy(), op["spesa"].to_numpy(), op["quota"].to_numpy()
    L, S, Nn, pos = (np.zeros((T, N)) for _ in range(4)); u = np.zeros(N); pz = p["ult"][inizio - 1].copy(); E = R.CONTO; X, U = p["x"], p["ult"]
    for t in range(inizio, T):
        E0 = E; ok = ~np.isnan(X[t]); m = ok & (u != 0)
        L[t, m] = u[m] * (X[t, m] - pz[m]) * v2[t, m] / E0; pz[ok] = X[t, ok]
        for i in per_ora.get(t, ()):
            S[t, ji[i]] -= spesa[i]; u[ji[i]] = dopo[i]
        m = u != 0
        L[t, m] += u[m] * (U[t, m] - pz[m]) * v2[t, m] / E0; pz = U[t].copy()
        E = E0 * (1 + L[t].sum() + S[t].sum())
        if fine[t]:
            val = u * U[t] * v2[t]; nt = np.where(m, np.abs(val) * np.where(u > 0, su[t], giu[t]), 0.0); Nn[t] = nt / E0; E += nt.sum()
        pos[t, m] = (u[m] * U[t, m] * v2[t, m]) / E
    nel = (g <= R.ar.FINE) & (np.arange(T) >= inizio)
    finale_ric = R.CONTO * np.prod(1 + (L + S + Nn)[inizio:].sum(1)[g[inizio:] <= R.ar.FINE]); finale = R.CONTO * np.prod(1 + x)
    dici(f"R{n} conto finale del programma {finale:.2f}, ricostruito {finale_ric:.2f}")
    M = {"lordo": L, "spese": S, "notti": Nn, "notti_incassate": np.maximum(Nn, 0), "notti_pagate": np.minimum(Nn, 0), "netto": L + S + Nn}
    sc = np.abs(quota) * s[ti, ji]; oq = pd.DataFrame({"g": g[ti], "giro": np.abs(quota) / 2, "scarto": -sc, "differenza": -(spesa - sc), "commissione": -R.spese.RICARICO * np.maximum(quota, 0)})
    rim = np.isnan(p["x"]) & (np.abs(np.diff(a["q"], axis=0, prepend=a["q"][:1])) > 0.05) & (p["ora"] != 17)[:, None] & (p["ora"] != 18)[:, None]; rim[:inizio] = False
    giorni_ora = pd.DatetimeIndex(g)
    for k, (da, al) in PERIODI.items():
        m = nel & np.asarray((giorni_ora >= da) & (giorni_ora <= al))
        for nome, Z in M.items(): metti(n, nome + "_somma_punti", k, Z[m].sum() * 100)
        for nome in ("lordo", "netto"):
            giornaliero = pd.Series(M[nome][m].sum(1), index=giorni_ora[m]).groupby(level=0).sum()
            metti(n, nome + "_composto_punti", k, (np.prod(1 + giornaliero) - 1) * 100)
        o = oq[(oq.g >= da) & (oq.g <= al)]; giri = o.giro.sum()
        metti(n, "ordini", k, len(o)); metti(n, "giri_di_andata_e_ritorno_volte_il_conto", k, giri)
        for nome in ("differenza", "scarto", "commissione"): metti(n, nome + "_somma_punti", k, o[nome].sum() * 100)
        metti(n, "guadagno_medio_per_giro_prima_delle_spese_su_100", k, L[m].sum() / giri * 100)
        metti(n, "guadagno_medio_per_giro_dopo_le_spese_su_100", k, M["netto"][m].sum() / giri * 100)
        lv = a["leva"][m]; metti(n, "leva_media", k, lv.mean()); metti(n, "leva_massima", k, lv.max())
        dg = a["dentro_il_giorno"][da:al]; metti(n, "perdita_peggiore_dentro_il_giorno_punti", k, dg.min() * 100)
        metti(n, "ordini_rimandati_ore_coppia", k, rim[m].sum())
        for j, c in enumerate(p["coppie"]):
            for nome in ("lordo", "netto"): metti(n, f"coppia_{c}_{nome}_somma_punti", k, M[nome][m, j].sum() * 100)
        for val in sorted({c[:3] for c in p["coppie"]} | {c[3:] for c in p["coppie"]}):
            jj = [j for j, c in enumerate(p["coppie"]) if val in (c[:3], c[3:])]
            metti(n, f"valuta_{val}_netto_somma_punti", k, M["netto"][m][:, jj].sum() * 100)
    for k in ("2016-2024", "2016-2020", "2021-2024"):
        da, al = PERIODI[k]; v = x[da:al]; best = v.nlargest(10)
        metti(n, "dieci_giorni_migliori_somma_punti", k, best.sum() * 100); metti(n, "somma_di_tutti_i_giorni_punti", k, v.sum() * 100)
        metti(n, "rendimento_senza_i_dieci_migliori_punti", k, ((1 + v.drop(best.index)).prod() - 1) * 100)
        dg = a["dentro_il_giorno"][da:al]; dici(f"R{n} {k} giorno peggiore dall'interno", str(dg.idxmin().date()), round(dg.min() * 100, 2), "giorno peggiore a chiusura", str(v.idxmin().date()), round(v.min() * 100, 2))
    # ---- giorni da ricordare
    lira = [j for j, c in enumerate(p["coppie"]) if c.endswith("TRY")]
    net = M["netto"]
    for giorno in ("2016-10-07", "2019-01-03", "2024-08-05"):
        m = np.asarray(giorni_ora == giorno); per = {p["coppie"][j]: round(float(net[m, j].sum() * 100), 2) for j in range(N) if abs(net[m, j].sum()) > 5e-4}
        prima = np.where(m)[0][0] - 1; tenute = {p["coppie"][j]: round(float(pos[prima, j]), 2) for j in range(N) if abs(pos[prima, j]) > 0.01}
        metti(n, "giorno_netto_punti", giorno, x[giorno] * 100); metti(n, "giorno_dentro_punti", giorno, a["dentro_il_giorno"][giorno] * 100)
        dici(f"R{n} {giorno}: giorno", round(x[giorno] * 100, 2), "dentro", round(a["dentro_il_giorno"][giorno] * 100, 2), "per coppia", per, "posizioni la sera prima (volte il conto)", tenute)
    m = np.asarray((giorni_ora >= "2021-12-01") & (giorni_ora <= "2021-12-31")); v = x["2021-12-01":"2021-12-31"]
    metti(n, "dicembre_2021_netto_punti", "2021-12", ((1 + v).prod() - 1) * 100)
    for nome in ("lordo", "spese", "notti", "netto"): metti(n, f"dicembre_2021_lira_{nome}_punti", "2021-12", M[nome][m][:, lira].sum() * 100)
    gl = pd.Series(net[m][:, lira].sum(1), index=giorni_ora[m]).groupby(level=0).sum(); pl = pd.Series(pos[m][:, lira].sum(1), index=giorni_ora[m]).groupby(level=0).last()
    dici(f"R{n} dicembre 2021: conto", round(((1 + v).prod() - 1) * 100, 2), "lira", {k: round(float(M[k][m][:, lira].sum() * 100), 2) for k in ("lordo", "spese", "notti", "netto")},
         "giorni lira peggiori/migliori", [(str(i.date()), round(float(y) * 100, 2)) for i, y in pd.concat([gl.nsmallest(3), gl.nlargest(3)]).items()], "posizione lira la sera (volte il conto) min", round(float(pl.min()), 2), "max", round(float(pl.max()), 2))
    b = np.asarray((giorni_ora >= "2023-02-20") & (giorni_ora <= "2023-07-28")); resto = np.asarray(giorni_ora.year == 2023) & ~b
    for nome, m in (("buchi_2023_02_20_07_28", b), ("resto_del_2023", resto)):
        aperte = np.abs(pos[m]) > 0.01; manca = np.isnan(p["x"][m]) & aperte & ((p["ora"][m] != 17) & (p["ora"][m] != 18))[:, None]
        sett = m.sum() / 120
        for voce, val in (("netto_somma_punti", net[m].sum() * 100), ("lordo_somma_punti", L[m].sum() * 100), ("ore_coppia_con_posizione_senza_prezzo_su_100", manca.sum() / max(aperte.sum(), 1) * 100),
                          ("ordini_rimandati_ore_coppia_a_settimana", rim[m].sum() / sett), ("ordini_a_settimana", np.isin(ti, np.where(m)[0]).sum() / sett)):
            metti(n, voce, nome, val)
    # uscite slittate: un ordine che riduce, con il prezzo mancante nell'ora di mercato precedente (fuori da 17 e 18) per quella coppia
    utile = np.where((p["ora"] != 17) & (p["ora"] != 18))[0]; prec = utile[np.maximum(np.searchsorted(utile, ti) - 1, 0)]
    riduce = (np.abs(op["dopo"].to_numpy()) < np.abs(op["prima"].to_numpy())) | (op["dopo"].to_numpy() * op["prima"].to_numpy() < 0)
    slit = riduce & np.isnan(p["x"][prec, ji]) & rim[prec, ji]
    for k in ("2016-2020", "2021-2024", "2023"):
        da, al = PERIODI[k]; m = (oq.g >= da).to_numpy() & (oq.g <= al).to_numpy()
        metti(n, "uscite_slittate", k, (slit & m).sum()); metti(n, "ordini_che_riducono", k, (riduce & m).sum())
    # ---- accanto, senza decidere
    for suff, kw in (("_spese_doppie", {"doppie": 2}), ("_lira_piu_20", {"lira_extra": 0.20})):
        y, _ = R.calcola(n, p=p, q=a["q"], **kw); misure(n, y, suff); ESAMI[(n, suff)] = y
    dici()

soli = {"A": 1.0, "G": 0.8, "B": 0.4, "D": 0.4, "E": 0.25}
for gm, w in soli.items():
    pesi = {gm: w}; p = sotto(P0, coppie_di(pesi)); y, a = R.calcola(0, pesi=pesi, p=p); misure("gamba_" + gm, y)
    metti("gamba_" + gm, "ordini", "2016-2024", len(a["operazioni"])); metti("gamba_" + gm, "leva_massima", "2016-2024", a["leva"].max())

sh = [esame.sharpe(SERIE[n]) for n in (1, 2, 3)]
for n in (1, 2, 3):
    for suff, y in (("", SERIE[n]), ("_spese_doppie", ESAMI[(n, "_spese_doppie")]), ("_lira_piu_20", ESAMI[(n, "_lira_piu_20")])):
        shv = sh if not suff else [esame.sharpe(ESAMI[(k, suff)]) for k in (1, 2, 3)]
        e, gi = esame.esame(y, shv), esame.giudizio(y)
        dici(f"R{n}{suff} | {e['scritta']} | t {e['t_robusto']:.2f} p {e['probabilita']:.3f} sharpe {e['sharpe']:.2f} annuo {e['rendimento_annuo']*100:.1f} discesa {e['discesa_max']*100:.1f} mesi {e['mesi_in_guadagno']:.0f}")
        dici(f"R{n}{suff} | giudizio passa={gi['passa']} motivi={gi['motivi']} | p {gi['probabilita']:.3f} sharpe {gi['sharpe']:.2f} t {gi['t_robusto']:.2f} annuo {gi['rendimento_annuo']*100:.1f}")
        for k, val in (("esame_t_robusto", e["t_robusto"]), ("esame_probabilita", e["probabilita"]), ("esame_passa", e["passa"])): metti(n, k + suff, "2016-2024", val)
        for k, val in (("giudizio_probabilita", gi["probabilita"]), ("giudizio_t_robusto", gi["t_robusto"]), ("giudizio_passa", gi["passa"])): metti(n, k + suff, "2021-2024", val)

pd.DataFrame(righe, columns=["ricetta", "voce", "periodo", "valore"]).to_csv(QUI / "giudizio.csv", index=False)
FUORI.write_text("\n".join(testo) + "\n", encoding="utf-8")
print("fatto", len(righe))
