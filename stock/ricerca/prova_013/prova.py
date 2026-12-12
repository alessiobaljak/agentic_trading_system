"""Prova 13: la notte fra azioni con il costo d'asta misurato (regole: REGOLE.md, scelte: VERIFICA.md).
Parte A: misura del costo (scrive risultati/costi_asta.csv). Parte B: la notte (W = 252) con quei costi, tre varianti.
Lanciare dalla radice:  python3 -m stock.ricerca.prova_013.prova [a|b|tutto]    (dati prima: python3 -m stock.ricerca.prova_013.scarica)"""
import datetime
import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, per_anno, sharpe
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013.scarica import giorni_campionati, file_giorno

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
SEME, RIPETIZIONI = 13, 1000
W = 252
N_LATO, PESO, SEC, PRESTITO = p6.N_LATO, p6.PESO, p6.SEC, p6.PRESTITO
PERIODI = {"tutti": (2016, 2024), "2016-18": (2016, 2018), "2019-21": (2019, 2021), "2022-24": (2022, 2024)}


# ------------------------------------------------------------------ comune: segnale, posizioni, gruppi (come prova 6)
def segnale_e_gruppi():
    P, spy, u = p6.carica()
    notte, elig, scambi = p6.prepara(P, u)
    cal = notte.index
    sg = notte.rolling(W, min_periods=math.ceil(0.9 * W)).mean().to_numpy()
    el, sc = elig.to_numpy(), scambi.to_numpy()
    return P, spy, notte, elig, scambi, cal, sg, el, sc


def top_di(i, el, sc):
    el_idx = np.flatnonzero(el[i])
    v = sc[i][el_idx]
    return set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])


def posizioni_di(i, el, sc, sg):
    ok = el[i] & ~np.isnan(sg[i])
    if ok.sum() < 100:
        return None
    idx = np.flatnonzero(ok); s = sg[i][idx]
    return set(idx[np.argsort(-s, kind="stable")[:N_LATO]]), set(idx[np.argsort(s, kind="stable")[:N_LATO]])


# ------------------------------------------------------------------ parte A
def leggi_finestra(g, tipo):
    f = file_giorno(g, tipo)
    d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    if d.empty:
        return d
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK)
    d["hm"] = d["ora"].dt.strftime("%H:%M")
    d["PrezzoMedio"] = d["PrezzoMedio"].fillna(d["Close"])
    return d[d["Volume"] > 0]


def riferimenti(d, finestra_prima, finestra_dopo):
    """Per simbolo: barre e prezzo medio ponderato col volume nelle due finestre (liste di HH:MM)."""
    out = {}
    for nome, fin in (("prima", finestra_prima), ("dopo", finestra_dopo)):
        x = d[d["hm"].isin(fin)]
        gg = x.assign(pv=x["PrezzoMedio"] * x["Volume"]).groupby("simbolo").agg(n=("Volume", "size"), pv=("pv", "sum"), v=("Volume", "sum"))
        out[nome] = gg
    return out


AP_PRIMA = ["09:25", "09:26", "09:27", "09:28", "09:29"]; AP_DOPO = ["09:31", "09:32", "09:33", "09:34", "09:35"]
CH_PRIMA = ["15:55", "15:56", "15:57", "15:58", "15:59"]; CH_DOPO = ["16:01", "16:02", "16:03", "16:04", "16:05"]


