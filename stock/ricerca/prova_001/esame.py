"""Esame della prova 1 sui giorni di borsa: stesso metodo di research/programma6/asticella.py (t robusto di Newey e West, giorni
efficaci, probabilita' che non sia fortuna = Sharpe corretto di Bailey e Lopez de Prado), adattato a 252 giorni l'anno.
Sconto per il numero di versioni provate: decisione del proprietario del 17 dicembre 2026 («Teniamo lo sconto»). Dal 23 dicembre 2026 (prova 159
in poi) `esame` va chiamato con `sharpe_versioni=` e `n_versioni=`: senza, non sconta e lo scrive (`esame["sconto"]` = None, con un avviso).
Le prove dalla 1 alla 158 lo chiamano senza: dalla 88 alla 116 lo sconto era calcolato a parte, dalla 117 alla 158 mancava (controllo dell'intento
del 23 dicembre 2026, `stock/revisioni/2026-12-23-controllo-intento.md`).
Ritardi: 20 giorni di borsa (= 4 settimane, come RITARDI), controllo a 65 giorni (= 13 settimane)."""
from __future__ import annotations
import math
import warnings
import numpy as np
import pandas as pd
from scipy import stats

GIORNI = 252
RITARDI, RITARDI_CONTROLLO = 20, 65
SOGLIA_PROBABILITA, SOGLIA_T = 0.80, 3.0


def sharpe(x) -> float:
    x = pd.Series(x).dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(GIORNI)) if len(x) > 2 and sd > 0 else 0.0


def varianza_lunga(x, ritardi):
    u = np.asarray(pd.Series(x).dropna(), float)
    u = u - u.mean(); n = len(u)
    s = float(u @ u) / n
    for k in range(1, min(ritardi, n - 1) + 1):
        s += 2.0 * (1.0 - k / (ritardi + 1.0)) * float(u[k:] @ u[:-k]) / n
    return s


def rapporto_robusto(x, ritardi):
    v = np.asarray(pd.Series(x).dropna(), float)
    lunga = varianza_lunga(v, ritardi)
    return float(v.var() / lunga) if lunga > 0 and v.var() > 0 else 1.0


def prob_non_fortuna(sh_annuo, n, asim, curt, soglia_annua=0.0):
    """Come terza.sharpe_corretto con N = 1 (sr0 = soglia, 0 se non c'e' sconto)."""
    sr, sr0 = sh_annuo / math.sqrt(GIORNI), soglia_annua / math.sqrt(GIORNI)
    den = math.sqrt(max(1e-12, 1 - asim * sr + (curt - 1) / 4 * sr * sr))
    return float(stats.norm.cdf((sr - sr0) * math.sqrt(n - 1) / den))


def misure(x: pd.Series) -> dict:
    x = x.dropna(); v = x.to_numpy(float); eq = np.cumprod(1 + v)
    sh = sharpe(x)
    return {"giorni": len(v), "annuo_somma": float(v.mean() * GIORNI), "annuo_composto": float(eq[-1] ** (GIORNI / len(v)) - 1),
            "volatilita": float(v.std(ddof=1) * math.sqrt(GIORNI)), "sharpe": sh,
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "asimmetria": float(pd.Series(v).skew()), "curtosi": float(pd.Series(v).kurt() + 3),
            "giorni_in_guadagno": float((v > 0).mean()), "media_per_notte": float(v.mean())}


def per_anno(x: pd.Series) -> tuple[dict, dict]:
    g = x.dropna().groupby(x.dropna().index.year)
    return ({int(a): float(s.mean() * GIORNI) for a, s in g}, {int(a): float((1 + s).prod() - 1) for a, s in g})


