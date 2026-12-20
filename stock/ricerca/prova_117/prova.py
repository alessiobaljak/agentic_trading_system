"""Prova 117: la notte fra azioni dentro ogni settore (regole: REGOLE.md, scelte: VERIFICA.md / RISULTATI.md in fondo).
Riusa (importa, senza modificare) il codice delle prove 6 e 13. Lanciare dalla radice con PYTHONDONTWRITEBYTECODE=1:
    python3 -m stock.ricerca.prova_117.prova        (scrive solo in stock/ricerca/prova_117/)"""
import datetime
import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, per_anno
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013 import prova as p13

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
DATI = QUI / "dati"
SEME = 117
W, QUOTA = 252, 0.2
SEC, PRESTITO = p6.SEC, p6.PRESTITO
DEBITO = 0.0675 / 360
LEVE = (1.0, 1.5, 2.0)
VARIANTI = {"V1": "La 13 originale", "V2": "Dentro il settore, 2 cifre", "V3": "Dentro il settore, 3 cifre",
            "V4": "Dentro il settore 2 cifre, neutra alla borsa", "V5": "La 13 neutra alla borsa, senza settori",
            "V6": "Controllo a caso (settori mescolati)"}


# ------------------------------------------------------------------ settori e beta
def codici(colonne):
    """SIC a 2 e 3 cifre per colonna (-1 = senza codice), come la prova 91: sec_sic.csv + simboli_cik.json."""
    dati = Path(p13.dc.DATI)
    sc = {k: int(v) for k, v in json.loads((dati / "p22_sec" / "simboli_cik.json").read_text()).items()}
    sic = pd.read_csv(dati / "sec_sic.csv", dtype=str)
    s4 = dict(zip(sic["cik"].astype(int), sic["sic"]))
    c2 = np.full(len(colonne), -1, int); c3 = np.full(len(colonne), -1, int)
    for j, s in enumerate(colonne):
        c = sc.get(s)
        if c is not None and isinstance(s4.get(c), str) and len(s4[c]) >= 3:
            c2[j] = int(s4[c][:2]); c3[j] = int(s4[c][:3])
    return c2, c3


def codici_a_caso(c2, seme=SEME):
    """Una sola permutazione dei codici a 2 cifre fra i titoli che ne hanno uno (stesse dimensioni dei gruppi)."""
    rng = np.random.default_rng(seme)
    con = np.flatnonzero(c2 >= 0)
    nuovo = c2.copy(); nuovo[con] = c2[con][rng.permutation(len(con))]
    return nuovo


def beta_notte(notte, spy_notte):
    """Beta di ogni titolo sulla notte dello SPY nei 252 giorni che finiscono al giorno del segnale (stessa finestra e stesso minimo
    del segnale: 227 notti valide). Pendenza dei minimi quadrati = cov/var."""
    y = spy_notte.reindex(notte.index)
    m = notte.notna() & y.notna().to_numpy()[:, None]
    x0 = notte.where(m, 0.0); yy = m.mul(y.fillna(0.0), axis=0)
    mp = math.ceil(0.9 * W)
    r = lambda d: d.rolling(W, min_periods=1).sum()
    n, sx, sy = r(m.astype(float)), r(x0), r(yy)
    sxy, syy = r(x0.mul(y.fillna(0.0), axis=0)), r(yy.mul(y.fillna(0.0), axis=0))
    cov = sxy / n - sx * sy / n ** 2; var = syy / n - (sy / n) ** 2
    b = (cov / var).where(n >= mp)
    return b.to_numpy()


