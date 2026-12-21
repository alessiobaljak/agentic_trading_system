"""Prova 119: tutte le serie già salvate rilette con la leva (regole: REGOLE.md; scelte minori: RISULTATI.md in fondo).
Legge solo file già salvati (serie, SPY fino al 31/12/2024, contanti DTB3 in casa). Nessuno scarico, nessun dato nuovo.
Contabilità della leva = quella corretta della prova 118 (contanti UNA volta sola): x = L*(rb + prestito_interno - cassa) + cassa - debito.
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_119.prova [passo0|tutto]
Scrive solo in stock/ricerca/prova_119/ (risultati/, varianti.csv, VERIFICA.md)."""
import datetime
import hashlib
import json
import math
import re
import subprocess
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001.esame import esame, misure
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_118 import prova as P118

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_119")
R = QUI.parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
SEME = 119
GIORNI = 252
DEBITO = P118.DEBITO            # 6,75% / 360 al giorno di calendario
PRESTITO_116 = P118.PRESTITO_116
LIM_ALPACA = 2.0
TAGLIO_DD = -0.34
BLOCCO = 21
N_ESTR = 1000
LEVE_NOTTE = [1.0, 1.5, 2.0]
LEVE_GIORNO = [1.0, 2.0, 3.0, 4.0]
# lorda dichiarata nelle REGOLE.md di ciascuna prova (passo 0): dove non c'e' vale 1. Riempita dopo la lettura (solo per le candidate).
LORDA = {}
COLONNA_FISSA = {"020": "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"}


# ------------------------------------------------------------------------------------------------ elenco e serie
def elenco():
    e = pd.read_csv(QUI / "elenco.csv", dtype=str, keep_default_na=False)
    return e


def tabella_attesa():
    """Righe della tabella di ELENCO_PROVE.md (versione migliore): chiave -> (sharpe, annuo, discesa)."""
    att = {}
    for l in open(R.parent / "ELENCO_PROVE.md", encoding="utf-8"):
        m = re.match(r"\| (\S+) \| ([^|]+) \| (-?\d+,\d+) \| ([+-]\d+,\d+)% \| (-?\d+,\d+)% \|", l)
        if m:
            f = lambda s: float(s.replace(",", "."))
            att[m.group(1)] = (f(m.group(3)), f(m.group(4)) / 100, f(m.group(5)) / 100)
    return att


def chiave_tabella(p):
    return p if "->" in p else str(int(p))


def leggi_colonna(f, col):
    d = pd.read_csv(R / f, index_col=0, parse_dates=True)
    return d[col]


def risolvi(r, u, tipo_forzato=None):
    """Per le righe «da risolvere»: colonna con Sharpe oltre i contanti più alto sul 2016-2024 fra quelle che iniziano con la chiave."""
    if not r["stato"].startswith("da risolvere"):
        return r["file"], r["colonna"], None
    key = r["colonna"]
    sel = u[(u.prova == r["prova"]) & (u.file == r["file"]) & (u.colonna.str.startswith(key))]
    d = pd.read_csv(R / r["file"], index_col=0, parse_dates=True)
    d = taglia(d); d = d[d.index >= "2016-01-01"]
    c = contanti_giornalieri(d.index)
    best = None
    for col in sel.colonna:
        x = pd.to_numeric(d[col], errors="coerce").dropna()
        cc = c.reindex(x.index)
        ecc = x if r["tipo"] == "E" else x - cc
        sd = ecc.std(ddof=1)
        sh = float(ecc.mean() / sd * math.sqrt(GIORNI)) if sd > 0 else -9
        if best is None or sh > best[0]:
            best = (sh, col)
    return r["file"], best[1], len(sel)


def serie_89():
    """La 89 V2 (QQQ) rifatta dal codice della 89 (solo 2016-2024: carica_minuti usa i blocchi trimestrali fino al 1/1/2025)."""
    from stock.ricerca.prova_089 import prova as P89
    d, t, sig = P89.prepara("QQQ")
    giorni, ops = P89.esegui(d, t, sig, P89.Param())
    x = P89.serie_netta(giorni, ops)
    x.index = pd.DatetimeIndex(x.index).tz_localize(None) if getattr(x.index, "tz", None) is not None else pd.DatetimeIndex(x.index)
    return x


def spy_rend():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"].astype(float).pct_change()
    return taglia(spy)