def costruisci_casi():
    P, spy, notte, elig, scambi, cal, sg, el, sc = segnale_e_gruppi()
    colonne = list(notte.columns)
    pos_cache, top_cache = {}, {}

    def pos(i):
        if i not in pos_cache:
            pos_cache[i] = posizioni_di(i, el, sc, sg) if i >= 0 else None
        return pos_cache[i]

    def top(i):
        if i not in top_cache:
            top_cache[i] = top_di(i, el, sc)
        return top_cache[i]

    righe = []
    giorni = [g for g in giorni_campionati() if file_giorno(g, "g").exists()]
    pos_giorno = {g: i for i, g in enumerate(cal)}
    for g in giorni:
        k = pos_giorno.get(g)
        if k is None:
            continue
        dg = pd.read_csv(file_giorno(g, "g"), dtype={"simbolo": str}, keep_default_na=False).set_index("simbolo")
        ap, ch = leggi_finestra(g, "ap"), leggi_finestra(g, "ch")
        rap = riferimenti(ap, AP_PRIMA, AP_DOPO) if len(ap) else None
        rch = riferimenti(ch, CH_PRIMA, CH_DOPO) if len(ch) else None
        for asta, i_sig in (("ap", k - 1), ("ch", k)):      # gruppo, eleggibili e posizioni dal giorno del segnale
            if i_sig < 0:
                continue
            ref = rap if asta == "ap" else rch
            mn = ap if asta == "ap" else ch
            hm_chk, col_chk = ("09:30", "Open") if asta == "ap" else ("16:00", "Close")
            chk = mn[mn["hm"] == hm_chk].set_index("simbolo")[col_chk] if len(mn) else pd.Series(dtype=float)
            p = pos(i_sig); T = top(i_sig)
            lunghi, corti = p if p else (set(), set())
            for j in np.flatnonzero(el[i_sig]):
                s = colonne[j]
                caso = {"giorno": g, "asta": asta, "simbolo": s, "gruppo": "top100" if j in T else "altre",
                        "lato": 0, "A": np.nan, "A_min": np.nan, "prima": np.nan, "dopo": np.nan, "n_prima": 0, "n_dopo": 0}
                if j in lunghi:
                    caso["lato"] = 1 if asta == "ch" else -1
                elif j in corti:
                    caso["lato"] = -1 if asta == "ch" else 1
                if s in dg.index:
                    r = dg.loc[s]
                    A = r["Open"] if asta == "ap" else r["Close"]
                    if A > 0 and r["Open"] > 0 and r["Close"] > 0:
                        caso["A"] = float(A)
                        if s in chk.index:
                            caso["A_min"] = float(chk.loc[s])
                        if ref is not None:
                            for nome in ("prima", "dopo"):
                                t = ref[nome]
                                if s in t.index:
                                    caso["n_" + nome] = int(t.loc[s, "n"]); caso[nome] = float(t.loc[s, "pv"] / t.loc[s, "v"])
                righe.append(caso)
    c = pd.DataFrame(righe)
    c["mese"] = c["giorno"].dt.to_period("M")
    return c


def statistica_titoli(x, valore):
    """Mediana sui titoli della media sui giorni."""
    return float(x.groupby("simbolo")[valore].mean().median())


def intervallo(x, valore, rng):
    """Intervallo al 95%: blocchi per mese, ripescati con rimessa."""
    mesi = np.array(sorted(x["mese"].unique()))
    if len(mesi) < 2:
        return (float("nan"), float("nan"))
    titoli = np.array(sorted(x["simbolo"].unique()))
    S = np.zeros((len(mesi), len(titoli))); N = np.zeros_like(S)
    mi = pd.Index(mesi).get_indexer(x["mese"]); ti = pd.Index(titoli).get_indexer(x["simbolo"])
    np.add.at(S, (mi, ti), x[valore].to_numpy()); np.add.at(N, (mi, ti), 1.0)
    stime = np.empty(RIPETIZIONI)
    for r in range(RIPETIZIONI):
        w = np.bincount(rng.integers(0, len(mesi), len(mesi)), minlength=len(mesi)).astype(float)
        n = w @ N; s = w @ S
        ok = n > 0
        stime[r] = np.median(s[ok] / n[ok])
    return float(np.percentile(stime, 2.5)), float(np.percentile(stime, 97.5))


