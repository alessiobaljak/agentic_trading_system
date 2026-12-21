"""Prova 118: gestione con leva, stop sul conto e presa di profitto sopra le serie già promosse (regole: REGOLE.md; scelte: RISULTATI.md in fondo).
Legge solo file già salvati (serie delle prove 13, 20, 50, 56, 88, 96, 116), SPY.csv (fino al 31/12/2024) e i contanti. Nessuno scarico.
Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_118.prova   (scrive solo in stock/ricerca/prova_118/)"""
import datetime
import json
import math
import subprocess
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001.esame import esame, misure

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
R = QUI.parent
SEME = 118
GIORNI = 252
DEBITO = 0.0675 / 360          # al giorno di calendario, solo sulla parte lunga netta oltre il 100% del conto
COSTO_CAMBIO = 0.0002          # sul valore cambiato (ordine limite)
PRESTITO_116 = 0.03 / 252      # per giorno di borsa: quello che la serie della 116 (V5) ha GIÀ dentro (prova_116/prova.py: PRESTITO 0,03, GIORNI 252)
SOGLIA_STOP, FINESTRA_VOL, BERSAGLIO = 0.10, 20, 0.15
D_SALITA, D_GIORNI, D_TENUTA = 0.20, 63, 21
LIM_ALPACA = 2.0
INIZIO_BASE = pd.Timestamp("2016-11-28")   # primo giorno della 13 (e quindi di tutte e sette)
SPY_ELENCO = {"annuo": 0.144, "dd": -0.34}

# ----------------------------------------------------------------------------------------------- dati
def _leggi(f, col):
    d = pd.read_csv(R / f, index_col=0, parse_dates=True)
    return d[col]


PARTI = {   # prova: (file, colonna, tipo)
    13: ("prova_013/risultati/serie_1.csv", "netto", "E"),
    20: ("prova_020/risultati/serie_nette.csv.gz", "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo", "C0"),
    50: ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori", "C0"),
    56: ("prova_056/risultati/rendimenti_giornalieri.csv", "4", "C0"),
    88: ("prova_088/risultati/rendimenti_giornalieri.csv", "V3_sul_conto", "88"),   # la colonna è GIÀ sul conto (contanti dentro): oltre i contanti = colonna - contanti
    96: ("prova_096/risultati/rendimenti_giornalieri.csv", "V4", "C0"),
    116: ("prova_116/risultati/rendimenti_giornalieri.csv", "V5", "C0"),
}


