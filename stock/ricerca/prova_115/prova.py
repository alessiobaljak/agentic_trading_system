"""Prova 115: le aste del Tesoro americano, fondi quotati sui titoli di Stato. Regole: REGOLE.md (commit 06ea4c7).

    python3 -m stock.ricerca.prova_115.prova      # 7 varianti (registrate in varianti.csv, solo aggiunta) + accanto
Seme 115. Dati fino al 31/12/2024 (vault.taglia). Risultati completi in risultati/. Scarico: scarica.py (data nel nome dei file).

Tempo: ogni giorno di borsa ha due pezzi, la notte (chiusura del giorno prima -> apertura) e il giorno (apertura -> chiusura).
Pezzo s = 2*giorno + (0 notte, 1 giorno). Confini: apertura del giorno d = 2d+1, chiusura del giorno d = 2d+2.
Una finestra [b0, b1) tiene i pezzi b0..b1-1.
"""
from __future__ import annotations

import csv, hashlib, json, math, re, subprocess, sys, traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "06ea4c7"
SEME = 115
INIZIO = pd.Timestamp("2016-01-04")
FONDI = ["SHY", "IEI", "IEF", "TLT"]
FONDO_DI = {2: "SHY", 3: "SHY", 5: "IEI", 7: "IEI", 10: "IEF", 20: "TLT", 30: "TLT"}
LUNGHE = (10, 20, 30)
COMM_MERCATO, COMM_LIMITE, SCARTO, TASSA_VENDITE = 0.0005, 0.0002, 0.0002, 0.0000206
PRESTITO = 0.03
MARGINE_CORTI, MARGINE_LUNGHI = 0.30, 0.25
GIORNI = 252
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme",
           "giorni", "operazioni", "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto",
           "probabilita", "prob_N5_nostre", "prob_battere_spy", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def _ultimo(prefisso):
    return sorted(DATI.glob(prefisso + "_*.csv"))[-1]


def termine_in_anni(t: str) -> int:
    """'9-Year 10-Month' -> 10: la durata nominale piu' vicina fra 2, 3, 5, 7, 10, 20, 30 (le riaperture contano come la loro durata)."""
    m = re.match(r"(\d+)-Year(?: (\d+)-Month)?", t)
    anni = int(m.group(1)) + (int(m.group(2)) if m.group(2) else 0) / 12.0
    return min(FONDO_DI, key=lambda k: abs(k - anni))


class Dati:
    pass


def carica() -> Dati:
    d = Dati()
    p = pd.read_csv(_ultimo("prezzi_yahoo"), parse_dates=["data"])
    p = vault.taglia(p.set_index("data")).reset_index()
    for s in FONDI + ["SPY"]:
        assert not p[p["simbolo"] == s].empty
    ac = p.pivot(index="data", columns="simbolo", values="Adj Close").sort_index()
    cl = p.pivot(index="data", columns="simbolo", values="Close").sort_index()
    op = p.pivot(index="data", columns="simbolo", values="Open").sort_index()
    ao = op * ac / cl                                       # apertura aggiustata come la chiusura
    d.idx = ac.index
    d.n = len(d.idx)
    d.n0 = int(d.idx.searchsorted(INIZIO))
    d.ac, d.ao = ac, ao
    notte = ao / ac.shift(1) - 1
    giorno = ac / ao - 1
    R = np.zeros((len(FONDI), 2 * d.n))
    for i, f in enumerate(FONDI):
        R[i, 0::2] = notte[f].fillna(0.0).to_numpy()
        R[i, 1::2] = giorno[f].fillna(0.0).to_numpy()
    d.R = R
    d.spy = ac["SPY"].pct_change().fillna(0.0)
    d.cont = contanti_giornalieri(d.idx)
    a = pd.read_csv(_ultimo("aste"), parse_dates=["auction_date", "announcemt_date"])
    a = a[(a["floating_rate"] == "No") & (a["inflation_index_security"] == "No")].copy()
    a = vault.taglia(a.set_index("auction_date")).reset_index().sort_values(["auction_date", "security_term"]).reset_index(drop=True)
    a["anni"] = a["security_term"].map(termine_in_anni)
    a["fondo"] = a["anni"].map(FONDO_DI)
    a["t"] = d.idx.searchsorted(a["auction_date"])              # indice del giorno di borsa dell'asta (o del primo dopo)
    a["festivo"] = ~a["auction_date"].isin(d.idx)
    media8 = []
    for _, g in a.groupby("anni", sort=False):
        b = g["bid_to_cover_ratio"].astype(float)
        m = b.shift(1).rolling(8).mean()                     # le 8 aste prima di t della stessa durata, t esclusa
        media8.append(m)
    a["media8"] = pd.concat(media8).reindex(a.index)
    a["debole"] = a["bid_to_cover_ratio"].astype(float) < a["media8"]
    d.aste = a
    d.giorni_con_asta = set(a.loc[~a["festivo"], "t"].tolist())
    d.pos = posizioni_nette()
    return d