def posizioni_per(n):
    """Esposizioni da posizioni.csv per 96, 108, 113, 116 (come nella 118): (quota lunga, cassa-quota)."""
    if n == "096":
        d = taglia(pd.read_csv(R / "prova_096/risultati/posizioni.csv", index_col=0, parse_dates=True))
        return d["V4_SPY"] + d["V4_TLT"]
    if n == "108":
        d = taglia(pd.read_csv(R / "prova_108/risultati/posizioni.csv", index_col=0, parse_dates=True))
        return d["V6_SPY"] + d["V6_SSO"] + d["V6_SPXL"] + d["V6_IEF"]
    if n == "113":
        d = taglia(pd.read_csv(R / "prova_113/risultati/posizioni.csv", index_col=0, parse_dates=True))
        return d["V6_peso"]
    if n == "116":
        d = taglia(pd.read_csv(R / "prova_116/risultati/posizioni.csv", index_col=0, parse_dates=True))
        return d["V5_quota"]
    return None


def carica_una(r, u, spy, tipo=None):
    """Ritorna dict con tutto quello che serve per una serie: calendario, rb, cassa, lunga, lorda, inside, attivo, ecc."""
    n = r["prova"]
    tipo = tipo or r["tipo"]
    if r["file"].startswith("RIFARE"):
        s = serie_89(); col = "V2 rifatta"; file = "prova_089 (rifatta)"; nc = 1
    else:
        file, col, nc = risolvi(r, u)
        if n in COLONNA_FISSA:      # la riga di ELENCO_PROVE.md e la 118 fissano questa colonna (vedi VERIFICA.md)
            col = COLONNA_FISSA[n]
        s = leggi_colonna(file, col)
    s = pd.to_numeric(taglia(s), errors="coerce"); s = s[s.index >= "2016-01-01"].dropna()
    controlla_serie(s, prova=119)
    if n == "088":                 # la colonna della 88 e' GIA' sul conto (contanti dentro): oltre i contanti = colonna - contanti (come nella 118)
        s = s - contanti_giornalieri(s.index)
    own = s.copy()
    cal = spy.index[(spy.index >= s.index[0]) & (spy.index <= s.index[-1])]
    mancanti = int((~cal.isin(s.index)).sum()); fuori = int((~s.index.isin(cal)).sum())
    c = contanti_giornalieri(cal)
    sp = spy.reindex(cal)
    x = s.reindex(cal)
    pres = x.notna()
    zero = pd.Series(0.0, index=cal)
    q = posizioni_per(n[:3]) if n[:3] in ("096", "108", "113", "116") else None
    inside = zero.copy()
    if tipo == "E":
        rb = x.fillna(0.0) + c; cassa = c.copy(); lunga = zero.copy(); lorda = pres.astype(float)
        attivo = (x.fillna(0.0).abs() > 1e-12)
    elif tipo == "C0" and q is not None:
        qq = q.reindex(cal).fillna(0.0)
        rb = x.fillna(0.0); lunga = qq; lorda = qq.copy(); cassa = c * (1 - qq).clip(lower=0)
        attivo = qq > 0
        if n[:3] == "116":
            inside = (qq - 1).clip(lower=0) * PRESTITO_116
    elif tipo in ("C0", "C1"):
        # contanti UNA volta sola: giorno fermo = serie uguale ai contanti (cassa = contanti) oppure uguale a zero (vale zero, cassa 0);
        # tipo C1: il giorno mancante vale i contanti, tipo C0 vale zero.
        rb = x.fillna(c if tipo == "C1" else 0.0)
        ferma_c = ((rb - c).abs() < 1e-10) & (rb != 0)
        ferma_z = (rb == 0)
        cassa = c.where(ferma_c, 0.0); attivo = ~(ferma_c | ferma_z); lunga = attivo.astype(float); lorda = lunga.copy()
    else:
        raise ValueError(tipo)
    lorda = lorda * LORDA.get(n, 1.0)
    return {"prova": n, "tipo": tipo, "file": file, "colonna": col, "n_colonne": nc, "cal": cal, "rb": rb, "cassa": cassa, "lunga": lunga,
            "lorda": lorda, "inside": inside, "attivo": attivo.astype(bool), "c": c, "spy": sp, "own": own, "mancanti": mancanti, "fuori": fuori,
            "giornata": r["orizzonte"] == "giornata", "gc": np.r_[1, np.diff(cal.values).astype("timedelta64[D]").astype(int)].astype(float)}