def parte_a():
    c = costruisci_casi()
    c.to_csv(RIS / "casi_asta.csv.gz", index=False)
    rep = {"casi_elegibili": int(len(c))}
    # controllo A contro minuto
    chk = c.dropna(subset=["A", "A_min"])
    rep["controllo_A"] = {}
    for asta in ("ap", "ch"):
        x = chk[chk["asta"] == asta]
        rep["controllo_A"][asta] = {"casi": int(len(x)), "quota_entro_0.01pct": float((np.abs(x["A"] / x["A_min"] - 1) <= 1e-4).mean())}
    usa_minuto = {a: rep["controllo_A"][a]["quota_entro_0.01pct"] < 0.90 for a in ("ap", "ch")}
    rep["usa_minuto_come_A"] = usa_minuto
    for a, flag in usa_minuto.items():
        if flag:
            m = c["asta"] == a
            c.loc[m, "A"] = c.loc[m, "A_min"]
    c = c[c["A"].notna()].copy() if False else c   # il caso senza A resta nel denominatore della quota
    rows, quote = [], {}
    rng_base = SEME
    for gruppo in ("top100", "altre"):
        for asta in ("ap", "ch"):
            x = c[(c["gruppo"] == gruppo) & (c["asta"] == asta)]
            due = x["A"].notna() & (x["n_prima"] >= 2) & (x["n_dopo"] >= 2)
            quota_due = float(due.mean())
            modo = "due"
            if quota_due < 0.5:
                modo = "dopo" if asta == "ap" else "prima"
                tenuti = x["A"].notna() & (x["n_" + modo] >= 2)
            else:
                tenuti = due
            quote[f"{gruppo}/{asta}"] = {"quota_due_finestre": quota_due, "modo": modo, "quota_tenuta": float(tenuti.mean()), "casi_tenuti": int(tenuti.sum()),
                                         "casi_con_barra_giornaliera": int(x["A"].notna().sum()), "casi_totali": int(len(x))}
            t = x[tenuti].copy()
            t["R"] = (t["prima"] + t["dopo"]) / 2 if modo == "due" else t[modo]
            t["scarto"] = np.log(t["A"] / t["R"])
            t = t[np.isfinite(t["scarto"])]
            t["costo_pos"] = t["lato"] * t["scarto"]
            t["assoluto"] = t["scarto"].abs() / 2
            t["anno"] = t["giorno"].dt.year
            pos = t[t["lato"] != 0]
            for nome_p, (a0, a1) in PERIODI.items():
                tp = t[(t["anno"] >= a0) & (t["anno"] <= a1)]; pp = pos[(pos["anno"] >= a0) & (pos["anno"] <= a1)]
                for stat, d, val in (("C_posizioni", pp, "costo_pos"), ("C_assoluto", tp, "assoluto"), ("C_assoluto_solo_posizioni", pp, "assoluto")):
                    if len(d) < 5:
                        rows.append({"gruppo": gruppo, "asta": asta, "statistica": stat, "periodo": nome_p, "valore": np.nan, "ic_basso": np.nan,
                                     "ic_alto": np.nan, "n_titoli": 0, "n_casi": len(d), "media_semplice_casi": np.nan,
                                     "quota_tenuta": quote[f"{gruppo}/{asta}"]["quota_tenuta"], "modo": modo}); continue
                    lo, hi = intervallo(d, val, np.random.default_rng(rng_base))
                    rows.append({"gruppo": gruppo, "asta": asta, "statistica": stat, "periodo": nome_p, "valore": statistica_titoli(d, val),
                                 "ic_basso": lo, "ic_alto": hi, "n_titoli": int(d["simbolo"].nunique()), "n_casi": int(len(d)),
                                 "media_semplice_casi": float(d[val].mean()), "quota_tenuta": quote[f"{gruppo}/{asta}"]["quota_tenuta"], "modo": modo})
    out = pd.DataFrame(rows)
    out.to_csv(RIS / "costi_asta.csv", index=False)
    rep["quote"] = quote
    json.dump(rep, open(RIS / "parte_a_controlli.json", "w"), indent=1, default=str)
    return out, rep


# ------------------------------------------------------------------ parte B
def tassi_da_costi():
    d = pd.read_csv(RIS / "costi_asta.csv")
    d = d[d["periodo"] == "tutti"]
    def v(stat, g, a):
        return float(d[(d["statistica"] == stat) & (d["gruppo"] == g) & (d["asta"] == a)]["valore"].iloc[0])
    pos = {g: (max(0.0, v("C_posizioni", g, "ch")), max(0.0, v("C_posizioni", g, "ap"))) for g in ("top100", "altre")}
    ass = {g: (v("C_assoluto", g, "ch"), v("C_assoluto", g, "ap")) for g in ("top100", "altre")}
    meta = {"top100": (0.0001, 0.0001), "altre": (0.00025, 0.00025)}
    return {"1 C_posizioni": pos, "2 C_assoluto": ass, "3 controllo metà costi prova 6": meta}


def serie_notte(tassi, notte, elig, scambi):
    """Come prova_006.prova.serie_variante (W = 252), con costi per gruppo e per asta: tassi[gruppo] = (chiusura, apertura)."""
    cal = notte.index
    sg = notte.rolling(W, min_periods=math.ceil(0.9 * W)).mean().to_numpy()
    nt = notte.to_numpy(); el = elig.to_numpy(); sc = scambi.to_numpy()
    out = {k: np.full(len(cal), np.nan) for k in ("lordo", "netto", "tasse")}
    saltati = 0
    for i in range(len(cal) - 1):
        ok = el[i] & ~np.isnan(sg[i])
        if ok.sum() < 100:
            saltati += 1; continue
        idx = np.flatnonzero(ok); s = sg[i][idx]
        lunghi = idx[np.argsort(-s, kind="stable")[:N_LATO]]; corti = idx[np.argsort(s, kind="stable")[:N_LATO]]
        n_l, n_c = np.nan_to_num(nt[i + 1][lunghi]), np.nan_to_num(nt[i + 1][corti])
        lordo = PESO * (n_l.sum() - n_c.sum())
        el_idx = np.flatnonzero(el[i]); v = sc[i][el_idx]
        top = set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])
        giorni_cal = (cal[i + 1] - cal[i]).days
        fisso = SEC * 1.0 + PRESTITO * giorni_cal * 0.5
        costo = PESO * sum(sum(tassi["top100" if j in top else "altre"]) for j in np.concatenate([lunghi, corti]))
        out["lordo"][i + 1] = lordo; out["netto"][i + 1] = lordo - (costo + fisso); out["tasse"][i + 1] = lordo - fisso
    return {k: pd.Series(v, index=cal).dropna() for k, v in out.items()}, saltati