def carica():
    """Restituisce: serie grezze per parte (2016-2024), calendario, contanti, SPY, esposizioni per parte."""
    S = {}
    for n, (f, col, t) in PARTI.items():
        s = taglia(_leggi(f, col)).dropna(); s = s[s.index >= "2016-01-01"]; S[n] = s
    cal = sorted(set().union(*[set(s.index) for s in S.values()]))
    cal = pd.DatetimeIndex(cal); cal = cal[(cal >= "2016-01-01") & (cal <= "2024-12-31")]
    c = contanti_giornalieri(cal); controlla_serie(c, prova=118)
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"].astype(float).pct_change()
    spy = taglia(spy).reindex(cal)
    # conto di ogni parte (E: serie + contanti; C0: serie; 88: colonna già sul conto) e esposizioni lunga/lorda
    conto, lunga, lorda, cassa, inside = {}, {}, {}, {}, {}
    pos96 = taglia(pd.read_csv(R / "prova_096/risultati/posizioni.csv", index_col=0, parse_dates=True)).loc["2016-01-01":]
    q116 = taglia(pd.read_csv(R / "prova_116/risultati/posizioni.csv", index_col=0, parse_dates=True))["V5_quota"].loc["2016-01-01":]
    for n, (f, col, t) in PARTI.items():
        s = S[n].reindex(cal); presente = s.notna()
        r = s.fillna(0.0)
        if t == "E":
            r = r + c.where(presente, 0.0)
        # 88: già sul conto. C0: già sul conto.
        conto[n] = r
        if n == 13:
            lu = pd.Series(0.0, index=cal); lo = presente.astype(float)
        elif n == 88:
            dentro = ((S[88] - c.reindex(S[88].index)).abs() > 1e-12).reindex(cal).fillna(False)
            lu = dentro.astype(float); lo = lu.copy()
        elif n == 96:
            q = (pos96["V4_SPY"] + pos96["V4_TLT"]).reindex(cal).fillna(0.0); lu = q; lo = q
        elif n == 116:
            q = q116.reindex(cal).fillna(0.0); lu = q; lo = q
        else:
            dentro = (S[n].reindex(cal).fillna(0.0) != 0)
            lu = dentro.astype(float); lo = lu.copy()
        lorda[n] = lo
        if n in (13, 88):                        # gamba oltre i contanti: conto = contanti + L x (serie oltre i contanti)
            cassa[n] = c.where(presente, 0.0)
            if n == 88:
                lu = lu * 0.0                    # nessun debito al 6,75% (il costo del prestito è il tasso dei contanti): scelta di contabilità
        elif n in (96, 116):
            cassa[n] = c * (1 - lo).clip(lower=0)   # la serie contiene i contanti sulla parte non investita
        else:
            cassa[n] = pd.Series(0.0, index=cal)
        lunga[n] = lu
        inside[n] = ((q116.reindex(cal).fillna(0.0) - 1).clip(lower=0) * PRESTITO_116) if n == 116 else pd.Series(0.0, index=cal)
    return S, cal, c, spy, conto, lunga, lorda, cassa, inside


def base1(cal, c, conto, lunga, lorda, cassa, inside):
    idx = cal[cal >= INIZIO_BASE]
    idx = idx[idx.isin(_leggi(*PARTI[13][:2]).index)]
    d = {"idx": idx, "rb": conto[13].reindex(idx), "lunga": lunga[13].reindex(idx), "lorda": lorda[13].reindex(idx),
         "cassa": cassa[13].reindex(idx), "inside": inside[13].reindex(idx), "mancanti": {}}
    return d


def base2(cal, c, conto, lunga, lorda, cassa, inside, S, escludi=()):
    idx = cal[cal >= INIZIO_BASE]
    n = [k for k in PARTI if k not in escludi]
    mancanti = {k: int((~idx.isin(S[k].index)).sum()) for k in n}
    w = pd.DataFrame(1 / len(n), index=idx, columns=n); v = np.ones(len(n))
    mese_prec = None
    for i, g in enumerate(idx):
        if i == 0 or (g.year, g.month) != mese_prec:
            v = np.ones(len(n)) / len(n)             # primo giorno di borsa del mese: parti uguali
        w.iloc[i] = v / v.sum()
        v = v * (1 + np.array([conto[k].get(g, 0.0) for k in n]))
        mese_prec = (g.year, g.month)
    f = lambda D: sum(w[k] * D[k].reindex(idx) for k in n)
    return {"idx": idx, "rb": f(conto), "lunga": f(lunga), "lorda": f(lorda), "cassa": f(cassa), "inside": f(inside),
            "mancanti": mancanti, "pesi": w}


# ----------------------------------------------------------------------------------------------- un giorno di conto
def rendimento(L, Lp, rb, cassa, lunga, inside, gc, modo="principale"):
    """x = L * r_base (gross del prestito già dentro la serie) - debito - costo del cambio di leva.
    modo 'cassa_una_volta': i contanti non si moltiplicano per L; 'prudente': debito su (L-1)."""
    lordo = rb + inside
    if modo == "prima":                       # prima lettura (L x serie sul conto, contanti moltiplicati): solo come numero accanto
        x = L * lordo
    else:                                     # correzione di contabilità del 21/12: contanti una volta sola
        x = L * (lordo - cassa) + cassa
    parte = max(0.0, L - 1.0) if modo == "prudente" else max(0.0, L * lunga - 1.0)
    return x - DEBITO * gc * parte - abs(L - Lp) * COSTO_CAMBIO