# ------------------------------------------------------------------------------------------------ conto
def conto_x(S, L, rb=None):
    """Rendimento giornaliero del conto a leva L (vettoriale: rb può essere una matrice estrazioni x giorni). Ritorna (x, giorni tagliati)."""
    rb = S["rb"].to_numpy(float) if rb is None else rb
    cassa, lunga, lorda, ins = (S[k].to_numpy(float) for k in ("cassa", "lunga", "lorda", "inside"))
    if S["giornata"]:
        Lt = np.full(len(S["cal"]), float(L)); tagli = 0
        debito = 0.0
    else:
        with np.errstate(divide="ignore", invalid="ignore"):
            Lt = np.where(lorda * L > LIM_ALPACA + 1e-12, LIM_ALPACA / np.where(lorda > 0, lorda, 1), float(L))
        tagli = int((lorda * L > LIM_ALPACA + 1e-12).sum())
        debito = DEBITO * S["gc"] * np.maximum(0.0, Lt * lunga - 1.0)
    x = Lt * (rb + ins - cassa) + cassa - debito
    return x, tagli


def mis_conto(x):
    """annuo composto sul conto e discesa (chiusure); sotto zero -> nan, -1."""
    x = np.asarray(x, float)
    eq = np.cumprod(1 + x)
    if (eq <= 0).any():
        return float("nan"), -1.0, 0.0
    return float(eq[-1] ** (GIORNI / len(x)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min()), float(1000 * eq[-1])


def valuta_una(S, L):
    cal = S["cal"]; c = S["c"]; sp = S["spy"]
    x, tagli = conto_x(S, L)
    xs = pd.Series(x, index=cal)
    ann, dd, mille = mis_conto(x)
    a_spy, dd_spy, _ = mis_conto(sp.fillna(0.0).to_numpy())
    out = {"giorni": len(xs), "giorni_posizione": int(S["attivo"].sum()), "giorni_tagliati_alpaca": tagli, "annuo_conto": ann, "discesa": dd,
           "mille": mille, "spy_annuo": a_spy, "spy_discesa": dd_spy, "giorno_peggiore": float(xs.min()), "giorno_migliore": float(xs.max())}
    sotto0 = bool(math.isnan(ann) or xs.min() < -0.40)
    out["scartata"] = sotto0
    if math.isnan(ann):
        out.update({"sharpe": float("nan"), "t_robusto": float("nan"), "prob_spy": float("nan"), "anni_non_positivi": "", "passa_esame": False,
                    "sharpe_spy": float("nan"), "costo_medio_annuo": float("nan")})
        return out
    e = esame(xs, sp, contanti=c)
    m = e["misure"]
    out.update({"sharpe": m["sharpe"], "t_robusto": e["in_vigore"]["t_robusto"], "prob_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"], "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"])),
                "passa_esame": bool(e["esame"]["passa_esame_e_confronto"])})
    # costo del debito sul conto (annuo)
    if not S["giornata"]:
        deb = DEBITO * S["gc"] * np.maximum(0.0, np.minimum(L, np.where(S["lorda"] > 0, LIM_ALPACA / np.where(S["lorda"] > 0, S["lorda"], 1), L)) * S["lunga"] - 1.0)
        out["costo_medio_annuo"] = float(np.mean(deb) * GIORNI)
    else:
        out["costo_medio_annuo"] = 0.0
    out["criterio"] = bool(out["annuo_conto"] > a_spy and out["discesa"] >= max(dd_spy, TAGLIO_DD) and not sotto0 and
                           out["giorni"] >= 500 and out["giorni_posizione"] >= 200)
    return out


def quadratura(r, S, att):
    """Controllo 1: la serie a leva 1 sul suo indice (giorni non vuoti) deve dare lo Sharpe e l'annuo della riga di ELENCO_PROVE.md."""
    s = S["own"]; cc = contanti_giornalieri(s.index)
    ecc = s if S["tipo"] == "E" else s - cc
    conto = s + cc if S["tipo"] == "E" else s
    sh = misure(ecc)["sharpe"]
    ann, dd, _ = mis_conto(conto.to_numpy())
    return sh, ann, dd


