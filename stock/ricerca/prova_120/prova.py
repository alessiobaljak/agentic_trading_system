"""Prova 120: miscela a leva delle serie con Sharpe sopra lo SPY (regole: REGOLE.md; letture: AMBIGUITA.md e RISULTATI.md in fondo).
Legge solo file già salvati. Nessuno scarico. Scrive solo in stock/ricerca/prova_120/. Seme 120.
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_120.prova"""
import datetime
import hashlib
import json
import subprocess
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001.esame import misure
from stock.ricerca.prova_118 import prova as P118
from stock.ricerca.prova_120 import serie as S
from stock.ricerca.prova_120.motore import Pannello, misure_veloci, GIORNI
from stock.ricerca.vault import controlla_serie, taglia

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
R = S.R
SEME = 120
PROVE_VARIANTI = {   # nome: (pesi, con la 13, leva)
    "V1": ("inv", True, "vol"), "V2": ("inv", False, "vol"), "V3": ("uguali", True, "vol"),
    "V4": ("uguali", False, "vol"), "V5": ("inv", True, "fissa"), "V6": ("inv", False, "fissa")}
M_ESTRAZ = 1000


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=R).stdout.strip()
    except Exception:
        return ""


def registra(variante, parametri, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    p = json.dumps(parametri, sort_keys=True, default=str)
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 120, "variante": variante,
                       "parametri": p, "impronta": hashlib.sha256(p.encode()).hexdigest()[:12], "scala_di_tempo": "giorno di borsa", "commit": commit(),
                       "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_sul_conto": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


# ------------------------------------------------------------------------------------------------ pannelli
def calendario(fino):
    spy_all = S.spy_pieno(pd.bdate_range("2016-11-28", fino))
    # giorni di borsa = giorni con un rendimento dello SPY
    return spy_all.dropna().index


def pannello(nomi, fino, piena):
    """Pannello delle serie `nomi` (numeri della S20) da 28/11/2016 a `fino`; piena=True usa anche il 2025-2026 salvato."""
    cal = calendario(fino)
    raw = {n: (S.serie_piena(n) if piena else S.serie_2016_2024(n)) for n in nomi}
    idx = cal
    for s in raw.values():
        idx = idx.union(s.index)
    idx = idx.union(pd.bdate_range("2015-01-01", fino))
    c = S.contanti_pieni(idx[idx <= pd.Timestamp(fino)])
    spy_h = pd.concat([pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"].astype(float).pct_change().pipe(taglia),
                       pd.read_csv(DATI / "p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).pct_change().pipe(lambda z: z[z.index > S.FINE_SVIL])])
    spy_h = spy_h[spy_h.index <= pd.Timestamp(fino)]
    ser = {}
    for n in nomi:
        pos = S.posizioni(n, cal, c, raw[n]) if n in (96, 116) else None
        ser[n] = {"raw": raw[n], "tipo": S.S20[n][2], "pos": pos}
    P = Pannello(ser, cal, c, spy_h, lambda n, s, cal_, c_, t, pos: S.componenti(n, s, cal_, c_, t, pos))
    return P, spy_h


def valuta_serie(x, c, spy):
    return P118.valuta(x, c, spy)


# ------------------------------------------------------------------------------------------------ pool delle 98 serie (elenco a caso)
def pool_serie():
    el = pd.read_csv(R / "prova_119/elenco.csv", dtype=str)
    out, scartate, cache = {}, [], {}
    for _, r in el.iterrows():
        nome = r["prova"]; f = r["file"]
        if f.startswith("RIFARE"):
            scartate.append((nome, "serie non salvata (89)")); continue
        try:
            key = nome.lstrip("0") or nome
            n_int = int(nome) if nome.isdigit() else None
            if n_int in S.S20:
                s = S.serie_2016_2024(n_int); tipo = S.S20[n_int][2]
            else:
                if f not in cache:
                    cache[f] = taglia(pd.read_csv(R / f, index_col=0, parse_dates=True))
                d = cache[f]; d = d[d.index >= "2016-01-01"]; tipo = r["tipo"]
                col = r["colonna"]
                if col in d.columns and not str(r["stato"]).startswith("da risolvere"):
                    s = pd.to_numeric(d[col], errors="coerce").dropna()
                else:
                    best, s = -9, None
                    for cc in [k for k in d.columns if str(k).startswith(col)]:
                        x = pd.to_numeric(d[cc], errors="coerce").dropna()
                        if len(x) < 100:
                            continue
                        c = S.contanti_pieni(x.index); e = x if tipo == "E" else x - c
                        sh = e.mean() / e.std(ddof=1) if e.std(ddof=1) > 0 else -9
                        if sh > best:
                            best, s = sh, x
                    if s is None:
                        raise ValueError("colonna non trovata")
            s = s[~s.index.duplicated()]
            if len(s) < 500:
                scartate.append((nome, f"{len(s)} giorni (sotto 500)")); continue
            if tipo == "E" and n_int == 88:
                tipo = "88"
            out[nome] = {"raw": s, "tipo": "88" if (n_int == 88) else tipo, "pos": None}
        except Exception as ex:
            scartate.append((nome, repr(ex)[:80]))
    return out, scartate


# ------------------------------------------------------------------------------------------------ principale
def main():
    out = {}
    # ---------------- 2016-2024
    nomi20 = list(S.S20)
    P, spy_h = pannello(nomi20, "2024-12-31", piena=False)
    c = P.c; cal = P.cal; spy = spy_h.reindex(cal)
    controlla_serie(pd.Series(0.0, index=cal), prova=120)
    j13 = P.nomi.index(13)
    senza13 = [j for j in range(len(P.nomi)) if j != j13]
    righe, serie_out, dettagli = [], {}, {}
    # pesi
    Winv, Winv_s = P.pesi("inv"), None
    cap_inv = (P.cap_scatti, P.cap_mesi)
    Winv_s = P.pesi("inv", sel=senza13); cap_inv_s = (P.cap_scatti, P.cap_mesi - cap_inv[1])
    Weq, Weq_s = P.pesi("uguali"), P.pesi("uguali", sel=senza13)
    # il numero di serie in miscela al primo e all'ultimo ribilancio
    out["membri_primo_ribilancio"] = int(P.membro[0].sum()); out["membri_ultimo_ribilancio"] = int(P.membro[-1].sum())
    out["tetto_scatti_V1_ribilanci"] = int(cap_inv[0]); out["tetto_serie_mese_V1"] = int(cap_inv[1])
    out["ribilanci"] = int(len(P.reb))
    VAR = {"V1": (Winv, "vol"), "V2": (Winv_s, "vol"), "V3": (Weq, "vol"), "V4": (Weq_s, "vol"), "V5": (Winv, "fissa"), "V6": (Winv_s, "fissa")}
    ris = {}
    for nome, (W, leva) in VAR.items():
        par = {"pesi": PROVE_VARIANTI[nome][0], "con_13": PROVE_VARIANTI[nome][1], "leva": leva, "tetto": 0.25, "storia_min": 126, "finestra_vol": 252, "debito": 0.0675, "cambio_leva": 0.0002}
        try:
            r = P.simula(W, leva)
            x = pd.Series(r["x"], index=cal)
            controlla_serie(x, prova=120)
            v = valuta_serie(x, c, spy)
            v["leva_media"] = float(r["L"].mean()); v["leva_max"] = float(r["L"].max()); v["giorni_tagliati"] = r["tagliati"]
            v["costo_medio_annuo"] = float((r["debito"] + r["cambio"]).mean() * GIORNI)
            v["debito_medio_annuo"] = float(r["debito"].mean() * GIORNI)
            v["volatilita"] = float(misure(x - c)["volatilita"])
            v["giorni_L_zero"] = int((r["L"] < 1e-9).sum()); v["giorni_L_due"] = int((r["L"] > 2 - 1e-9).sum())
            v["sconto_M6"] = float(v["prob_spy"] ** 6); v["sconto_M336"] = float(v["prob_spy"] ** 336)
            criterio = v["regola_proprietario"]
            ris[nome] = v
            pd.DataFrame({"x": x, "L": r["L"], "miscela_leva1": r["rb"], "lorda": r["lorda"], "debito": r["debito"]}).to_csv(RIS / f"serie_{nome}.csv", index_label="giorno")
            esito = ("PASSA l'esame" if v["passa_esame"] else "NON PASSA: " + "; ".join(v["motivi"])) + " | criterio del proprietario: " + ("sì" if criterio else "no")
            registra(nome, par, v["giorni"], round(v["sharpe"], 3), round(v["annuo_conto"], 4), esito,
                     f"t robusto {v['t_robusto']:.2f}; discesa {v['discesa_max']:.3f}; leva media {v['leva_media']:.2f}; prob contro SPY {v['prob_spy']:.2f}")
        except Exception as ex:
            traceback.print_exc()
            registra(nome, par, 0, "", "", "FALLITA: " + repr(ex))
    out["varianti"] = ris
    # ---------------- accanto (non varianti)
    acc = {}
    for nome, W in (("V1_leva1", Winv), ("V2_leva1", Winv_s)):
        r = P.simula(W, "uno"); x = pd.Series(r["x"], index=cal)
        acc[nome] = valuta_serie(x, c, spy); acc[nome]["leva_media"] = 1.0
        x.to_csv(RIS / f"serie_{nome}.csv", header=["x"], index_label="giorno")
    s69 = [j for j in range(len(P.nomi)) if P.nomi[j] != 69]
    W69 = P.pesi("inv", sel=s69); r = P.simula(W69, "vol"); x = pd.Series(r["x"], index=cal)
    acc["V1_senza_69"] = valuta_serie(x, c, spy); acc["V1_senza_69"]["leva_media"] = float(r["L"].mean())
    x.to_csv(RIS / "serie_V1_senza_69.csv", header=["x"], index_label="giorno")
    # sette promosse a leva 2 (118, A) per confronto: usa il codice della 118 com'è
    S18, cal18, c18, spy18, conto, lunga, lorda, cassa, inside = P118.carica()
    B2 = P118.base2(cal18, c18, conto, lunga, lorda, cassa, inside, S18)
    df18, _, _ = P118.percorso(B2, "A")
    acc["118_sette_leva2"] = valuta_serie(df18["x"], c18, spy18); acc["118_sette_leva2"]["leva_media"] = float(df18["L"].mean())
    for k, v in acc.items():
        registra("accanto_" + k, {"accanto": k}, v["giorni"], round(v["sharpe"], 3), round(v["annuo_conto"], 4), "accanto (non è una variante, non entra nell'esame)",
                 f"t robusto {v['t_robusto']:.2f}; discesa {v['discesa_max']:.3f}")
    out["accanto"] = acc
    # SPY stesso periodo
    sp = spy.dropna(); cm = P118.conto_misure(sp)
    out["spy"] = {"annuo": cm["annuo_conto"], "discesa": cm["discesa_max"], "sharpe": misure(sp - c.reindex(sp.index))["sharpe"], "mille": cm["mille"]}
    # ---------------- controllo a pesi a caso
    rng = np.random.default_rng(SEME)
    cv = c.to_numpy(float); N = len(P.nomi)
    DIR = [rng.dirichlet(np.ones(N)) for _ in range(M_ESTRAZ)]
    caso_righe = []
    for nome in ("V1", "V2", "V3", "V4"):
        sel = None if PROVE_VARIANTI[nome][1] else senza13
        sh_l, an_l = [], []
        for w in DIR:
            ww = w.copy()
            if sel is not None:
                m = np.zeros(N); m[sel] = 1; ww = w * m
            W = P.pesi("caso", sel=sel, caso=ww)
            r = P.simula(W, "vol"); a, b = misure_veloci(r["x"], cv); sh_l.append(a); an_l.append(b)
        sh_l, an_l = np.array(sh_l), np.array(an_l)
        v = ris[nome]
        caso_righe.append({"variante": nome, "sharpe_vera": round(v["sharpe"], 3), "percentile_sharpe": round(float((sh_l <= v["sharpe"]).mean()), 3), "annuo_vero": round(v["annuo_conto"], 4),
                           "percentile_annuo": round(float((an_l <= v["annuo_conto"]).mean()), 3), "sharpe_p5_p50_p95": [round(float(np.percentile(sh_l, q)), 3) for q in (5, 50, 95)],
                           "annuo_p5_p50_p95": [round(float(np.percentile(an_l, q)), 4) for q in (5, 50, 95)], "sopra_95_su_entrambi": bool((sh_l <= v["sharpe"]).mean() >= 0.95 and (an_l <= v["annuo_conto"]).mean() >= 0.95)})
    pd.DataFrame(caso_righe).to_csv(RIS / "controllo_pesi_a_caso.csv", index=False)
    out["pesi_a_caso"] = caso_righe
    # ---------------- controllo a elenco a caso (98 serie)
    pool, scartate = pool_serie()
    idx_all = P.cal
    ser_pool = {k: v for k, v in pool.items()}
    def comp_pool(n, s, cal_, c_, t, pos):
        k = S.componenti(n if isinstance(n, int) else -1, s, cal_, c_, t, pos)
        return k
    ser_p = {}
    for k, v in ser_pool.items():
        n_int = int(k) if k.isdigit() else None
        pos = S.posizioni(n_int, cal, c, v["raw"]) if n_int in (96, 116) else None
        ser_p[k] = {"raw": v["raw"], "tipo": v["tipo"], "pos": pos}
    PP = Pannello(ser_p, cal, c, spy_h, lambda n, s, cal_, c_, t, pos: S.componenti(116 if n == "116" else (96 if n == "96" else -1), s, cal_, c_, t, pos))
    rng2 = np.random.default_rng(SEME + 1)
    Np = len(PP.nomi)
    sh_e, an_e = [], []
    for _ in range(M_ESTRAZ):
        sel = rng2.choice(Np, 20, replace=False)
        W = PP.pesi("inv", sel=sel)
        r = PP.simula(W, "vol"); a, b = misure_veloci(r["x"], cv); sh_e.append(a); an_e.append(b)
    sh_e, an_e = np.array(sh_e), np.array(an_e)
    v = ris["V1"]
    el = {"serie_in_pool": Np, "scartate": scartate, "sharpe_V1": round(v["sharpe"], 3), "percentile_sharpe": round(float((sh_e <= v["sharpe"]).mean()), 3),
          "annuo_V1": round(v["annuo_conto"], 4), "percentile_annuo": round(float((an_e <= v["annuo_conto"]).mean()), 3),
          "sharpe_p5_p50_p95": [round(float(np.percentile(sh_e, q)), 3) for q in (5, 50, 95)], "annuo_p5_p50_p95": [round(float(np.percentile(an_e, q)), 4) for q in (5, 50, 95)]}
    pd.DataFrame([{k: (json.dumps(x, default=str) if isinstance(x, (list, tuple)) else x) for k, x in el.items()}]).to_csv(RIS / "controllo_elenco_a_caso.csv", index=False)
    out["elenco_a_caso"] = el
    # ---------------- riportato 2025-2026 (senza 60 e 62), stesso codice, nessuna scelta nuova
    nomi26 = [n for n in S.S20 if n not in S.SENZA_2026]
    P2, spy_h2 = pannello(nomi26, "2026-12-11", piena=True)
    c2, cal2 = P2.c, P2.cal; spy2 = spy_h2.reindex(cal2)
    j13b = P2.nomi.index(13); s13b = [j for j in range(len(P2.nomi)) if j != j13b]
    W2 = {"inv": P2.pesi("inv"), "inv_s": P2.pesi("inv", sel=s13b), "eq": P2.pesi("uguali"), "eq_s": P2.pesi("uguali", sel=s13b)}
    V26 = {"V1": (W2["inv"], "vol"), "V2": (W2["inv_s"], "vol"), "V3": (W2["eq"], "vol"), "V4": (W2["eq_s"], "vol"), "V5": (W2["inv"], "fissa"), "V6": (W2["inv_s"], "fissa")}
    sel26 = (cal2 >= S.INI_RIP)
    rip = []
    sp = spy2[sel26].dropna(); cs = c2[sel26].reindex(sp.index); cmr = P118.conto_misure(sp)
    ap = {y: float((1 + sp[sp.index.year == y]).prod() - 1) for y in (2025, 2026)}
    rip.append({"riga": "SPY stessi giorni", "giorni": len(sp), "sharpe_oltre_contanti": round(misure(sp - cs)["sharpe"], 3), "annuo_sul_conto": round(cmr["annuo_conto"], 4), "discesa": round(cmr["discesa_max"], 4),
                "anno_2025": round(ap[2025], 4), "anno_2026": round(ap[2026], 4), "giorno_peggiore": round(sp.min(), 4)})
    for nome, (W, leva) in V26.items():
        r = P2.simula(W, leva); x = pd.Series(r["x"], index=cal2)[sel26]
        vv = P118.valuta(x, c2, spy2); a = vv["per_anno_conto"]
        rip.append({"riga": nome, "giorni": vv["giorni"], "sharpe_oltre_contanti": round(vv["sharpe"], 3), "annuo_sul_conto": round(vv["annuo_conto"], 4), "discesa": round(vv["discesa_max"], 4),
                    "anno_2025": round(a.get(2025, float("nan")), 4), "anno_2026": round(a.get(2026, float("nan")), 4), "giorno_peggiore": round(vv["giorno_peggiore"], 4),
                    "leva_media": round(float(r["L"][sel26.nonzero()[0]].mean()), 3)})
        pd.DataFrame({"x": x, "L": r["L"][sel26.nonzero()[0]]}).to_csv(RIS / f"serie_riportato_{nome}.csv", index_label="giorno")
    pd.DataFrame(rip).to_csv(QUI / "riportato_2025_2026.csv", index=False)
    out["riportato"] = rip
    out["membri_2026_ultimo_ribilancio"] = [P2.nomi[j] for j in np.flatnonzero(P2.membro[-1])]
    out["fuori_dicembre_2026"] = [P2.nomi[j] for j in range(len(P2.nomi)) if not P2.membro[-1][j]]
    # ---------------- riepilogo
    righe = []
    for k, v in {**ris, **{"accanto_" + a: b for a, b in acc.items()}}.items():
        righe.append({"variante": k, "giorni": v["giorni"], "sharpe": round(v["sharpe"], 3), "t_robusto": round(v["t_robusto"], 2), "anni_non_positivi": v["anni_non_positivi_oltre_contanti"],
                      "annuo_conto": round(v["annuo_conto"], 4), "discesa": round(v["discesa_max"], 4), "spy_annuo": round(v["spy_annuo"], 4), "spy_discesa": round(v["spy_discesa"], 4),
                      "prob_spy": round(v["prob_spy"], 2), "passa_esame": v["passa_esame"], "criterio_proprietario": v["regola_proprietario"], "mille_euro": round(v["mille"], 0),
                      "leva_media": round(v.get("leva_media", 1), 3), "leva_max": round(v.get("leva_max", 1), 3), "giorni_tagliati": v.get("giorni_tagliati", 0),
                      "costo_medio_annuo": round(v.get("costo_medio_annuo", 0), 4), "giorno_peggiore": round(v["giorno_peggiore"], 4), "eq_min": round(v["eq_min"], 3)})
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    json.dump(out, open(RIS / "risultati.json", "w"), indent=1, default=str)
    d = pd.DataFrame(righe)[["variante", "giorni", "sharpe", "t_robusto", "annuo_conto", "discesa", "passa_esame", "criterio_proprietario"]]
    print(d.to_string(index=False))
    print("SPY", {k: round(v, 3) for k, v in out["spy"].items()})


if __name__ == "__main__":
    main()