def percorso(B, gestione, seme=SEME, L_fissa=None, vol_caso=False):
    """Simula giorno per giorno una gestione sulla base B. Ritorna DataFrame con x (conto), L, eq e i contatori."""
    idx = B["idx"]; n = len(idx)
    rb, cassa, lunga, lorda, ins = (B[k].to_numpy(float) for k in ("rb", "cassa", "lunga", "lorda", "inside"))
    gc = np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)].astype(float)
    rng = np.random.default_rng(seme)
    eq = np.ones(n + 1)                    # eq[k+1] = conto a fine giorno k, eq[0] = 1
    picco = 1.0; stop = False
    D_resto = 0
    L = np.zeros(n); Lc = np.zeros(n); x = np.zeros(n); tagli = np.zeros(n, bool)
    stato = np.zeros(n, int)               # B: 1 se stop attivo; D: 1 se presa di profitto attiva
    scatti = []; episodi = []; inizio_stop = None
    for t in range(n):
        # leva per volatilità (solo dati fino a t-1)
        if t < FINESTRA_VOL:
            lc = 1.0
        else:
            if vol_caso:
                ii = rng.choice(t, FINESTRA_VOL, replace=False); finestra = rb[ii]
            else:
                finestra = rb[t - FINESTRA_VOL:t]
            sd = float(np.std(finestra, ddof=1)) * math.sqrt(GIORNI)
            lc = 2.0 if sd <= 0 else BERSAGLIO / sd
        lc_raw = lc; lc = min(2.0, max(0.0, lc_raw)); Lc[t] = lc
        if gestione == "A":
            Lt = 2.0 if L_fissa is None else L_fissa
        elif gestione == "B":
            picco = eq[:t + 1].max()
            dd = eq[t] / picco - 1
            if stop and eq[t] >= picco - 1e-15:
                stop = False; episodi.append((str(idx[inizio_stop].date()), str(idx[t].date()), t - inizio_stop))
            if (not stop) and dd <= -SOGLIA_STOP:
                stop = True; inizio_stop = t
            Lt = 1.0 if stop else 2.0; stato[t] = int(stop)
        elif gestione == "C":
            Lt = lc
        elif gestione == "D":
            if D_resto == 0 and t >= D_GIORNI and eq[t] / eq[t - D_GIORNI] - 1 >= D_SALITA:
                D_resto = D_TENUTA; scatti.append(str(idx[t].date()))
            if D_resto > 0:
                Lt = min(lc, 1.0); D_resto -= 1; stato[t] = 1
            else:
                Lt = lc
        else:
            raise ValueError(gestione)
        if lorda[t] * Lt > LIM_ALPACA + 1e-12:
            Lt = LIM_ALPACA / lorda[t]; tagli[t] = True
        Lp = L[t - 1] if t else Lt
        L[t] = Lt
        x[t] = rendimento(Lt, Lp, rb[t], cassa[t], lunga[t], ins[t], gc[t])
        eq[t + 1] = eq[t] * (1 + x[t])
    if gestione == "B" and stop:
        episodi.append((str(idx[inizio_stop].date()), "aperto", n - inizio_stop))
    xa = np.array([rendimento(L[t], L[t - 1] if t else L[t], rb[t], cassa[t], lunga[t], ins[t], gc[t], "prima") for t in range(n)])
    xp = np.array([rendimento(L[t], L[t - 1] if t else L[t], rb[t], cassa[t], lunga[t], ins[t], gc[t], "prudente") for t in range(n)])
    df = pd.DataFrame({"x": x, "L": L, "L_vol": Lc, "eq": eq[1:], "tagliata_alpaca": tagli, "stato": stato,
                       "x_prima_lettura": xa, "x_debito_prudente": xp,
                       "debito": [DEBITO * gc[t] * max(0.0, L[t] * lunga[t] - 1.0) for t in range(n)]}, index=idx)
    return df, scatti, episodi


