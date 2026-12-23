"""Prova 297 (DUECENTONOVANTASETTESIMA.md, regole 1c4bb20; scelte sui punti ambigui in verifica_duecentonovantasettesima.md): la tendenza e il
tetto del 50% aiutano anche sulle regole vicine a F5? Le 32 regole del lunedì della 296 con T1_s (278) e tetto 50% (282 B), contro le stesse
senza (rilette dalla 296); più la media a 10, 15, 25, 30 e 40 giorni sulla sola regola usata. Controllo di robustezza: nessuna regola si adotta.
Motore, pesi delle regole e misure importati dalla 296, 282 e 275, non modificati. Solo il periodo di sviluppo.

Uso (dalla radice del repo), nell'ordine:
    python3 -m research.programma7.duecentonovantasettesima cancello
    python3 -m research.programma7.duecentonovantasettesima parte 1      # e 2, 3, anche insieme
    python3 -m research.programma7.duecentonovantasettesima riassumi
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7.duecentosettantacinquesima import pesi_sm
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantasettesima"
ID = "duecentonovantasettesima"
SEME = 0
SCALA = "settimanale con candele a 1 ora"
TETTO = 0.50
MEDIE = (10, 15, 25, 30, 40)
NPARTI = 3


def lavori() -> list:
    """(nome, finestra, banda, pesi, giorni della media)."""
    out = [(d296.nome("lunedi", f, b, p) + "_T20", f, b, p, 20) for f in d296.FINESTRE for b in d296.BANDE for p in d296.PESI]
    f, b, p = d296.USATA
    return out + [(d296.nome("lunedi", f, b, p) + f"_T{n}", f, b, p, n) for n in MEDIE]


def parametri(f, b, p, n) -> dict:
    return d296.parametri("lunedi", f, b, p) | {"tendenza": f"T1_s con la media a {n} giorni", "tetto_per_moneta": TETTO, "min_lato": d275.MIN_LATO}


def tendenza(pan, idx, n: int) -> np.ndarray:
    """T1 della 278 con la media a n giorni: segno di C[i-1] - media(C[i-n..i-1]); non calcolabile = 0 (d'accordo)."""
    C = np.asarray(pan["close"], float)
    M = pd.DataFrame(C).rolling(n, min_periods=n).mean().to_numpy()
    idx = np.asarray(idx)
    out = np.full((len(idx), C.shape[1]), np.nan)
    ok = idx - 1 >= 0
    out[ok] = C[idx[ok] - 1] - M[idx[ok] - 1]
    return np.nan_to_num(np.sign(out), nan=0.0).astype(np.int8)


def pesi_con(cx, f, b, p, n):
    """Pesi della regola, filtro T1_s (con pesi uguali il lato si ridivide in parti uguali), poi tetto. Restituisce (W, spento5, contanti)."""
    W = d296.pesi_di(cx, "lunedi", f, b, p)
    sig = np.ones_like(cx["sig_s"]) if p == "uguali" else cx["sig_s"]
    WT, st = pesi_sm(W, sig, tendenza(cx["pan"], cx["lun"], n), "s")
    Wc, cont = d282.tetto(WT, TETTO)
    assert np.abs(Wc * d275.MM).max() <= TETTO + 1e-9
    return Wc, st["spento5"], cont


def corsa(cx, f, b, p, n):
    W, spento, cont = pesi_con(cx, f, b, p, n)
    s, m, rg = d296.corsa(cx, "lunedi", W)
    r0 = cx["r0"]
    m["lati_spenti_dai_5"] = int(spento[r0:].sum())
    m["lunedi_con_contanti_per_il_tetto"] = int((cont[r0:].sum(axis=1) > 1e-9).sum())
    m["contanti_medi_somma_lati"] = float(cont[r0:].sum(axis=1).mean())
    return s, m, rg, W


def cancello() -> int:
    RIS.mkdir(parents=True, exist_ok=True)
    cm = d275.commit()
    cx = d296.contesto()
    t20 = d278.tendenze278(cx["pan"], cx["lun"])["T1"]
    assert np.array_equal(t20, tendenza(cx["pan"], cx["lun"], 20))
    f, b, p = d296.USATA
    s, m, rg, W = corsa(cx, f, b, p, 20)
    W282 = d282.tetto(pesi_sm(cx["W5"], cx["sig_s"], t20, "s")[0], TETTO)[0]
    o = d282.simula_m(d282.periodi(cx, W282), "ora")
    salvati = json.loads((d282.RIS / "tabella.json").read_text())["riferimenti_orario"]["B_ora"]
    minuto = pd.read_csv(d282.RIS / "giorni_F5T_B.csv.gz")
    assert (minuto["giorno"].to_numpy() == cx["giorni"]).all()
    cf = minuto["capitale_fine_giorno"].to_numpy()
    stop = [[int(e["giorno"]), int(e["ora"])] for e in s["eventi"]]
    c = {"pesi_identici_a_282B": bool(np.array_equal(W, W282)),
         "differenza_massima_contro_motore_orario_282": float(np.abs(s["E"] / o["E"] - 1).max()),
         "composto_mio": m["rendimento_composto"], "composto_B_orario_salvato": salvati["rendimento_composto"],
         "differenza_finale_contro_B_orario_salvato": float(abs((1 + m["rendimento_composto"]) / (1 + salvati["rendimento_composto"]) - 1)),
         "stop_miei": stop, "stop_B_orario_salvato": [x[:2] for x in salvati["stop"]],
         "contro_serie_salvata_al_minuto": {"finale_mio": float(s["E"][-1]), "finale_salvato": float(cf[-1]), "differenza_finale": float(s["E"][-1] / cf[-1] - 1),
                                            "differenza_massima_giornaliera": float(np.abs(s["E"] / cf - 1).max()),
                                            "giorni_con_capitale_diverso": int((np.abs(s["E"] / cf - 1) > 1e-9).sum())},
         "sharpe_365": m["sharpe_365"], "commit": cm}
    c["regge"] = bool(c["pesi_identici_a_282B"] and c["differenza_massima_contro_motore_orario_282"] < 1e-9
                      and c["differenza_finale_contro_B_orario_salvato"] < 1e-3 and c["stop_miei"] == c["stop_B_orario_salvato"])
    (RIS / "cancello.json").write_text(json.dumps(c, indent=1, default=d275.conv))
    prove.registra(ID, "controllo_282B_orario", {"controllo": "regola usata con tendenza e tetto contro la 282 B con lo stop orario", "soglia": 0.001}, SCALA, len(rg), c,
                   "regge" if c["regge"] else "NON regge", note="cancello di partenza, non regola", seme=SEME, commit=cm)
    print(json.dumps(c, default=d275.conv))
    return 0 if c["regge"] else 1


def parte(i: int) -> int:
    assert json.loads((RIS / "cancello.json").read_text())["regge"], "cancello non passato"
    cm = d275.commit()
    cx = d296.contesto()
    mie = lavori()[i - 1::NPARTI]
    res, serie, t0 = {}, {}, time.time()
    for nome, f, b, p, n in mie:
        try:
            s, m, rg, _ = corsa(cx, f, b, p, n)
            res[nome] = m
            serie[nome] = rg
            prove.registra(ID, nome, parametri(f, b, p, n), SCALA, len(rg), m, "calcolata", note="controllo di robustezza, non entra nel conto delle prove", seme=SEME, commit=cm)
        except Exception as e:  # anche fallita si registra
            res[nome] = {"errore": repr(e)}
            prove.registra(ID, nome, parametri(f, b, p, n), SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            print(f"ERRORE {nome}: {e!r}", flush=True)
        (RIS / f"parte_{i}.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    pd.DataFrame(serie, index=pd.Index(cx["giorni"], name="giorno")).to_csv(RIS / f"serie_parte_{i}.csv.gz")
    print(f"parte {i}: {len(serie)}/{len(mie)} in {time.time() - t0:.0f}s", flush=True)
    return 0


def riassumi() -> int:
    res, serie = {}, []
    for i in range(1, NPARTI + 1):
        res.update(json.loads((RIS / f"parte_{i}.json").read_text()))
        serie.append(pd.read_csv(RIS / f"serie_parte_{i}.csv.gz", index_col="giorno"))
    con = pd.concat(serie, axis=1)
    senza = pd.concat([pd.read_csv(d296.RIS / f"serie_parte_{i}.csv.gz", index_col="giorno") for i in range(1, 4)], axis=1)
    assert len(res) == len(lavori()) == 37 and (con.index == senza.index).all()
    base = json.loads((d296.RIS / "parte_1.json").read_text())
    for i in (2, 3):
        base.update(json.loads((d296.RIS / f"parte_{i}.json").read_text()))
    anno = pd.to_datetime(con.index.to_numpy() * 86400, unit="s").year.to_numpy()

    def sh(x):
        return float(x.mean() / x.std(ddof=1) * math.sqrt(365))

    def misure(m, x):
        pa = {int(k): v for k, v in m["per_anno_composto"].items()}
        return {"sharpe": m["sharpe_365"], "composto": m["rendimento_composto"], "discesa": m["discesa_con_chiusure_orarie"], "stop": m["stop_scatti"],
                "monete_comprate": m["monete_comprate_media"], "monete_vendute": m["monete_vendute_media"], "costo_annuo_punti": m["costo_annuo_punti"],
                "sharpe_2021_2022": sh(x[anno <= 2022]), "sharpe_2023_2024": sh(x[anno >= 2023]), **{f"anno_{a}": pa[a] for a in d296.ANNI}}

    righe = []
    for nome, f, b, p, n in lavori():
        chiave = d296.nome("lunedi", f, b, p)
        a, s = misure(res[nome], con[nome].to_numpy()), misure(base[chiave], senza[chiave].to_numpy())
        r = {"regola": chiave, "finestra": f, "banda": b, "pesi": p, "media_giorni": n, "usata": (f, b, p) == d296.USATA}
        r |= {f"con_{k}": v for k, v in a.items()} | {f"senza_{k}": v for k, v in s.items()}
        r |= {f"diff_{k}": a[k] - s[k] for k in ("sharpe", "composto", "discesa", "sharpe_2021_2022", "sharpe_2023_2024")}
        r |= {"alza_sharpe": a["sharpe"] > s["sharpe"], "alza_composto": a["composto"] > s["composto"],
              "alza_tutti_e_due": a["sharpe"] > s["sharpe"] and a["composto"] > s["composto"]}
        r |= {k: res[nome][k] for k in ("lati_spenti_dai_5", "lunedi_con_contanti_per_il_tetto", "contanti_medi_somma_lati")}
        righe.append(r)
    t = pd.DataFrame(righe)
    t.to_csv(RIS / "tabella.csv", index=False)
    g = t[t["media_giorni"] == 20].copy()
    assert len(g) == 32
    g["posizione"] = g["con_sharpe"].rank(ascending=False, method="min")
    u = g[g["usata"]].iloc[0]
    k = int(g["alza_tutti_e_due"].sum())
    md = {x: float(g[f"diff_{x}"].median()) for x in ("sharpe", "composto", "discesa", "sharpe_2021_2022", "sharpe_2023_2024")}
    lettura = "dipende dal picco" if k < 16 else "generale" if (k >= 24 and md["sharpe_2021_2022"] > 0 and md["sharpe_2023_2024"] > 0) else "incerta"
    me = t[t["media_giorni"] != 20]
    battono = int(me["alza_tutti_e_due"].sum())
    out = {"alza_sharpe": int(g["alza_sharpe"].sum()), "alza_composto": int(g["alza_composto"].sum()), "alza_tutti_e_due": k, "mediane_differenza": md,
           "mediane": {x: float(g[x].median()) for x in ("con_sharpe", "senza_sharpe", "con_discesa", "senza_discesa", "con_stop", "senza_stop",
                                                         "con_monete_comprate", "senza_monete_comprate", "con_monete_vendute", "senza_monete_vendute")},
           "discesa_meno_profonda_in": int((g["diff_discesa"] > 0).sum()),
           "candidata": u.to_dict(), "lettura": lettura, "medie_che_battono_senza": battono,
           "lettura_medie": "non dipende dai 20 giorni" if battono >= 4 else "condizione non raggiunta",
           "senza_nella_prima": float(g["senza_sharpe"].max()), "con_primo": g.loc[g["con_sharpe"].idxmax(), "regola"], "con_massimo": float(g["con_sharpe"].max()),
           "con_ogni_anno_positivo": int(sum(all(r[f"con_anno_{a}"] > 0 for a in d296.ANNI) for _, r in g.iterrows())),
           "senza_ogni_anno_positivo": int(sum(all(r[f"senza_anno_{a}"] > 0 for a in d296.ANNI) for _, r in g.iterrows()))}
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    print(f"alza Sharpe {out['alza_sharpe']}, composto {out['alza_composto']}, tutti e due {k} su 32; mediane diff {md}")
    print(f"discesa mediana con {out['mediane']['con_discesa']:.3f} senza {out['mediane']['senza_discesa']:.3f}; candidata posizione {u['posizione']:.0f} sharpe {u['con_sharpe']:.3f}")
    print(me[["media_giorni", "con_sharpe", "con_composto", "con_discesa", "alza_tutti_e_due"]].to_string(index=False))
    print(lettura, "|", out["lettura_medie"], battono)
    return 0


if __name__ == "__main__":
    cosa = sys.argv[1]
    sys.exit(cancello() if cosa == "cancello" else parte(int(sys.argv[2])) if cosa == "parte" else riassumi())
