"""Prova 228 (SV): ogni lunedi' la strategia in corso con il rendimento composto piu' alto nelle N settimane finite prima.
Regole: research/programma7/DUECENTOVENTOTTESIMA.md (commit e9b14bb). Solo il periodo di sviluppo (fino al 31 dicembre 2024)."""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentoventottesima"
ID = "duecentoventottesima"
SEME = 228
GIRI = 200
SPESA = 0.0028
NOMI = ("F5", "G1", "G11", "G1N")                      # l'ordine e' anche lo spareggio
FILE = {"F5": "research/programma6/risultati_ventiquattresima/settimane_F5.csv.gz",
        "G1": "research/programma7/risultati_prima/settimane_G1.csv.gz",
        "G11": "research/programma7/risultati_tredicesima/settimane_G11.csv.gz",
        "G1N": "research/programma7/risultati_ventiseiesima/settimane_G1N.csv.gz"}
VARIANTI = {"A": 4, "B": 13, "C": 26}


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def carica(vault) -> pd.DataFrame:
    ultimo = vault.GIORNO_FINE - 6                      # ultimo lunedi' possibile con la settimana finita entro il 31 dicembre 2024
    s = {}
    for n in NOMI:
        z = pd.read_csv(RADICE / FILE[n], index_col=0)
        z = z[z.index <= ultimo]                        # le righe dopo non si guardano
        assert ((z.index.to_numpy() + 3) % 7 == 0).all(), f"{n}: non allineata al lunedi'"
        s[n] = z["netto"].astype(float)
    df = pd.DataFrame(s)
    df = df.dropna()                                    # settimane in comune a tutte e quattro
    assert (np.diff(df.index.to_numpy()) == 7).all()
    return df


def scegli(R: np.ndarray, N: int) -> np.ndarray:
    """Indice della strategia tenuta in ogni settimana: F5 per le prime N, poi il composto piu' alto delle N settimane prima."""
    n = len(R)
    c = np.zeros(n, dtype=int)
    for k in range(N, n):
        comp = np.prod(1 + R[k - N:k], axis=0) - 1
        c[k] = int(np.argmax(comp))                     # a parita' vince il primo: F5, G1, G11, G1N
    return c


def rendimento(R: np.ndarray, c: np.ndarray, spesa: float) -> tuple:
    r = R[np.arange(len(R)), c].copy()
    cambi = np.flatnonzero(c[1:] != c[:-1]) + 1
    r[cambi] -= spesa
    return r, len(cambi)


def sharpe(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(52))


def discesa(x) -> float:
    eq = np.cumprod(1 + np.asarray(x, float))
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def caso_a(R, N, p, rng, spesa):
    """Lettura (a): dalla settimana N in poi, ogni lunedi' con probabilita' p si passa a una delle altre tre a caso."""
    n = len(R)
    c = np.zeros(n, dtype=int)
    for k in range(N, n):
        c[k] = c[k - 1]
        if rng.random() < p:
            c[k] = rng.choice([i for i in range(4) if i != c[k - 1]])
    return rendimento(R, c, spesa)[0]


def caso_b(R, N, cambi, rng, spesa):
    """Controllo (b): lo stesso numero di cambi, in settimane a caso fra la N e l'ultima, ognuno verso una delle altre tre."""
    n = len(R)
    c = np.zeros(n, dtype=int)
    quando = set(rng.choice(np.arange(N, n), size=cambi, replace=False).tolist()) if cambi else set()
    for k in range(N, n):
        c[k] = c[k - 1]
        if k in quando:
            c[k] = rng.choice([i for i in range(4) if i != c[k - 1]])
    return rendimento(R, c, spesa)[0]