# ----------------------------------------------------------------------------------------------- misure
def conto_misure(x):
    eq = (1 + x).cumprod()
    if (eq <= 0).any():
        return {"annuo_conto": float("nan"), "discesa_max": -1.0, "mille": 0.0, "eq_min": float(eq.min())}
    return {"annuo_conto": float(eq.iloc[-1] ** (GIORNI / len(x)) - 1), "discesa_max": float((eq / eq.cummax() - 1).min()),
            "mille": float(1000 * eq.iloc[-1]), "eq_min": float(eq.min())}


def valuta(x, c, spy):
    c = c.reindex(x.index); sp = spy.reindex(x.index)
    e = esame(x, sp, contanti=c)
    m = e["misure"]; cm = conto_misure(x)
    anni_conto = {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}
    csp = conto_misure(sp.fillna(0.0))
    anni_neg_conto = [a for a, v in anni_conto.items() if v <= 0]
    ann_spy, dd_spy = csp["annuo_conto"], csp["discesa_max"]
    regola = bool(cm["annuo_conto"] > max(ann_spy, SPY_ELENCO["annuo"]) and cm["discesa_max"] >= max(dd_spy, SPY_ELENCO["dd"]))
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "t_robusto": e["in_vigore"]["t_robusto"], "prob_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "anni_non_positivi_oltre_contanti": e["esame"]["anni_non_positivi"],
            "anni_non_positivi_sul_conto": anni_neg_conto, "per_anno_conto": anni_conto,
            **cm, "spy_annuo": ann_spy, "spy_discesa": dd_spy, "passa_esame": bool(e["esame"]["passa_esame_e_confronto"]),
            "motivi": e["esame"]["motivi"] + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])
            + ([] if e["confronto_spy"]["probabilita_di_battere_lo_spy"] >= 0.8 else ["probabilità contro lo SPY sotto 0,80"]),
            "regola_proprietario": regola, "giorno_peggiore": float(x.min()), "giorno_migliore": float(x.max()),
            "chiusure_forzate_sotto_40": int((x < -0.40).sum())}


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=R).stdout.strip()
    except Exception:
        return ""