# ------------------------------------------------------------------ una variante
def serie_variante(nome, tassi, notte, elig, scambi, sg, cod, beta):
    """cod: None (tutto l'universo, V1/V5) oppure vettore di codici (-1 = senza codice). beta: None (pesi 0,5/0,5) o matrice dei beta."""
    cal = notte.index
    nt, el, sc = notte.to_numpy(), elig.to_numpy(), scambi.to_numpy()
    cols = ("lordo", "netto", "tasse", "gc", "K", "n_pos", "quota_top100", "peso_corto", "senza_codice", "n_ok", "fallback")
    out = {k: np.full(len(cal), np.nan) for k in cols}
    saltati = 0
    for i in range(len(cal) - 1):
        ok = el[i] & ~np.isnan(sg[i])
        if ok.sum() < 100:
            saltati += 1; continue
        idx = np.flatnonzero(ok); s = sg[i][idx]
        if cod is None:
            lunghi = idx[np.argsort(-s, kind="stable")[:p6.N_LATO]]; corti = idx[np.argsort(s, kind="stable")[:p6.N_LATO]]
            K = p6.N_LATO
        else:
            cc = cod[idx]; L, C = [], []
            for g in np.unique(cc[cc >= 0]):
                m = np.flatnonzero(cc == g); n = len(m); k = int(math.floor(QUOTA * n + 1e-9))
                if k == 0:
                    continue
                L.append(idx[m][np.argsort(-s[m], kind="stable")[:k]]); C.append(idx[m][np.argsort(s[m], kind="stable")[:k]])
            if not L:
                saltati += 1; continue
            lunghi, corti = np.concatenate(L), np.concatenate(C); K = len(lunghi)
        wl = 0.5 / K; wc_tot = 0.5; fb = 0.0
        if beta is not None:
            bl, bc = np.nanmean(beta[i][lunghi]), np.nanmean(beta[i][corti])
            if not (bc > 0.1 and bl > 0):                # nan o troppo piccolo: si usa 0,5 e si conta il giorno
                fb = 1.0
            else:
                wc_tot = float(min(1.0, max(0.25, 0.5 * bl / bc)))
        wc = wc_tot / K
        n_l, n_c = np.nan_to_num(nt[i + 1][lunghi]), np.nan_to_num(nt[i + 1][corti])
        lordo = wl * n_l.sum() - wc * n_c.sum()
        el_idx = np.flatnonzero(el[i]); v = sc[i][el_idx]
        top = set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])
        gc = (cal[i + 1] - cal[i]).days
        fisso = SEC * (0.5 + wc_tot) + PRESTITO * gc * wc_tot
        tl = sum(sum(tassi["top100" if j in top else "altre"]) for j in lunghi)
        tc = sum(sum(tassi["top100" if j in top else "altre"]) for j in corti)
        costo = wl * tl + wc * tc
        r = i + 1
        out["lordo"][r] = lordo; out["netto"][r] = lordo - (costo + fisso); out["tasse"][r] = lordo - fisso
        out["gc"][r] = gc; out["K"][r] = K; out["n_pos"][r] = 2 * K
        out["quota_top100"][r] = np.mean([j in top for j in np.concatenate([lunghi, corti])])
        out["peso_corto"][r] = wc_tot; out["fallback"][r] = fb
        out["n_ok"][r] = len(idx); out["senza_codice"][r] = 0 if cod is None else int((cod[idx] < 0).sum())
    return pd.DataFrame(out, index=cal).dropna(subset=["netto"]), saltati


# ------------------------------------------------------------------ misure
def etf_notte(simbolo, cal):
    d = pd.read_csv(DATI / f"{simbolo}_1Day_2016-01-01_2024-12-31_all.csv", parse_dates=["ora"]).set_index("ora")
    d = taglia(d).reindex(cal)
    return (d["Open"] / d["Close"].shift(1) - 1)


def correlazioni(nome, x, smh_igv, spy_n):
    righe = []
    for a, g in x.groupby(x.index.year):
        righe.append({"variante": nome, "anno": int(a), "corr_SMH_meno_IGV": float(g.corr(smh_igv.reindex(g.index))),
                      "corr_SPY_notte": float(g.corr(spy_n.reindex(g.index))), "giorni": len(g)})
    return righe


def con_leva(df, L, debito):
    x = L * df["netto"]
    if debito:
        x = x - DEBITO * df["gc"] * 0.5 * L
    return x


def controllo_conto(x):
    eq = np.cumprod(1 + x.to_numpy())
    return {"min_giornaliero": float(x.min()), "max_giornaliero": float(x.max()), "equity_min": float(eq.min()),
            "mai_sotto_zero": bool(eq.min() > 0 and x.min() > -1)}


def valuta(x, spy_cc, spy_notte, c):
    e = esame(x, spy_cc.reindex(x.index), contanti=c)
    e["beta_spy_giorno"] = p6.regressione(x, spy_cc); e["beta_spy_notte"] = p6.regressione(x, spy_notte)
    e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
    e["peggiori_5_anni"] = sorted(per_anno(x)[0].items(), key=lambda t: t[1])[:5]
    e["dal_2020"] = misure(x[x.index.year >= 2020])
    e["passa_tutto"] = bool(e["esame"]["passa_esame_e_confronto"] and e["beta_ok"])
    e["conto"] = controllo_conto(x)
    return e