# ------------------------------------------------------------------------------------------------ controllo contro la fortuna
def nulla_max(S, leve, spy_ann, spy_dd, rng):
    """Una serie nulla (beta x SPY + residuo con segno cambiato per blocchi di 21 giorni): per ogni estrazione e leva, scarto annuo - SPY
    (nan dove il punto 2 del criterio non e' rispettato o il conto va sotto zero). Ritorna dict leva -> array (N_ESTR,)."""
    act = S["attivo"].to_numpy()
    c = S["c"].to_numpy(float); sp = S["spy"].fillna(0.0).to_numpy(float)
    ex = S["rb"].to_numpy(float) - c
    n = len(c)
    ia = np.where(act)[0]
    sx = (sp - c)[ia]; e = ex[ia]
    X = np.c_[np.ones(len(ia)), sx]
    coef, *_ = np.linalg.lstsq(X, e, rcond=None)
    beta = coef[1]; eps = e - X @ coef; eps = eps - eps.mean()
    blk = (np.arange(n) // BLOCCO)[ia]
    nb = int(blk.max()) + 1
    segni = rng.choice([-1.0, 1.0], size=(N_ESTR, nb))[:, blk]
    ex_null = beta * sx[None, :] + eps[None, :] * segni
    rb = np.broadcast_to(S["rb"].to_numpy(float), (N_ESTR, n)).copy()
    rb[:, ia] = rb[:, ia] - e[None, :] + ex_null
    out = {}
    for L in leve:
        x, _ = conto_x(S, L, rb=rb)
        eq = np.cumprod(1 + x, axis=1)
        ok = (eq > 0).all(axis=1) & (x.min(axis=1) >= -0.40)
        with np.errstate(invalid="ignore", divide="ignore"):
            ann = np.where(ok, np.abs(eq[:, -1]) ** (GIORNI / n) - 1, np.nan)
        dd = (eq / np.maximum.accumulate(eq, axis=1) - 1).min(axis=1)
        buono = ok & (dd >= max(spy_dd, TAGLIO_DD))
        out[L] = np.where(buono, ann - spy_ann, -np.inf)
    return out


# ------------------------------------------------------------------------------------------------ registro
def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=str(R)).stdout.strip()
    except Exception:
        return ""


def registra(righe):
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)


def riga_registro(variante, parametri, giorni, sh, annuo, esito, note=""):
    p = json.dumps(parametri, sort_keys=True)
    return {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 119, "variante": variante, "parametri": p,
            "impronta": hashlib.sha256(p.encode()).hexdigest()[:12], "scala_di_tempo": "giorno di borsa", "commit": commit(), "seme": SEME,
            "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_sul_conto": annuo, "esito": esito, "note": note}


# ------------------------------------------------------------------------------------------------ principale
def n_varianti_viste(p, u):
    k = int((u.prova == p).sum())
    if k:
        return k
    f = R / f"prova_{int(p[:3]):03d}" / "varianti.csv"
    try:
        return max(1, len(pd.read_csv(f, on_bad_lines="skip")))
    except Exception:
        return 1


def motivi_elenco():
    m = {}
    for l in open(R.parent / "ELENCO_PROVE.md", encoding="utf-8"):
        g = re.match(r"\| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", l.strip())
        if g:
            m[g.group(1)] = (g.group(2).strip(), g.group(3).strip(), g.group(4).strip())
    return m


def nota_dati(p):
    """Testo copiato dalla VERIFICA.md o dal controllo_dati.md della prova: la prima riga che parla di problemi noti."""
    d = R / f"prova_{int(p[:3]):03d}"
    for nome in ("VERIFICA.md", "risultati/controllo_dati.md", "controllo_dati.md"):
        f = d / nome
        if f.exists():
            for l in open(f, encoding="utf-8", errors="ignore"):
                if re.search(r"problem|anomali|mancan|errore|limite|attenzione|non coincid", l, re.I) and len(l.strip()) > 20:
                    return nome + ": " + l.strip()[:240].replace("\n", " ")
            return nome + ": nessun problema scritto"
    return "nessun file di controllo dati"