def registra(variante, parametri, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    p = json.dumps(parametri, sort_keys=True)
    import hashlib
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 118, "variante": variante,
                       "parametri": p, "impronta": hashlib.sha256(p.encode()).hexdigest()[:12], "scala_di_tempo": "giorno di borsa", "commit": commit(),
                       "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_sul_conto": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


# ----------------------------------------------------------------------------------------------- principale
def main():
    import shutil
    pl = RIS / "lettura_1"; pl.mkdir(exist_ok=True)
    for f in ("riepilogo.csv", "risultati.json"):
        if (RIS / f).exists() and not (pl / f).exists():
            shutil.copy(RIS / f, pl / f)
    if (QUI / "RISULTATI.md").exists() and not (pl / "RISULTATI_prima.md").exists():
        shutil.copy(QUI / "RISULTATI.md", pl / "RISULTATI_prima.md")
    S, cal, c, spy, conto, lunga, lorda, cassa, inside = carica()
    B1 = base1(cal, c, conto, lunga, lorda, cassa, inside)
    B2 = base2(cal, c, conto, lunga, lorda, cassa, inside, S)
    out = {"base1_giorni": len(B1["idx"]), "base2_giorni": len(B2["idx"]), "base2_giorni_mancanti_per_parte": B2["mancanti"],
           "base2_giorni_con_lorda_sopra_1": int((B2["lorda"] > 1).sum()), "base2_lorda_max": float(B2["lorda"].max()),
           "base2_lunga_max": float(B2["lunga"].max()), "base2_lunga_media": float(B2["lunga"].mean())}
    # ------------- controllo delle basi a leva 1 contro ELENCO_PROVE.md (parti singole, sul periodo intero 2016-2024 di ciascuna)
    attesi = {13: (1.17, 0.105, -0.091), 20: (0.91, 0.099, -0.133), 50: (0.74, 0.103, -0.169), 56: (0.74, 0.123, -0.244),
              88: (1.00, 0.044, -0.026), 96: (0.91, 0.124, -0.198), 116: (0.79, 0.141, -0.318)}
    righe, ok = [], True
    for n, (f, col, t) in PARTI.items():
        s = S[n]; cc = contanti_giornalieri(s.index)
        xc = (s + cc) if t == "E" else s
        v = valuta(xc, cc, spy)
        a = attesi[n]
        bene = abs(round(v["sharpe"], 2) - a[0]) < 0.006 and abs(v["annuo_conto"] - a[1]) < 0.0006 and abs(v["discesa_max"] - a[2]) < 0.0006
        ok &= bene
        righe.append({"prova": n, "tipo": t, "giorni": len(s), "sharpe": round(v["sharpe"], 3), "atteso_sharpe": a[0], "annuo": round(v["annuo_conto"], 4),
                      "atteso_annuo": a[1], "discesa": round(v["discesa_max"], 4), "atteso_discesa": a[2], "coincide": bene})
    sp_all = conto_misure(spy.dropna()); sh_spy = misure(spy.dropna() - c.reindex(spy.dropna().index))["sharpe"]
    righe.append({"prova": "SPY", "tipo": "-", "giorni": int(spy.notna().sum()), "sharpe": round(sh_spy, 3), "atteso_sharpe": 0.73,
                  "annuo": round(sp_all["annuo_conto"], 4), "atteso_annuo": 0.144, "discesa": round(sp_all["discesa_max"], 4), "atteso_discesa": -0.337,
                  "coincide": bool(abs(round(sh_spy, 2) - 0.73) < 0.006 and abs(sp_all["annuo_conto"] - 0.144) < 0.0006)})
    ok &= righe[-1]["coincide"]
    pd.DataFrame(righe).to_csv(RIS / "controllo_basi_leva1.csv", index=False)
    out["controllo_basi_ok"] = bool(ok)
    # basi a leva 1 (sulle loro giornate) e base 2 senza gestione
    base_leva1 = {}
    for nome, B in (("base1", B1), ("base2", B2)):
        x = B["rb"].copy(); x.name = nome
        base_leva1[nome] = valuta(x, c, spy)
        x.to_csv(RIS / f"serie_{nome}_senza_gestione.csv", header=["conto"], index_label="giorno")
    out["base_leva1"] = base_leva1
    if not ok:
        json.dump(out, open(RIS / "risultati.json", "w"), indent=1, default=str)
        print("CONTROLLO DELLE BASI NON COINCIDE: fermato. Vedi risultati/controllo_basi_leva1.csv"); return
    # ------------- le 8 varianti
    VAR = [("base1", B1, g) for g in "ABCD"] + [("base2", B2, g) for g in "ABCD"]
    ris, serie, scatti_tutti, episodi_tutti = {}, {}, [], []
    for nome_b, B, g in VAR:
        nome = f"{nome_b}_{g}"
        par = {"base": nome_b, "gestione": g, "L_fissa_A": 2, "stop_B": SOGLIA_STOP, "bersaglio_C": BERSAGLIO, "finestra_C": FINESTRA_VOL,
               "D_salita": D_SALITA, "D_giorni": D_GIORNI, "D_tenuta": D_TENUTA, "debito": 0.0675, "cambio_leva": COSTO_CAMBIO}
        try:
            df, scatti, episodi = percorso(B, g)
            controlla_serie(df["x"], prova=118)
            v = valuta(df["x"], c, spy)
            v["leva_max"] = float(df["L"].max()); v["leva_media"] = float(df["L"].mean()); v["giorni_a_leva_2"] = int((df["L"] >= 2 - 1e-9).sum())
            v["giorni_tagliati_alpaca"] = int(df["tagliata_alpaca"].sum()); v["debito_medio_annuo"] = float(df["debito"].mean() * GIORNI)
            v["costo_medio_annuo_debito_e_cambi"] = float((df["debito"] + (df["L"].diff().abs().fillna(0) * COSTO_CAMBIO)).mean() * GIORNI)
            if g == "C":
                v["C_tagliata_a_2"] = int(((df["L_vol"] >= 2 - 1e-9) & (np.arange(len(df)) >= FINESTRA_VOL)).sum()); v["C_tagliata_a_0"] = int((df["L_vol"] <= 1e-9).sum())
            if g == "B":
                v["B_giorni_a_leva_1"] = int(df["stato"].sum()); v["B_episodi"] = len(episodi)
            if g == "D":
                v["D_scatti"] = len(scatti); v["D_giorni_in_presa"] = int(df["stato"].sum())
                v["D_scatti_per_anno"] = {int(a): int(sum(1 for s in scatti if s.startswith(str(a)))) for a in range(2016, 2025)}
                if len(scatti) == 0:
                    v["nota_D"] = "nessuno scatto: D = C"
            v["lettura_prima"] = valuta(df["x_prima_lettura"], c, spy)
            v["lettura_debito_prudente"] = valuta(df["x_debito_prudente"], c, spy)
            serie[nome] = df; ris[nome] = v
            scatti_tutti += [{"variante": nome, "giorno": s} for s in scatti]
            episodi_tutti += [{"variante": nome, "inizio": a, "fine": b, "giorni": n} for a, b, n in episodi]
            df.to_csv(RIS / f"serie_{nome}.csv", index_label="giorno")
            esito = ("PASSA l'esame" if v["passa_esame"] else "NON PASSA: " + "; ".join(v["motivi"])) + " | regola del proprietario: " + ("sì" if v["regola_proprietario"] else "no")
            registra(nome + "_corretta", dict(par, contabilita="contanti una volta sola"), v["giorni"], round(v["sharpe"], 3), round(v["annuo_conto"], 4), esito,
                     f"SOSTITUISCE la riga {nome} della prima lettura (contanti moltiplicati per L; correzione di contabilita del 21/12 decisa dalla sessione principale); "
                     f"t robusto {v['t_robusto']:.2f}; discesa {v['discesa_max']:.3f}; leva media {v['leva_media']:.2f}")
        except Exception as ex:
            traceback.print_exc()
            registra(nome, par, 0, "", "", "FALLITA: " + repr(ex))
    # ------------- controlli
    ctrl = {}
    for nome_b, B in (("base1", B1), ("base2", B2)):
        dfc = serie[f"{nome_b}_C"]
        caso, _, _ = percorso(B, "C", seme=SEME, vol_caso=True)
        media_leva = float(dfc["L"].mean())
        fissa, _, _ = percorso(B, "A", L_fissa=media_leva)
        ctrl[nome_b] = {"C_vera": {k: ris[f"{nome_b}_C"][k] for k in ("sharpe", "t_robusto", "annuo_conto", "discesa_max")},
                        "C_a_caso_seme118": {k: v for k, v in valuta(caso["x"], c, spy).items() if k in ("sharpe", "t_robusto", "annuo_conto", "discesa_max")},
                        "A_con_leva_media_di_C": {"leva": media_leva, **{k: v for k, v in valuta(fissa["x"], c, spy).items() if k in ("sharpe", "t_robusto", "annuo_conto", "discesa_max")}}}
    # base 1, gestione A con costi d'asta x1,5 (la 13: tasse - netto = costo d'asta)
    s13 = taglia(pd.read_csv(R / PARTI[13][0], index_col=0, parse_dates=True)).reindex(B1["idx"])
    asta = s13["tasse"] - s13["netto"]
    B1b = dict(B1); B1b["rb"] = B1["rb"] - 0.5 * asta
    dfb, _, _ = percorso(B1b, "A")
    ctrl["base1_A_costi_asta_x1_5"] = {k: v for k, v in valuta(dfb["x"], c, spy).items() if k in ("sharpe", "t_robusto", "annuo_conto", "discesa_max")}
    # anni della base 1 rifatta (oltre i contanti e sul conto), per la differenza con la 117 e con ELENCO_PROVE.md
    x1 = B1["rb"]; ecc1 = x1 - c.reindex(x1.index)
    ctrl["base1_anni"] = {"oltre_contanti_somma": {int(a): float(g.mean() * GIORNI) for a, g in ecc1.groupby(ecc1.index.year)},
                          "sul_conto_composto": {int(a): float((1 + g).prod() - 1) for a, g in x1.groupby(x1.index.year)}}
    out["controlli"] = ctrl
    # ------------- solo riportato: base 2 senza la 13 (le altre sei in parti uguali), non e' una variante e non entra nell'esame
    B6 = base2(cal, c, conto, lunga, lorda, cassa, inside, S, escludi=(13,))
    s13 = {}
    x6 = B6["rb"].copy(); s13["senza13_leva1"] = valuta(x6, c, spy)
    for g in "AC":
        df, _, _ = percorso(B6, g)
        v = valuta(df["x"], c, spy); v["leva_media"] = float(df["L"].mean()); v["giorni_tagliati_alpaca"] = int(df["tagliata_alpaca"].sum())
        s13[f"senza13_{g}"] = v; df.to_csv(RIS / f"serie_senza13_{g}.csv", index_label="giorno")
    for k, v in s13.items():
        registra(k, {"base": "sei parti senza la 13, 1/6, ribilanciate ogni mese", "gestione": k[-1] if k[-1] in "AC" else "nessuna"}, v["giorni"], round(v["sharpe"], 3),
                 round(v["annuo_conto"], 4), "solo riportato (non e' una variante, non entra nell'esame)", f"t {v['t_robusto']:.2f}; discesa {v['discesa_max']:.3f}; secondo demo di Alpaca")
    out["senza13"] = s13
    pd.DataFrame(scatti_tutti).to_csv(RIS / "scatti_D.csv", index=False)
    pd.DataFrame(episodi_tutti).to_csv(RIS / "episodi_stop_B.csv", index=False)
    out["varianti"] = ris
    json.dump(out, open(RIS / "risultati.json", "w"), indent=1, default=str)
    righe = []
    for k, v in {**{"base1_leva1": base_leva1["base1"], "base2_leva1": base_leva1["base2"]}, **ris}.items():
        righe.append({"variante": k, "giorni": v["giorni"], "sharpe": round(v["sharpe"], 3), "t_robusto": round(v["t_robusto"], 2), "prob_spy": round(v["prob_spy"], 2),
                      "anni_non_positivi_oltre_contanti": v["anni_non_positivi_oltre_contanti"], "anni_non_positivi_sul_conto": v["anni_non_positivi_sul_conto"],
                      "annuo_conto": round(v["annuo_conto"], 4), "discesa": round(v["discesa_max"], 4), "spy_annuo": round(v["spy_annuo"], 4),
                      "spy_discesa": round(v["spy_discesa"], 4), "mille_euro": round(v["mille"], 0), "passa_esame": v["passa_esame"],
                      "regola_proprietario": v["regola_proprietario"], "giorno_peggiore": round(v["giorno_peggiore"], 4), "giorno_migliore": round(v["giorno_migliore"], 4),
                      "eq_min": round(v["eq_min"], 3), "leva_max": round(v.get("leva_max", 1), 3), "leva_media": round(v.get("leva_media", 1), 3)})
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    print(pd.DataFrame(righe)[["variante", "giorni", "sharpe", "t_robusto", "annuo_conto", "discesa", "passa_esame", "regola_proprietario"]].to_string(index=False))


if __name__ == "__main__":
    main()