def registra(variante, parametri, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 117,
                       "variante": variante, "parametri": parametri, "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh,
                       "annuo_sul_conto": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    spy_notte = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    c = contanti_giornalieri(cal); controlla_serie(c)
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    c2, c3 = codici(list(notte.columns)); c6 = codici_a_caso(c2)
    beta = beta_notte(notte, spy_notte)
    smh_igv = etf_notte("SMH", cal) - etf_notte("IGV", cal); spy_n = spy_notte.reindex(cal)
    cfg = {"V1": (None, None), "V2": (c2, None), "V3": (c3, None), "V4": (c2, beta), "V5": (None, beta), "V6": (c6, None)}
    ris, corr, serie = {}, [], {}
    for nome in VARIANTI:
        par = json.dumps({"W": W, "quota": QUOTA, "settore": ["nessuno", "sic2", "sic3", "sic2", "nessuno", "sic2 a caso"][int(nome[1]) - 1],
                          "beta": cfg[nome][1] is not None, "costi": "C_posizioni prova 13", "limiti_peso_corto": [0.25, 1.0]})
        try:
            df, saltati = serie_variante(nome, tassi, notte, elig, scambi, sg, *cfg[nome])
            for k in ("lordo", "netto", "tasse"):
                controlla_serie(df[k], prova=117)
            df.to_csv(RIS / f"serie_{nome}.csv", index_label="giorno"); serie[nome] = df
            r = {"saltati": saltati, "K_medio": float(df["K"].mean()), "K_min": float(df["K"].min()), "quota_top100_posizioni": float(df["quota_top100"].mean()),
                 "giorni_con_meno_di_40_posizioni": int((df["n_pos"] < 40).sum()), "peso_corto_medio": float(df["peso_corto"].mean()),
                 "giorni_fallback_beta": int(df["fallback"].sum()), "min_rend_giornaliero": float(df["netto"].min()), "max_rend_giornaliero": float(df["netto"].max()),
                 "somma_pesi_media": float((0.5 + df["peso_corto"]).mean()), "somma_pesi_max": float((0.5 + df["peso_corto"]).max())}
            for L in LEVE:
                for debito in (False, True):
                    if debito and L == 1.0:
                        continue
                    x = con_leva(df, L, debito)
                    r[f"L{L}{'_debito' if debito else ''}"] = valuta(x, spy_cc, spy_notte, c.reindex(x.index))
            x1 = df["netto"]
            r["senza_costi"] = valuta(df["lordo"], spy_cc, spy_notte, c.reindex(df.index))
            r["spy_stessi_giorni"] = misure(spy_cc.reindex(x1.index))
            corr += correlazioni(nome, x1, smh_igv, spy_n)
            ris[nome] = r
            e = r["L1.0"]; m = e["misure"]; ann = misure(x1)["annuo_composto"]
            registra(nome, par, m["giorni"], round(m["sharpe"], 3), round(ann, 4),
                     "PASSA" if e["passa_tutto"] else "NON PASSA: " + "; ".join(e["esame"]["motivi"] + ([] if e["beta_ok"] else ["beta fuori da ±0,3"])
                                                                                  + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])
                                                                                  + ([] if e["confronto_spy"]["probabilita_di_battere_lo_spy"] >= 0.8 else ["probabilità di battere lo SPY sotto 0,80"])),
                     f"K medio {r['K_medio']:.1f}; saltati {saltati}")
        except Exception as ex:
            traceback.print_exc()
            registra(nome, par, 0, "", "", "FALLITA: " + repr(ex))
    # V1 contro la serie salvata della prova 13
    v13 = pd.read_csv(p13.RIS / "serie_1.csv", index_col="giorno", parse_dates=True)["netto"]
    d = (serie["V1"]["netto"].reindex(v13.index) - v13).abs()
    ris["controllo_V1_contro_13"] = {"scarto_massimo": float(d.max()), "giorni_13": len(v13), "giorni_V1": len(serie["V1"]),
                                     "giorni_solo_in_uno": int(len(set(v13.index) ^ set(serie["V1"].index)))}
    pd.DataFrame(corr).to_csv(RIS / "correlazioni_per_anno.csv", index=False)
    # copertura SIC per mese (sull'universo eleggibile del giorno del segnale)
    for nome, a in (("V2", c2),):
        df = serie[nome]
        cop = pd.DataFrame({"titoli_eleggibili": df["n_ok"], "senza_codice": df["senza_codice"], "K": df["K"], "n_pos": df["n_pos"]})
        cop["meno_di_40"] = (cop["n_pos"] < 40).astype(int)
        cop = cop.groupby(cop.index.to_period("M")).agg(titoli_eleggibili=("titoli_eleggibili", "mean"), senza_codice=("senza_codice", "mean"),
                                                         K_medio=("K", "mean"), giorni=("K", "size"), giorni_meno_di_40_posizioni=("meno_di_40", "sum"))
        cop["quota_senza_codice"] = cop["senza_codice"] / cop["titoli_eleggibili"]
        cop.to_csv(RIS / "copertura_sic_per_mese.csv", index_label="mese")
    ris["copertura"] = {"titoli_con_codice_2cifre": int((c2 >= 0).sum()), "titoli": len(c2),
                        "quota_titoli_mese_senza_codice_media": float(cop["quota_senza_codice"].mean())}
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    print(json.dumps(ris["controllo_V1_contro_13"]))
    for n in VARIANTI:
        if n in ris:
            e = ris[n]["L1.0"]; m = e["misure"]
            print(f"{n} | g {m['giorni']} | Sh.contanti {m['sharpe']:.2f} | t {e['in_vigore']['t_robusto']:.2f} | anni neg {e['esame']['anni_non_positivi']} | "
                  f"ann.conto {misure(serie[n]['netto'])['annuo_composto']*100:.1f}% | {'PASSA' if e['passa_tutto'] else 'NO'}")


if __name__ == "__main__":
    main()