def main(solo_passo0=False):
    e = elenco(); u = pd.read_csv(R / "prova_076/universo.csv", dtype=str); spy = spy_rend(); att = tabella_attesa()
    SER, righe0 = {}, []
    for _, r in e.iterrows():
        try:
            S = carica_una(r, u, spy)
            sh, ann, dd = quadratura(r, S, att)
            a = att.get(chiave_tabella(r["prova"]))
            if a is None:
                m = re.search(r"V\d\s+(-?\d+,\d+)", r["fonte"]); a = (float(m.group(1).replace(",", ".")), None, None) if m else (None, None, None)
            ok = (a[0] is None) or (abs(sh - a[0]) <= 0.02 and (a[1] is None or abs(ann - a[1]) <= 0.003))
            s = S["own"]; cc = contanti_giornalieri(s.index)
            righe0.append({"prova": r["prova"], "tipo_elenco": r["tipo"], "colonna": S["colonna"][:70], "giorni_serie": len(s), "giorni_calendario": len(S["cal"]),
                           "giorni_mancanti_zero": S["mancanti"], "giorni_con_posizione": int(S["attivo"].sum()),
                           "giorni_fermi_uguali_ai_contanti": int((((s - cc).abs() < 1e-10) & (s != 0)).sum()), "giorni_fermi_zero": int((s.abs() < 1e-12).sum()),
                           "sharpe": round(sh, 3), "sharpe_atteso": a[0], "annuo": round(ann, 4), "annuo_atteso": a[1], "discesa": round(dd, 3), "discesa_attesa": a[2],
                           "torna": bool(ok), "lorda": LORDA.get(r["prova"], 1.0)})
            if ok:
                SER[r["prova"]] = (r, S)
        except Exception as ex:
            traceback.print_exc()
            righe0.append({"prova": r["prova"], "colonna": "ERRORE " + repr(ex)[:120], "torna": False})
    v0 = pd.DataFrame(righe0); v0.to_csv(RIS / "passo0_quadratura.csv", index=False)
    print("passo 0: serie che tornano %d su %d" % (len(SER), len(e)))
    if solo_passo0:
        return
    # controllo obbligatorio: le sette promosse a leva 1
    att7 = {"013": (1.17, .105), "020": (0.91, .099), "050": (0.74, .103), "056": (0.74, .123), "088": (1.00, .044), "096": (0.91, .124), "116": (0.79, .141)}
    sette = []
    for k, (sh_a, an_a) in att7.items():
        if k not in SER:
            sette.append((k, None)); continue
        S = SER[k][1]; v = quadratura(SER[k][0], S, att)
        sette.append((k, (round(v[0], 3), round(v[1], 4), sh_a, an_a)))
    json.dump(sette, open(RIS / "controllo_sette.json", "w"))
    if any(x[1] is None or abs(x[1][0] - x[1][2]) > 0.006 or abs(x[1][1] - x[1][3]) > 0.0006 for x in sette):
        print("LE SETTE NON TORNANO:", sette); return
    # ---- serie x leva
    righe, reg = [], []
    for k, (r, S) in SER.items():
        leve = LEVE_GIORNO if S["giornata"] else LEVE_NOTTE
        for L in leve:
            par = {"prova": k, "colonna": S["colonna"], "tipo": S["tipo"], "leva": L, "orizzonte": r["orizzonte"], "debito": 0.0675, "lorda": LORDA.get(k, 1.0)}
            nome = f"p{k}_L{L:g}"
            try:
                v = valuta_una(S, L)
                v.update({"prova": k, "leva": L, "tipo": S["tipo"], "orizzonte": r["orizzonte"], "colonna": S["colonna"]})
                righe.append(v)
                esito = ("scartata (conto sotto zero o giorno peggiore sotto -40%)" if v["scartata"] else
                         ("non misurabile (meno di 500 giorni o 200 con posizione)" if (v["giorni"] < 500 or v["giorni_posizione"] < 200) else
                          ("passa il criterio del proprietario" if v["criterio"] else "non passa il criterio")))
                reg.append(riga_registro(nome, par, v["giorni"], round(v["sharpe"], 3) if v["sharpe"] == v["sharpe"] else "", round(v["annuo_conto"], 4) if v["annuo_conto"] == v["annuo_conto"] else "", esito,
                                         f"discesa {v['discesa']:.3f}; SPY {v['spy_annuo']:.4f} / {v['spy_discesa']:.3f}; giorni con posizione {v['giorni_posizione']}"))
            except Exception as ex:
                traceback.print_exc()
                reg.append(riga_registro(nome, par, 0, "", "", "FALLITA: " + repr(ex)))
    registra(reg)
    res = pd.DataFrame(righe)
    res.to_csv(RIS / "risultati.csv", index=False)
    print("combinazioni serie x leva:", len(res), "| passano il criterio:", int(res["criterio"].sum()))
    # ---- controllo contro la fortuna
    rng = np.random.default_rng(SEME)
    mx_all = np.full(N_ESTR, -np.inf); mx_2 = np.full(N_ESTR, -np.inf)
    for k, (r, S) in SER.items():
        if S["attivo"].sum() < 200 or len(S["cal"]) < 500:
            continue
        leve = LEVE_GIORNO if S["giornata"] else LEVE_NOTTE
        sp_ann, sp_dd, _ = mis_conto(S["spy"].fillna(0.0).to_numpy())
        out = nulla_max(S, leve, sp_ann, sp_dd, rng)
        for L, a in out.items():
            mx_all = np.maximum(mx_all, a)
            if L <= 2:
                mx_2 = np.maximum(mx_2, a)
    np.save(RIS / "massimo_nullo_tutte_le_leve.npy", mx_all); np.save(RIS / "massimo_nullo_leve_fino_a_2.npy", mx_2)
    M1 = int(((res["giorni"] >= 500) & (res["giorni_posizione"] >= 200)).sum())
    M2 = int(sum(n_varianti_viste(r["prova"], u) * (len(LEVE_GIORNO) if S["giornata"] else len(LEVE_NOTTE)) for k, (r, S) in SER.items()
                 if S["attivo"].sum() >= 200 and len(S["cal"]) >= 500))
    rows = []
    for _, v in res.iterrows():
        scarto = v["annuo_conto"] - v["spy_annuo"] if v["annuo_conto"] == v["annuo_conto"] else float("nan")
        mx = mx_all if v["leva"] > 2 else mx_2
        p = float(1 - np.mean(mx >= scarto)) if scarto == scarto else float("nan")
        pb = v["prob_spy"]
        rows.append({"prova": v["prova"], "leva": v["leva"], "scarto_annuo_su_spy": scarto, "prob_non_fortuna_massimo": p,
                     "prob_sidak_M_serie_x_leve": pb ** M1 if pb == pb else float("nan"), "prob_sidak_M_varianti_viste": pb ** M2 if pb == pb else float("nan"),
                     "criterio": v["criterio"], "M1": M1, "M2": M2})
    fo = pd.DataFrame(rows); fo.to_csv(RIS / "controllo_fortuna.csv", index=False)
    print("massimo nullo: mediana %.4f, 95%% %.4f (tutte le leve); mediana %.4f (fino a 2)" % (np.median(mx_all[np.isfinite(mx_all)]), np.percentile(mx_all[np.isfinite(mx_all)], 95), np.median(mx_2[np.isfinite(mx_2)])))
    # ---- dove hanno fallito (leva 1 + cosa cambia la leva)
    mot = motivi_elenco(); righe_f = []
    for k, (r, S) in SER.items():
        sub = res[res.prova == k].set_index("leva")
        l1 = sub.loc[1.0]
        key = str(int(k[:3])) if "->" not in k else str(int(k[:3]))
        m = mot.get(key, ("", "", ""))
        piu = sub.index[sub.index > 1]
        righe_f.append({"prova": k, "cosa_provava": m[0], "esito_elenco": m[1], "motivo": m[2], "costi_lordo_meno_netto": "", "anni_negativi_oltre_contanti": l1["anni_non_positivi"],
                        "t_robusto": round(l1["t_robusto"], 2), "annuo_leva1": round(l1["annuo_conto"], 4), "annuo_spy_stessi_giorni": round(l1["spy_annuo"], 4),
                        "sharpe": round(l1["sharpe"], 2), "sharpe_spy": round(l1["sharpe_spy"], 2),
                        "annuo_a_leva": "; ".join(f"L{L:g}: {sub.loc[L, 'annuo_conto']*100:.1f}% (disc. {sub.loc[L, 'discesa']*100:.0f}%)" for L in piu),
                        "discesa_sotto_spy_a_leva": "; ".join(f"L{L:g}: " + ("si" if sub.loc[L, "discesa"] >= max(sub.loc[L, "spy_discesa"], TAGLIO_DD) else "no") for L in piu),
                        "passa_a_qualche_leva": bool(sub["criterio"].any()), "dati": nota_dati(k)})
    pd.DataFrame(righe_f).to_csv(RIS / "dove_hanno_fallito.csv", index=False)
    v0.to_csv(RIS / "passo0_quadratura.csv", index=False)
    print("fatto")


if __name__ == "__main__":
    main(solo_passo0=(len(sys.argv) > 1 and sys.argv[1] == "passo0"))