def main(log=print):
    sys.path.insert(0, str(RADICE))
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove, vault
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    df = carica(vault)
    R = df[list(NOMI)].to_numpy()
    idx = df.index
    n = len(df)
    anni = pd.to_datetime(idx.to_numpy() * 86400, unit="s").year

    def per_anno_c(x):
        return {int(a): float(v) for a, v in ((1 + pd.Series(np.asarray(x), index=idx)).groupby(anni).prod() - 1).items()}

    def neg_anni(x):
        return int(sum(v < 0 for v in ast.per_anno(pd.Series(np.asarray(x), index=idx)).values()))

    def neg_anni_c(x):
        return int(sum(v < 0 for v in per_anno_c(x).values()))

    log(f"settimane in comune: {n} (lunedi' {idx[0]}..{idx[-1]}; ultimo consentito {vault.GIORNO_FINE - 6})")
    f5 = R[:, 0]
    fisse = R.mean(axis=1)
    base = {"F5": f5, "quote_fisse": fisse}
    misure_base = {k: {"sharpe": sharpe(v), "annuo": float(v.mean() * 52), "composto": float(np.prod(1 + v) - 1), "discesa": discesa(v),
                       "anni_negativi": neg_anni(v), "anni_negativi_composto": neg_anni_c(v), "per_anno_composto": per_anno_c(v)}
                   for k, v in base.items()}
    corr = pd.DataFrame(R, columns=NOMI).corr()

    ser, res, caso = {}, {}, {}
    for v, N in VARIANTI.items():
        c = scegli(R, N)
        for tag, sp in (("", SPESA), ("_spese_meta", SPESA / 2), ("_spese_doppie", SPESA * 2)):
            idv = v + tag
            par = {"N": N, "spesa_cambio": sp, "settimane": n, "esposizione": "200% (serie fisse)", "tie": "F5,G1,G11,G1N"}
            try:
                r, cambi = rendimento(R, c, sp)
                x = pd.Series(r, index=idx)
                vault.controlla_serie(x, "settimane")
                m = {"sharpe": sharpe(r), "annuo": float(r.mean() * 52), "composto": float(np.prod(1 + r) - 1), "discesa": discesa(r),
                     "anni_negativi": neg_anni(r), "cambi": cambi, "spese_punti_anno": float(cambi * sp * 52 / n * 100)}
                if tag == "":
                    ser[v] = x
                    res[v] = {**m, "N": N, "anni_negativi_composto": neg_anni_c(r), "per_anno_composto": per_anno_c(r),
                              "quota_settimane": {NOMI[i]: float((c == i).mean()) for i in range(4)}}
                    # quante volte la migliore delle N settimane prima e' anche la migliore della settimana dopo
                    ok = tot = 0
                    for k in range(N, n):
                        comp = np.prod(1 + R[k - N:k], axis=0) - 1
                        ok += int(np.argmax(comp) == np.argmax(R[k]))
                        tot += 1
                    res[v]["migliore_prima_e_dopo"] = {"volte": ok, "su": tot, "quota": ok / tot}
                    # contro il caso (lettura a, principale; b, controllo)
                    p = cambi / (n - N)
                    rng = np.random.default_rng(SEME)
                    sa = np.array([sharpe(caso_a(R, N, p, rng, SPESA)) for _ in range(GIRI)])
                    rng = np.random.default_rng(SEME)
                    sb = np.array([sharpe(caso_b(R, N, cambi, rng, SPESA)) for _ in range(GIRI)])
                    caso[v] = {"p_cambio": p, "a": sa, "b": sb}
                    res[v]["caso"] = {"p_cambio": p, "a_p95": float(np.percentile(sa, 95)), "a_mediana": float(np.median(sa)),
                                      "a_percentile_scelta": float((sa < m["sharpe"]).mean() * 100),
                                      "b_p95": float(np.percentile(sb, 95)), "b_percentile_scelta": float((sb < m["sharpe"]).mean() * 100)}
                else:
                    res[v][tag[1:]] = m
                prove.registra(ID, idv, par, "settimana", n, m, "calcolata", note=("variante" if tag == "" else "sensibilita' delle spese, non per scegliere"),
                               seme=SEME, commit=cm)
            except Exception as e:  # noqa: BLE001
                prove.registra(ID, idv, par, "settimana", n, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
                log(f"[{idv}] FALLITA {e!r}")
                raise
    for v in VARIANTI:
        ser[v].to_frame("netto").to_csv(RIS / f"settimane_{v}.csv.gz")

    # ---- esame in vigore (mazzo di oggi, solo sviluppo)
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: x[x.index <= vault.GIORNO_FINE - 6] for k, x in serie_m.items()}
    nuove = {f"228 {v}": ser[v] for v in VARIANTI}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    for v in VARIANTI:
        e = ex["candidate"][f"228 {v}"]
        res[v]["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        res[v]["esame"]["regola_di_prima_non_ufficiale"] = e["non_ufficiali"]["regola_fino_al_27_novembre"]
        res[v]["esame"]["gruppo"] = e["gruppo"]
        rr = res[v]
        rr["punti"] = {
            "1_esame": bool(rr["esame"]["esito"] == "PROMETTENTE"),
            "2_sharpe_0.10_sopra_F5_e_quote_fisse": bool(rr["sharpe"] >= misure_base["F5"]["sharpe"] + 0.10 and rr["sharpe"] >= misure_base["quote_fisse"]["sharpe"] + 0.10),
            "3_discesa_non_piu_profonda_di_F5": bool(rr["discesa"] >= misure_base["F5"]["discesa"]),
            "4_anni_negativi_non_piu_di_F5": bool(rr["anni_negativi"] <= misure_base["F5"]["anni_negativi"]),
            "5_sharpe_sopra_p95_del_caso": bool(rr["sharpe"] > rr["caso"]["a_p95"])}
        rr["passa"] = bool(all(rr["punti"].values()))

    # ---- tabella dei confronti e risultati completi
    righe = [{"nome": k, **{c: m[c] for c in ("sharpe", "annuo", "composto", "discesa", "anni_negativi", "anni_negativi_composto")}} for k, m in misure_base.items()]
    for v in VARIANTI:
        rr = res[v]
        righe.append({"nome": v, "sharpe": rr["sharpe"], "annuo": rr["annuo"], "composto": rr["composto"], "discesa": rr["discesa"],
                      "anni_negativi": rr["anni_negativi"], "anni_negativi_composto": rr["anni_negativi_composto"], "cambi": rr["cambi"],
                      "spese_punti_anno": rr["spese_punti_anno"], "probabilita": rr["esame"]["probabilita"], "t_robusto": rr["esame"]["t"],
                      "esito_esame": rr["esame"]["esito"], "caso_p95": rr["caso"]["a_p95"], "percentile_caso": rr["caso"]["a_percentile_scelta"],
                      "percentile_caso_controllo_b": rr["caso"]["b_percentile_scelta"], "passa": rr["passa"]})
    pd.DataFrame(righe).to_csv(RIS / "confronti.csv", index=False)
    (RIS / "risultati.json").write_text(json.dumps({"base": misure_base, "varianti": res, "correlazione": corr.to_dict(), "settimane": n,
                                                    "primo_lunedi": int(idx[0]), "ultimo_lunedi": int(idx[-1])}, indent=1, default=conv))
    for v in VARIANTI:
        np.savetxt(RIS / f"caso_{v}_sharpe.csv", np.column_stack([caso[v]["a"], caso[v]["b"]]), delimiter=",", header="a,b", comments="")
    log("F5 sh {sharpe:.2f} dd {discesa:.3f} neg {anni_negativi} | fisse sh {s2:.2f}".format(**misure_base["F5"], s2=misure_base["quote_fisse"]["sharpe"]))
    for v in VARIANTI:
        rr = res[v]
        log(f"{v}: sh {rr['sharpe']:.2f} dd {rr['discesa']:.3f} neg {rr['anni_negativi']} cambi {rr['cambi']} sp {rr['spese_punti_anno']:.2f}pt/anno "
            f"esame {rr['esame']['esito']} p {rr['esame']['probabilita']:.2f} t {rr['esame']['t']:.2f} perc {rr['caso']['a_percentile_scelta']:.0f} punti {sum(rr['punti'].values())}/5")


if __name__ == "__main__":
    main()