def posizioni_nette() -> pd.DataFrame:
    """Posizione netta dei grandi operatori nei titoli con cedola (lunga meno corta, milioni), per data di riferimento (mercoledi').
    Fascia oltre 11 anni: G11 fino al 29/12/2021, poi G11L21 + G21 (cambio di serie del 2022; il passaggio e' continuo: 47983 -> 45442)."""
    x = pd.read_csv(_ultimo("posizioni_ny"), parse_dates=["asofdate"])
    x = vault.taglia(x.set_index("asofdate")).reset_index()
    w = x.pivot(index="asofdate", columns="keyid", values="value").sort_index()
    basso = w[["PDPOSGSC-L2", "PDPOSGSC-G2L3", "PDPOSGSC-G3L6", "PDPOSGSC-G6L7", "PDPOSGSC-G7L11"]].sum(axis=1, min_count=5)
    alto = w["PDPOSGSC-G11"].where(w.index <= "2021-12-29", w["PDPOSGSC-G11L21"] + w["PDPOSGSC-G21"])
    tot = (basso + alto).dropna()
    z = pd.DataFrame({"pos": tot})
    prec = tot.shift(1)
    z["media52"] = prec.rolling(52).mean()
    z["dev52"] = prec.rolling(52).std(ddof=1)
    z["z"] = (z["pos"] - z["media52"]) / z["dev52"]
    z["uscita"] = z.index + pd.Timedelta(days=8)             # giovedi' dopo il mercoledi' della settimana dopo, ore 16:15 (New York Fed)
    z["venerdi"] = z.index + pd.Timedelta(days=9)
    return z


# ------------------------------------------------------------------ finestre: (fondo, b0, b1, segno)
def f_v1(d, solo=None):
    out = []
    for r in d.aste.itertuples():
        if r.festivo or (solo and r.anni not in solo): continue
        t = r.t
        out.append((r.fondo, 2 * t + 2, 2 * t + 8, +1))
    return out


def f_v2(d):
    out = []
    for r in d.aste.itertuples():
        if r.festivo: continue
        t = r.t
        out.append((r.fondo, 2 * (t - 3) + 2, 2 * t + 2, -1))
        out.append((r.fondo, 2 * t + 2, 2 * t + 8, +1))
    return out


def f_v4(d):
    out = []
    for r in d.aste.itertuples():
        if r.festivo or r.anni not in LUNGHE or not bool(r.debole): continue
        out.append((r.fondo, 2 * (r.t + 1) + 1, 2 * (r.t + 3) + 2, +1))     # apertura di t+1 -> chiusura di t+3
    return out


def f_v5(d):
    out = []
    z = d.pos
    for dt, r in z[z["z"] > 1].iterrows():
        e = int(d.idx.searchsorted(r["venerdi"]))                            # primo giorno di borsa dal venerdi' in poi
        out.append(("IEF", 2 * e + 1, 2 * (e + 5) + 1, +1))                  # apertura del venerdi' -> apertura del venerdi' dopo (5 giorni)
    return out