def esame(x: pd.Series, confronto: pd.Series | None = None, contanti: pd.Series | None = None, sharpe_versioni: list | None = None,
          n_versioni: int | None = None) -> dict:
    """x = serie giornaliera netta della variante; confronto = SPY comprato e tenuto sugli stessi giorni.
    contanti = rendimento giornaliero dei contanti (`stock/ricerca/contanti.py`): se c'è, strategia e confronto si giudicano sul
    rendimento OLTRE i contanti (decisione del proprietario del 15 dicembre 2026, obbligatoria dalla prova 69).
    sharpe_versioni = gli Sharpe annui (oltre i contanti) di tutte le versioni provate, questa compresa; n_versioni = quante ne sono state
    provate in tutto, comprese le prove della stessa famiglia (se manca, quante ne sono elencate): lo sconto del proprietario."""
    x = x.dropna()
    if contanti is not None:
        c0 = contanti.reindex(x.index).fillna(0.0)
        x = x - c0
        if confronto is not None:
            confronto = confronto - contanti.reindex(confronto.index).fillna(0.0)
    m = misure(x)
    anni, anni_c = per_anno(x)
    out = {"misure": m, "per_anno": anni, "per_anno_composto": anni_c}
    for nome, rit in (("in_vigore", RITARDI), ("controllo_65_ritardi", RITARDI_CONTROLLO)):
        r = rapporto_robusto(x, rit); n_eff = max(3, int(round(len(x) * r)))
        t = m["sharpe"] * math.sqrt(n_eff / GIORNI)
        p = prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"])
        out[nome] = {"ritardi": rit, "rapporto": r, "giorni_efficaci": n_eff, "t_robusto": t, "probabilita": p,
                     "t_semplice": m["sharpe"] * math.sqrt(len(x) / GIORNI)}
    iv = out["in_vigore"]
    neg = [a for a, v in sorted(anni.items()) if not v > 0]
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    sconto = None
    if sharpe_versioni is None:
        warnings.warn("esame senza lo sconto per le versioni provate: dalla prova 159 passare sharpe_versioni e n_versioni", stacklevel=2)
        if iv["probabilita"] < SOGLIA_PROBABILITA: motivi.append(f"probabilita' {iv['probabilita']:.2f} sotto 0,80")
    else:
        from stock.ricerca.prova_018 import conto as C       # qui dentro: conto non deve servire a chi non sconta
        n = max(int(n_versioni or 0), len(sharpe_versioni))
        if len(sharpe_versioni) < 2: raise ValueError("lo sconto chiede gli Sharpe di almeno due versioni")
        dentro = [v for v in sharpe_versioni if abs(v * math.sqrt(len(x) / GIORNI)) <= SOGLIA_T]          # come conto.v_simmetrica
        p = C.sharpe_corretto(m["sharpe"], min(iv["giorni_efficaci"], len(x)), m["asimmetria"], m["curtosi"],
                              dentro if len(dentro) >= 2 else list(sharpe_versioni), n)
        sconto = {"versioni": n, "probabilita": p, "probabilita_senza": iv["probabilita"]}
        if p < SOGLIA_PROBABILITA: motivi.append(f"probabilita' con lo sconto per {n} versioni {p:.2f} sotto 0,80")
    out["esame"] = {"anni_non_positivi": neg, "motivi": motivi, "sconto": sconto}
    if confronto is not None:
        c = confronto.reindex(x.index).dropna(); mc = misure(c)
        out["confronto_spy"] = {"misure": mc, "sharpe_piu_alto": bool(m["sharpe"] > mc["sharpe"]),
                                "probabilita_di_battere_lo_spy": prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"],
                                                                                   m["curtosi"], soglia_annua=mc["sharpe"])}
        # 12 dicembre 2026 (revisioni delle prove 13 e 17): la decisione del proprietario dell'11 dicembre chiede di battere lo SPY
        # con probabilità almeno 0,80, non solo uno Sharpe più alto (che vale circa 0,5). Più severo: nessuna prova passata cambia esito.
        out["esame"]["passa_esame_e_confronto"] = bool(
            not motivi and out["confronto_spy"]["sharpe_piu_alto"]
            and out["confronto_spy"]["probabilita_di_battere_lo_spy"] >= SOGLIA_PROBABILITA)
    else:
        out["esame"]["passa_esame_e_confronto"] = bool(not motivi)
    out["esame"]["oltre_i_contanti"] = contanti is not None
    return out