def registra(variante, costi, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 13, "variante": variante,
                       "costi": costi, "seme": SEME, "giorni": giorni, "sharpe": sh, "annuo": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def parte_b():
    P, spy, notte, elig, scambi, cal, sg, el, sc = segnale_e_gruppi()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    spy_notte = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    tassi = tassi_da_costi()
    risultati, reg = {}, {}
    rif6, _ = p6.serie_variante(252, notte, elig, scambi, cal)
    for nome, tt in tassi.items():
        try:
            s, saltati = serie_notte(tt, notte, elig, scambi)
            controlla_serie(s["netto"], prova=13)
            pd.DataFrame(s).to_csv(RIS / f"serie_{nome.split()[0]}.csv", index_label="giorno")
            r = {"tassi": tt, "saltati": saltati}
            for lab, k in (("netto", "netto"), ("senza costi", "lordo")):
                x = s[k]; e = esame(x, spy_cc.reindex(x.index))
                e["beta_spy_giorno"] = p6.regressione(x, spy_cc); e["beta_spy_notte"] = p6.regressione(x, spy_notte)
                e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
                e["peggiori_5_anni"] = sorted(per_anno(x)[0].items(), key=lambda t: t[1])[:5]
                e["ultimi_5_anni"] = misure(x[x.index.year >= 2020])
                e["passa_tutto"] = bool(e["esame"]["passa_esame_e_confronto"] and e["beta_ok"])
                e["costo_medio_giorno"] = float((s["lordo"] - x).mean()) if k == "netto" else 0.0
                r[lab] = e
            if nome.startswith("3"):
                d = abs(r["netto"]["misure"]["sharpe"] - misure(rif6["meta"])["sharpe"])
                r["differenza_sharpe_con_prova6"] = float(d)
                r["errore_riproduzione"] = bool(d > 0.02)
            r["tasse_solo"] = {"sharpe": sharpe(s["tasse"]), "annuo_composto": misure(s["tasse"])["annuo_composto"],
                               "costo_medio_giorno": float((s["lordo"] - s["tasse"]).mean())}
            risultati[nome] = r
            e = r["netto"]; m = e["misure"]
            motivi = e["esame"]["motivi"] + ([] if e["beta_ok"] else ["beta fuori da ±0,3"]) + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])
            registra(nome, json.dumps({g: [round(a, 6) for a in v] for g, v in tt.items()}), m["giorni"], round(m["sharpe"], 3), round(m["annuo_composto"], 4),
                     "PASSA" if e["passa_tutto"] else "NON PASSA: " + "; ".join(motivi))
        except Exception as ex:
            traceback.print_exc()
            registra(nome, "-", 0, "", "", "FALLITA: " + repr(ex))
    json.dump(risultati, open(RIS / "risultati.json", "w"), indent=1, default=str)
    for n, r in risultati.items():
        for lab in ("netto", "senza costi"):
            e = r[lab]; m = e["misure"]
            print(f"{n} | {lab} | g {m['giorni']} | ann {m['annuo_composto']*100:.1f}% | Sh {m['sharpe']:.2f} | disc {m['discesa_max']*100:.1f}% | "
                  f"t {e['in_vigore']['t_robusto']:.2f} | p {e['in_vigore']['probabilita']:.2f} | beta {e['beta_spy_giorno']['beta']:.2f}/{e['beta_spy_notte']['beta']:.2f} | "
                  f"{'PASSA' if e['passa_tutto'] else 'NO'} {e['esame']['anni_non_positivi']}")
    return risultati


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa in ("a", "tutto"):
        out, rep = parte_a()
        print(json.dumps(rep["controllo_A"]), json.dumps(rep["quote"], default=str)[:1500])
        print(out[out["periodo"] == "tutti"].round(6).to_string())
    if cosa in ("b", "tutto"):
        parte_b()