def f_v6(d):
    return [(f, b0 + 20, b1 + 20, s) for f, b0, b1, s in f_v1(d, LUNGHE)]


def f_v7(d, rng):
    base = f_v1(d, LUNGHE)
    cand = [t for t in range(d.n0, d.n - 3) if t not in d.giorni_con_asta]
    return [(f, 2 * t + 2, 2 * t + 8, +1) for f, _, _, _ in base for t in [cand[int(rng.integers(len(cand)))]]]


def taglia_finestre(d, fin):
    """Tiene solo le finestre intere dentro il periodo 2016-2024 (niente prima del 4/1/2016, niente oltre l'ultimo giorno)."""
    return [w for w in fin if w[1] >= 2 * d.n0 and w[2] <= 2 * d.n]


# ------------------------------------------------------------------ simulatore
def simula(d, fin, comm=COMM_MERCATO, scarto=SCARTO, prestito=PRESTITO, prezzi_R=None, cont=None):
    """Serie giornaliera (rendimento sul capitale) dei giorni da n0. Pesi: 100% diviso i fondi con posizione in quel pezzo."""
    R = d.R if prezzi_R is None else prezzi_R
    cont = d.cont if cont is None else cont
    S = 2 * d.n
    L = np.zeros((len(FONDI), S), bool); K = np.zeros((len(FONDI), S), bool)
    for f, b0, b1, s in fin:
        i = FONDI.index(f)
        (L if s > 0 else K)[i, b0:b1] = True
    net = L.astype(int) - K.astype(int)                       # due finestre dello stesso verso si uniscono; verso opposto si compensa
    n = np.abs(net).sum(axis=0)
    W = np.where(n > 0, net / np.maximum(n, 1), 0.0)
    eq, P, flat, vivo = 1.0, np.zeros(len(FONDI)), False, True
    fine_giorno = np.ones(d.n); costi = 0.0; giri = 0; fondi_in_pos = 0
    forzate = 0; giorni_pos = np.zeros(d.n, bool); giro_turn = 0.0
    for s in range(S + 1):
        if s % 2 == 0 and s >= 2:                                   # chiusura del giorno s/2-1: costi del confine, poi si registra
            pass
        target = np.zeros(len(FONDI)) if s == S else W[:, s]
        if flat:
            if not target.any(): flat = False
            target = np.zeros(len(FONDI))
        delta = target - P
        if vivo and delta.any():
            turn = np.abs(delta).sum(); vend = np.clip(-delta, 0, None).sum()
            c = turn * (comm + scarto) + vend * TASSA_VENDITE
            eq *= (1 - c); costi += c * eq; giro_turn += turn
        P = target
        if s % 2 == 0 and s >= 2:
            fine_giorno[s // 2 - 1] = eq
        if s == S: break
        if not vivo: continue
        dd = s // 2
        if P.any(): giorni_pos[dd] = True
        r = float(P @ R[:, s])
        if s % 2 == 0:                                              # notte: interesse sui contanti non investiti e prestito dei corti
            lung = float(P[P > 0].sum()); corto = float(-P[P < 0].sum())
            r += cont.iloc[dd] * (1 - lung) - prestito / GIORNI * corto
        eq_pre = eq
        eq *= (1 + r)
        if eq <= 0:
            eq, vivo = 0.0, False; continue
        if s % 2 == 1 and P.any():                                  # margine alla chiusura: corti 30%, lunghi 25%
            ret = R[:, s]
            corto = float((-P[P < 0] * (1 + ret[P < 0])).sum()); lung = float((P[P > 0] * (1 + ret[P > 0])).sum())
            if eq < eq_pre * (MARGINE_CORTI * corto + MARGINE_LUNGHI * lung):
                flat = True; forzate += 1
    fine_giorno[d.n - 1] = eq
    ser = pd.Series(fine_giorno, index=d.idx)
    x = ser.pct_change().fillna(0.0)                          # conto a zero: resta a zero (0/0 -> 0)
    x = x.iloc[d.n0:]
    x.attrs.update({"costi": costi, "forzate": forzate, "giorni_in_posizione": int(giorni_pos[d.n0:].sum()), "turnover": giro_turn,
                    "finestre": len(fin)})
    return x


# ------------------------------------------------------------------ misure
def esame_var(d, x, spy=None):
    cont = d.cont.reindex(x.index)
    spy = d.spy.reindex(x.index) if spy is None else spy
    return E.esame(x, spy, contanti=cont)


def lordo_per_asta(d):
    """Rendimento lordo medio (punti base) per durata: dopo (chiusura t -> chiusura t+3) e prima (chiusura t-3 -> chiusura t), lungo il fondo."""
    righe = []
    for anni in sorted(FONDO_DI):
        g = d.aste[(d.aste["anni"] == anni) & ~d.aste["festivo"]]
        dopo, prima, k = [], [], 0
        for r in g.itertuples():
            t = r.t
            i = FONDI.index(r.fondo)
            if 2 * t - 4 < 2 * d.n0 or t + 3 > d.n - 1: continue
            dopo.append(float(np.prod(1 + d.R[i, 2 * t + 2:2 * t + 8]) - 1))
            prima.append(float(np.prod(1 + d.R[i, 2 * (t - 3) + 2:2 * t + 2]) - 1))
        righe.append({"anni": anni, "aste": len(dopo), "dopo_bp": 1e4 * np.mean(dopo), "prima_bp": 1e4 * np.mean(prima)})
    return pd.DataFrame(righe)


def per_anno_ecc(d, x):
    ec = x - d.cont.reindex(x.index)
    return {int(a): float(s.mean() * GIORNI) for a, s in ec.groupby(ec.index.year)}


def sharpe_ecc(d, x):
    return E.sharpe(x - d.cont.reindex(x.index))


def impronta(par):
    return hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=str(QUI)).stdout.strip()
    return f"{c} (codice della prova non committato)"


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo: w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


VARIANTI = {
    "V1": "dopo l'asta, tutte: lungo dalla chiusura di t alla chiusura di t+3",
    "V2": "prima e dopo: corto da t-3 a t, lungo da t a t+3",
    "V3": "solo aste lunghe (10, 20, 30 anni), come la V1",
    "V4": "come la V3 solo se debole (offerte/offerta sotto la media delle 8 prima); entrata apertura t+1, uscita chiusura t+3",
    "V5": "inventario dei grandi operatori: z>1 -> IEF dall'apertura del venerdi' dopo l'uscita, 5 giorni",
    "V6": "controllo date spostate: V3 con ogni finestra spostata di +10 giorni di borsa",
    "V7": "controllo a caso: stessi fondi, stessa lunghezza e numero di finestre della V3, date a caso senza asta (200 estrazioni)",
}


def main():
    RIS.mkdir(exist_ok=True)
    d = carica()
    vault.controlla_serie(d.ac)
    rng = np.random.default_rng(SEME)
    build = {"V1": lambda: f_v1(d), "V2": lambda: f_v2(d), "V3": lambda: f_v1(d, LUNGHE), "V4": lambda: f_v4(d), "V5": lambda: f_v5(d), "V6": lambda: f_v6(d)}
    serie, ex, wins = {}, {}, {}
    for v in ["V1", "V2", "V3", "V4", "V5", "V6"]:
        par = {"variante": v, "descrizione": VARIANTI[v], "commissione": COMM_MERCATO, "scarto": SCARTO, "prestito": PRESTITO, "seme": SEME}
        try:
            fin = taglia_finestre(d, build[v]()); wins[v] = fin
            x = simula(d, fin); serie[v] = x
            e = esame_var(d, x); ex[v] = e
        except Exception:
            registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 115, "variante": v,
                      "parametri": json.dumps(par, ensure_ascii=False), "impronta_parametri": impronta(par), "commit": commit(),
                      "commit_regole": COMMIT_REGOLE, "seme": SEME, "esito": "errore", "note": traceback.format_exc()[-400:].replace("\n", " | ")})
            raise
    # V7: controllo a caso
    sh7, serie7 = [], []
    for k in range(200):
        x7 = simula(d, taglia_finestre(d, f_v7(d, rng)))
        sh7.append(sharpe_ecc(d, x7)); serie7.append(x7.to_numpy())
    sh7 = np.array(sh7); x7m = pd.Series(np.mean(serie7, axis=0), index=serie["V3"].index)
    serie["V7"] = x7m
    pd.DataFrame({"estrazione": range(200), "sharpe_oltre_contanti": sh7}).to_csv(RIS / "v7_estrazioni.csv", index=False)
    sh3 = sharpe_ecc(d, serie["V3"]); p95 = float(np.percentile(sh7, 95)); sopra = float((sh7 < sh3).mean())
    sh_spy = E.sharpe(d.spy.reindex(serie["V3"].index) - d.cont.reindex(serie["V3"].index))
    cand = ["V1", "V2", "V3", "V4", "V5"]
    sr_c = [ex[v]["misure"]["sharpe"] for v in cand]
    lordo = lordo_per_asta(d); lordo.to_csv(RIS / "lordo_per_asta.csv", index=False)
    lordo_v3 = float(np.average(lordo[lordo["anni"].isin(LUNGHE)]["dopo_bp"], weights=lordo[lordo["anni"].isin(LUNGHE)]["aste"]))
    sett_v5 = int((d.pos["z"] > 1)[(d.pos["venerdi"] >= INIZIO)].sum())
    righe, accanto = [], {}
    for v in ["V1", "V2", "V3", "V4", "V5", "V6", "V7"]:
        x = serie[v]; e = ex.get(v) or esame_var(d, x)
        m = e["misure"]; iv = e["in_vigore"]; sp = e["confronto_spy"]
        spy_in = d.spy.reindex(x.index); inpos = (x - d.cont.reindex(x.index)).abs() > 1e-12
        nw = len(wins.get(v, [])) if v != "V7" else len(wins["V3"])
        extra = {}
        extra["giorni_in_posizione"] = int(x.attrs.get("giorni_in_posizione", int(inpos.sum()))) if v != "V7" else ""
        extra["finestre"] = nw; extra["giri_anno"] = round(nw / 9.0, 1)
        extra["beta_spy"] = float(np.cov(x - d.cont.reindex(x.index), spy_in - d.cont.reindex(x.index))[0, 1] / (spy_in - d.cont.reindex(x.index)).var())
        extra["spy_stessi_giorni_sharpe"] = E.sharpe((spy_in - d.cont.reindex(x.index))[inpos]) if inpos.sum() > 2 else ""
        extra["costo_medio_per_finestra_pct"] = 100 * x.attrs.get("costi", 0.0) / max(nw, 1) if v != "V7" else ""
        extra["forzate"] = x.attrs.get("forzate", 0)
        if v != "V7":
            mezzi = simula(d, wins[v], comm=COMM_LIMITE); extra["sharpe_meta_costi"] = sharpe_ecc(d, mezzi)
        x1, x2 = x[x.index.year <= 2019], x[x.index.year >= 2020]
        extra["sharpe_2016_2019"], extra["sharpe_2020_2024"] = sharpe_ecc(d, x1), sharpe_ecc(d, x2)
        extra["per_anno_oltre_contanti"] = per_anno_ecc(d, x)
        if v == "V2":
            sole = simula(d, [w for w in wins["V2"] if w[3] < 0]); extra["prima_da_sola_sharpe"] = sharpe_ecc(d, sole)
        if v in ("V1", "V2", "V3", "V4", "V5"):
            n_eff = iv["giorni_efficaci"]; p5 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_c, 5)
        else:
            p5 = ""
        neg = e["esame"]["anni_non_positivi"]
        motivi = list(e["esame"]["motivi"])
        if v == "V3" and not sh3 > p95: motivi.append(f"V3 non sopra il 95° percentile del controllo a caso ({sh3:.2f} contro {p95:.2f})")
        if v == "V3" and lordo_v3 < 14.0: motivi.append(f"guadagno lordo per asta lunga {lordo_v3:.1f} punti base sotto 14")
        if v == "V5" and sett_v5 < 10: motivi.append(f"V5: {sett_v5} settimane accese, meno di 10 (non misurabile, non e' bocciatura)")
        if v in ("V6", "V7"): esito = "controllo"
        else: esito = "promettente" if (e["esame"]["passa_esame_e_confronto"] and not [mm for mm in motivi if mm not in e["esame"]["motivi"]] ) else "non promettente"
        par = {"variante": v, "descrizione": VARIANTI[v], "commissione": COMM_MERCATO, "scarto": SCARTO, "prestito": PRESTITO, "seme": SEME}
        note = ("; ".join(motivi) + " | " if motivi else "") + f"spy_sharpe={sp['misure']['sharpe']:.2f}; spy_stessi_giorni={extra['spy_stessi_giorni_sharpe'] if extra['spy_stessi_giorni_sharpe']=='' else round(extra['spy_stessi_giorni_sharpe'],2)}; V7_p95={p95:.2f}"
        registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 115, "variante": v,
                  "parametri": json.dumps(par, ensure_ascii=False), "impronta_parametri": impronta(par),
                  "scala_di_tempo": "giorni di borsa; ordini alla chiusura (V1-V3, V6, V7) o all'apertura (V4 entrata, V5); 252 giorni l'anno",
                  "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME, "giorni": m["giorni"], "operazioni": nw,
                  "sharpe_oltre_contanti": round(m["sharpe"], 4), "annuo_composto_oltre_contanti": round(m["annuo_composto"], 5),
                  "discesa_max": round(m["discesa_max"], 4), "t_robusto": round(iv["t_robusto"], 3), "probabilita": round(iv["probabilita"], 4),
                  "prob_N5_nostre": round(p5, 4) if p5 != "" else "", "prob_battere_spy": round(sp["probabilita_di_battere_lo_spy"], 4),
                  "anni_non_positivi": ",".join(map(str, neg)), "esito": esito, "note": note})
        righe.append({"variante": v, "esito": esito, "sharpe": m["sharpe"], "t": iv["t_robusto"], "neg": neg, "spy_sharpe": sp["misure"]["sharpe"],
                      "annuo": m["annuo_composto"], "dd": m["discesa_max"], "finestre": nw, "motivi": motivi, "extra": extra, "p": iv["probabilita"],
                      "p_spy": sp["probabilita_di_battere_lo_spy"], "p5": p5})
        out = pd.DataFrame({"rendimento": x, "contanti": d.cont.reindex(x.index), "spy": spy_in})
        out.to_csv(RIS / f"serie_{v}.csv", float_format="%.8f")
    json.dump({"V7_p95": p95, "V3_sopra_quota_V7": sopra, "sharpe_V3": sh3, "lordo_V3_bp": lordo_v3, "settimane_V5": sett_v5, "spy_sharpe": sh_spy,
               "righe": righe, "aste_per_anno": d.aste[~d.aste['festivo']].groupby(d.aste["auction_date"].dt.year).size().to_dict(),
               "aste_festive": int(d.aste["festivo"].sum())}, open(RIS / "riepilogo.json", "w"), indent=1, default=str)
    for r in righe:
        print(f"{r['variante']} {r['esito']:<16} Sharpe {r['sharpe']:+.2f} t {r['t']:+.2f} anni neg {r['neg']} finestre {r['finestre']} annuo {r['annuo']:+.3%} dd {r['dd']:.1%}")
    print(f"SPY {sh_spy:.2f}; V3 {sh3:.2f} contro V7 p95 {p95:.2f}; lordo V3 {lordo_v3:.1f} bp; settimane V5 {sett_v5}")


if __name__ == "__main__":
    main()
