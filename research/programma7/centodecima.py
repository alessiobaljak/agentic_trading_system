"""Prova 172 (GH), CENTODECIMA.md + «Chiusura delle ambiguita'»: G1 su Hyperliquid (A) e meta' Binance meta' Hyperliquid (B).
Regole scritte e committate prima del calcolo (24ff780). Nessun parametro si cambia dopo aver visto i numeri.
Dati: solo quelli scaricati dalle prove 163 (centounesima_dati.py) e 172 (centodecima_dati.py). Deterministica; l'unico seme e'
quello del campionamento a blocchi (2026, solo descrittivo).

Uso: python3 -m research.programma7.centodecima
"""
from __future__ import annotations

import json
import math
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma7 import centodecima_dati as d172
from research.programma7 import centounesima_dati as d163
from research.src import prove

QUI = Path(__file__).parent
RIS = QUI / "risultati_centodecima"
ID = "centodecima"
DAY = 86_400_000
DAY0 = sc.giorno(2023, 3, 1)
NG = sc.giorno(2026, 11, 1) - DAY0                      # giorni 0..NG-1 (fino al 31 ottobre 2026: il caricatore della 163 taglia li')
FINE = sc.giorno(2026, 10, 5)                           # i giorni del conto vanno fino al 4 ottobre 2026 compreso
INIZIO_ESAME = sc.giorno(2024, 1, 1)                    # lunedi'
ULTIMO_LUNEDI = sc.giorno(2026, 9, 28)
COMM_H = 0.00045
SCARTO_SEVERO = 0.0005
VOLUME_MIN, STORIA_MIN, N_UNIVERSO = 1_000_000.0, 200, 100
MIN_MONETE, PRIMO_GIORNO_MONETE = 20, 40
COSTO_TRASF_FRAZIONE = 1.0 / 1000.0                     # 1 USDT su 1.000 USDT, ogni lunedi'
MAX_GIORNI_ARRESTO = 250
SEME = 2026


# ---------------------------------------------------------------------------------------------------------------- dati
def _righe_funding(f: Path) -> np.ndarray:
    st = json.loads(f.read_text())["righe"]
    return np.array(st, float).reshape(-1, 2) if st else np.zeros((0, 2))


def carica() -> dict:
    """Pannello di Hyperliquid: apertura, chiusura, volume in dollari (volume in monete x chiusura), funding del giorno di tenuta."""
    ab = d163.carica_ab()
    fonti = [(n, ab[n]["binance"], d163.DATI, bool(ab[n]["isDelisted"])) for n in ab]
    mancanti = []
    for n in d172.elenco():
        if d172.stato(n) == "completa":
            fonti.append((n, "", d172.DATI, None))
        else:
            mancanti.append(n)
    S = len(fonti)
    O = np.full((NG, S), np.nan); C = O.copy(); V = O.copy(); F = np.zeros((NG, S))
    t0 = DAY0 * DAY
    anomalie = {"candele_non_a_mezzanotte": 0, "funding_senza_candele": [], "candele_duplicate": 0}
    ultima = []
    for j, (n, _, base, _) in enumerate(fonti):
        c = np.array(json.loads((base / "hl_candele" / f"{n}_1d.json").read_text())["candele"], float).reshape(-1, 6)
        if len(c):
            anomalie["candele_non_a_mezzanotte"] += int(((c[:, 0] - t0) % DAY != 0).sum())
            k = ((c[:, 0] - t0) // DAY).astype(int)
            anomalie["candele_duplicate"] += int(len(k) - len(set(k.tolist())))
            ok = (k >= 0) & (k < NG)
            O[k[ok], j] = c[ok, 1]; C[k[ok], j] = c[ok, 4]; V[k[ok], j] = c[ok, 5] * c[ok, 4]
            ultima.append(int(k[ok].max()) if ok.any() else -1)
        else:
            ultima.append(-1)
        r = _righe_funding(base / "hl_funding" / f"{n}.json")
        if len(r):
            r = r[np.unique(r[:, 0], return_index=True)[1]]
            g = ((r[:, 0] // 60000).astype(np.int64) - 1) // 1440 - DAY0               # giorno di tenuta = (minuto - 1) // 1440
            ok = (g >= 0) & (g < NG)
            np.add.at(F[:, j], g[ok], r[ok, 1])
    sim = [s for _, s, _, _ in fonti]
    return {"open": O, "close": C, "quote_volume": V, "funding": F, "simboli": sim, "t0": DAY0, "nomi": [n for n, _, _, _ in fonti],
            "ultima": np.array(ultima), "mancanti": mancanti, "anomalie": anomalie, "n213": len(ab)}


# ---------------------------------------------------------------------------------------------------------------- motore (copie)
def universo_lunedi(pan: dict, m: int) -> tuple:
    """Copia di `terza.universo_lunedi` con 1 milione di dollari (le regole, chiusura punto 5); `seconda.VOLUME_MIN` non si tocca."""
    C, O, V = pan["close"], pan["open"], pan["quote_volume"]
    T, S = C.shape
    ok = np.isfinite(C)
    primo = np.where(ok.any(axis=0), ok.argmax(axis=0), T)
    fin = V[max(0, m - 30): m]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = np.nan_to_num(np.nanmedian(fin, axis=0), nan=0.0)
    amm = ok[m - 1] & (m - primo >= STORIA_MIN) & (med >= VOLUME_MIN) & np.isfinite(O[m]) & (np.nan_to_num(V[m - 1]) > 0)
    cand = np.flatnonzero(amm)
    scelte = cand[np.argsort(-med[cand], kind="stable")][:N_UNIVERSO]
    U = np.zeros(S, bool)
    U[scelte] = True
    return U, med


def pesi_banda(ct: np.ndarray, U: np.ndarray, sig: np.ndarray, min_monete: int = MIN_MONETE) -> np.ndarray:
    """Copia di `ventiquattresima.pesi_banda` con la soglia delle monete come parametro (con 20 e' identica)."""
    W, S = ct.shape
    out = np.zeros((W, S))
    lunghi, corti = set(), set()
    for k in range(W):
        idx = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < min_monete:
            lunghi, corti = set(), set()
            continue
        pr = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
        rango = dict(zip(idx.tolist(), pr))
        lunghi = {j for j in lunghi if rango.get(j, 0) >= 1 - vq.RESTA} | {j for j, p in rango.items() if p > 1 - vq.ENTRA}
        corti = {j for j in corti if rango.get(j, 1) <= vq.RESTA} | {j for j, p in rango.items() if p <= vq.ENTRA}
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1.0 / sig[k, lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def conto(Wt: np.ndarray, R: np.ndarray, F: np.ndarray, costo: np.ndarray) -> pd.DataFrame:
    """Copia di `terza.conto`; ``costo`` puo' essere un vettore (monete) o una matrice (giorni x monete): con il vettore e' identica."""
    Wn, S = Wt.shape
    R0 = np.nan_to_num(R)
    righe = []
    deriva = np.zeros(S)
    for w in range(Wn):
        x = Wt[w]
        cw = costo[w] if costo.ndim == 2 else costo
        d = np.abs(x - deriva)
        lordo_i = x * R0[w]
        fund_i = x * F[w]
        spesa_i = d * cw
        lordo, spese, fund = lordo_i.sum(), spesa_i.sum(), fund_i.sum()
        netto = lordo - spese - fund
        righe.append({"lordo": lordo, "spese": spese, "funding": fund, "netto": netto, "giro": d.sum(), "monete": int((x != 0).sum())})
        deriva = x * (1 + R0[w]) / (1 + netto) if 1 + netto > 0 else np.zeros(S)
    return pd.DataFrame(righe)


def lunedi_del_giorno(g) -> np.ndarray:
    g = np.asarray(g, dtype=np.int64)
    return g - ((g + 3) % 7)


# ---------------------------------------------------------------------------------------------------------------- preparazione
def prepara(pan: dict) -> dict:
    S = pan["close"].shape[1]
    primo_lun = int(sc.giorno(2023, 9, 4))
    assert (primo_lun + 3) % 7 == 0
    giorni = np.arange(primo_lun, FINE, dtype=np.int64)
    idx = giorni - DAY0
    lun = giorni[(giorni + 3) % 7 == 0]
    Uw = np.zeros((len(lun), S), bool); med = np.zeros((len(lun), S))
    for k, g in enumerate(lun):
        Uw[k], med[k] = universo_lunedi(pan, int(g - DAY0))
    pos = np.searchsorted(lun, lunedi_del_giorno(giorni))
    O, C, V = pan["open"], pan["close"], pan["quote_volume"]
    ok_d = np.isfinite(O[idx]) & np.isfinite(C[idx - 1]) & (np.nan_to_num(V[idx - 1]) > 0)
    Ud = Uw[pos] & ok_d
    sig = ot.sigma_30(pan, idx)
    ct = np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan)
    valide = (Ud & np.isfinite(ct) & np.isfinite(sig) & (sig > 0)).sum(axis=1)
    primo = int(np.flatnonzero(valide >= PRIMO_GIORNO_MONETE)[0])
    return {"giorni": giorni, "idx": idx, "lun": lun, "Uw": Uw, "med": med, "pos": pos, "Ud": Ud, "sig": sig, "ct": ct, "valide": valide,
            "primo": primo}


def costi_base(pan: dict) -> np.ndarray:
    return np.array([COMM_H + m5.scarto(s) for s in pan["simboli"]])      # simbolo vuoto (le 22 senza abbinato): 0,02%


def costi_severi(pan: dict, P: dict) -> np.ndarray:
    """0,05% di scarto fuori dalle 30 monete con la mediana del volume a 30 giorni piu' alta nell'universo del lunedi'."""
    base = costi_base(pan)
    out = np.tile(base, (len(P["giorni"]), 1))
    for k in range(len(P["lun"])):
        U = P["Uw"][k]
        c = np.flatnonzero(U)
        top = c[np.argsort(-P["med"][k][c], kind="stable")][:30]
        fuori = U.copy(); fuori[top] = False
        for g in np.flatnonzero(P["pos"] == k):
            out[g, fuori] = COMM_H + SCARTO_SEVERO
    return out


def simula(pan: dict, P: dict, costo: np.ndarray, min_monete: int = MIN_MONETE) -> pd.DataFrame:
    a = P["primo"]
    Ud, sig, ct = P["Ud"][a:], P["sig"][a:], P["ct"][a:]
    giorni, idx = P["giorni"][a:], P["idx"][a:]
    W = pesi_banda(ct, Ud, sig, min_monete)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    c = costo[a:] if costo.ndim == 2 else costo
    d = conto(W, R, F, c)
    d.index = giorni
    d["valide"] = P["valide"][a:]
    return d


def settimanale(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby(lunedi_del_giorno(d.index.to_numpy()))
    w = pd.DataFrame({"netto": g["netto"].sum(), "lordo": g["lordo"].sum(), "spese": g["spese"].sum(), "funding": g["funding"].sum(),
                      "giro": g["giro"].sum(), "monete": g["monete"].max()})
    w.index.name = "settimana"
    return w


def esame_serie(w: pd.DataFrame) -> pd.DataFrame:
    """Le settimane dell'esame: dal 1 gennaio 2024 all'ultimo lunedi' prima del 5 ottobre 2026 (144); una settimana mancante vale zero."""
    ind = np.arange(INIZIO_ESAME, ULTIMO_LUNEDI + 1, 7)
    return w.reindex(ind).fillna(0.0).astype({"monete": int})


def misure(s: pd.Series) -> dict:
    n = te.numeri_settimana(s)
    n["per_anno"] = ast.per_anno(s)
    n["per_anno_composto"] = ast.per_anno_composto(s)
    return n


def sharpe_diff_blocchi(a: np.ndarray, b: np.ndarray, blocco: int = 4, n: int = 5000) -> dict:
    """Differenza di Sharpe (b meno a) con il campionamento a blocchi circolari di 4 settimane, seme 2026; solo descrittivo."""
    rng = np.random.default_rng(SEME)
    T = len(a); k = int(math.ceil(T / blocco))
    ea, eb = np.concatenate([a, a[:blocco]]), np.concatenate([b, b[:blocco]])
    sh = lambda x: x.mean() / x.std(ddof=1) * math.sqrt(52)  # noqa: E731
    dif = np.empty(n)
    for i in range(n):
        ix = (rng.integers(0, T, k)[:, None] + np.arange(blocco)[None, :]).ravel()[:T]
        dif[i] = sh(eb[ix]) - sh(ea[ix])
    return {"differenza": float(sh(b) - sh(a)), "basso": float(np.percentile(dif, 2.5)), "alto": float(np.percentile(dif, 97.5)), "seme": SEME}


def pc(x):
    return f"{100 * x:+.1f}%"


# ---------------------------------------------------------------------------------------------------------------- esecuzione
def esegui(log=print) -> dict:
    RIS.mkdir(exist_ok=True)
    pan = carica()
    P = prepara(pan)
    out = {"monete_in_dati": len(pan["nomi"]), "monete_abbinate": pan["n213"], "monete_senza_abbinato_scaricate": len(pan["nomi"]) - pan["n213"],
           "non_scaricate": pan["mancanti"], "anomalie_dati": pan["anomalie"]}
    gi = P["giorni"]
    a = P["primo"]
    out["primo_giorno_di_decisione"] = sc.data(int(gi[a]))
    esame_g = gi >= INIZIO_ESAME
    anni = pd.to_datetime(gi * 86400, unit="s").year
    val = P["valide"]
    out["monete_valide"] = {"per_anno": {int(y): {"giorni": int(((anni == y) & esame_g).sum()), "mediana": float(np.median(val[(anni == y) & esame_g])),
                                                    "minimo": int(val[(anni == y) & esame_g].min()), "massimo": int(val[(anni == y) & esame_g].max())}
                                          for y in sorted(set(anni[esame_g]))},
                            "giorni_con_20_39": int((esame_g & (val >= 20) & (val < 40)).sum()),
                            "giorni_con_meno_di_20": int((esame_g & (val < 20)).sum()),
                            "ultimo_giorno_con_20_39": sc.data(int(gi[esame_g & (val >= 20) & (val < 40)].max())) if (esame_g & (val >= 20) & (val < 40)).any() else None,
                            "lunedi_con_20_39": int(((val[(gi + 3) % 7 == 0] >= 20) & (val[(gi + 3) % 7 == 0] < 40) & esame_g[(gi + 3) % 7 == 0]).sum()),
                            "giorni_dell_esame": int(esame_g.sum()), "massimo": int(val[esame_g].max())}
    if out["monete_valide"]["giorni_dell_esame"] < MAX_GIORNI_ARRESTO:
        prove.registra(ID, "A", {}, "giornaliera", out["monete_valide"]["giorni_dell_esame"], {}, "fermata", "campione piccolo: regola di arresto (sotto 250 giorni)", seme=SEME)
        return out
    costo = costi_base(pan)
    # controllo di fedelta' delle copie: con 20 monete e costi a vettore sono identiche ai pezzi di G1
    Wc = pesi_banda(P["ct"][a:a + 400], P["Ud"][a:a + 400], P["sig"][a:a + 400])
    assert np.array_equal(Wc, vq.pesi_banda(P["ct"][a:a + 400], P["Ud"][a:a + 400], P["sig"][a:a + 400])), "pesi_banda copiata diversa"
    R4 = sc.rendimenti(pan)[P["idx"][a:a + 400]]; F4 = np.nan_to_num(pan["funding"][P["idx"][a:a + 400]])
    assert np.allclose(conto(Wc, R4, F4, costo)["netto"].to_numpy(), te.conto(Wc, R4, F4, costo)["netto"].to_numpy()), "conto copiato diverso"
    parametri = {"giorni": "ogni giorno 00:00 UTC", "segnale": "meno funding 7 giorni", "banda": "20/40", "volatilita": "30 giorni", "universo": "100, mediana 30 giorni >= 1 milione, storia 200 giorni",
                 "monete_minime": MIN_MONETE, "primo_giorno_con": PRIMO_GIORNO_MONETE, "commissione": "0,045% a mercato", "scarto": "0,01% BTC ETH SOL, 0,02% altre",
                 "esame_dal": "2024-01-01", "esame_al": "2026-09-28 (settimana)", "monete_in_dati": len(pan["nomi"])}
    scala = "giornaliera (decisione ogni giorno), esame sulle settimane lunedi-domenica"
    d_A = simula(pan, P, costo)
    d_ferma = simula(pan, P, costo, min_monete=PRIMO_GIORNO_MONETE)
    d_sev = simula(pan, P, costi_severi(pan, P))
    w_all = settimanale(d_A)
    wA = esame_serie(w_all)
    wF, wS = esame_serie(settimanale(d_ferma)), esame_serie(settimanale(d_sev))
    d_A.assign(giorno=d_A.index).to_csv(RIS / "giorni_A_completo.csv.gz")
    w_all.to_csv(RIS / "settimane_A_con_riscaldamento.csv.gz")
    wA.to_csv(RIS / "settimane_A.csv.gz")
    # G1 su Binance sulle stesse 144 settimane
    g1 = pd.read_csv(QUI / "risultati_prima" / "settimane_G1.csv.gz", index_col=0).reindex(wA.index)
    g1m = pd.read_csv(QUI / "risultati_prima" / "settimane_G1_mercato.csv.gz", index_col=0).reindex(wA.index)
    assert g1["netto"].notna().all() and len(g1) == 144, "G1 non copre le 144 settimane"
    wB = pd.DataFrame({"netto": 0.5 * g1["netto"] + 0.5 * wA["netto"] - COSTO_TRASF_FRAZIONE}, index=wA.index)
    wB["spese"] = 0.5 * g1["spese"] + 0.5 * wA["spese"] + COSTO_TRASF_FRAZIONE
    wB["funding"] = 0.5 * g1["funding"] + 0.5 * wA["funding"]
    wB.index.name = "settimana"
    wBsc = pd.DataFrame({"netto": wB["netto"] + COSTO_TRASF_FRAZIONE}, index=wA.index)
    wB.to_csv(RIS / "settimane_B.csv.gz")
    # l'esame
    es = ast.esame({"172 A": wA["netto"], "172 B": wB["netto"]}, ["172 A", "172 B"])
    out["gruppi_mazzo"] = {"serie": es["in_vigore"]["serie"], "famiglie": es["in_vigore"]["famiglie"], "in_v": es["in_vigore"]["in_v"],
                           "deviazione_v": es["in_vigore"]["deviazione_v"], "regola_di_prima_famiglie": es["non_ufficiali"]["regola_fino_al_27_novembre"]["famiglie"]}
    m = {"A": misure(wA["netto"]), "B": misure(wB["netto"]), "G1_limite": misure(g1["netto"]), "G1_mercato": misure(g1m["netto"]),
         "A_ferma_20_39": misure(wF["netto"]), "A_scarto_severo": misure(wS["netto"]), "B_senza_costo_spostamento": misure(wBsc["netto"])}
    ev = {}
    for v in ("A", "B"):
        c = es["candidate"][f"172 {v}"]
        ev[v] = {"gruppo": c["gruppo"], "in_vigore": c["in_vigore"], "regola_di_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"],
                 "controllo_13_ritardi": c["non_ufficiali"]["controllo_13_ritardi"],
                 "per_anno_composto": c["non_ufficiali"].get("per_anno_composto")}
    out["misure"], out["esame"] = m, ev
    # tre condizioni di B contro G1 (stesse 144 settimane)
    mb, mg = m["B"], m["G1_limite"]
    peggior = min(mb["per_anno"][y] - mg["per_anno"][y] for y in mg["per_anno"])
    out["B_contro_G1"] = {"sharpe_B": mb["sharpe"], "sharpe_G1": mg["sharpe"], "condizione_sharpe": bool(mb["sharpe"] > mg["sharpe"]),
                          "discesa_B": mb["discesa_max"], "discesa_G1": mg["discesa_max"], "condizione_discesa": bool(mb["discesa_max"] > mg["discesa_max"]),
                          "differenza_per_anno_B_meno_G1": {y: mb["per_anno"][y] - mg["per_anno"][y] for y in mg["per_anno"]},
                          "peggior_differenza_anno": float(peggior), "condizione_anni": bool(peggior >= -0.05),
                          "differenza_sharpe_bootstrap": sharpe_diff_blocchi(g1["netto"].to_numpy(), wB["netto"].to_numpy())}
    out["B_contro_G1"]["migliora_la_strada"] = bool(out["B_contro_G1"]["condizione_sharpe"] and out["B_contro_G1"]["condizione_discesa"] and out["B_contro_G1"]["condizione_anni"])
    gm = pd.concat([wA["netto"], g1["netto"], g1m["netto"]], axis=1).corr()
    out["correlazione_settimanale"] = {"A_G1_limite": float(gm.iloc[0, 1]), "A_G1_mercato": float(gm.iloc[0, 2])}
    mese = lambda s: ((1 + s).groupby(pd.to_datetime(s.index.to_numpy() * 86400, unit="s").to_period("M")).prod() - 1).min()  # noqa: E731
    out["peggiori"] = {k: {"settimana": float(s.min()), "mese": float(mese(s))} for k, s in (("A", wA["netto"]), ("B", wB["netto"]), ("G1", g1["netto"]))}
    dA = d_A[d_A.index >= INIZIO_ESAME]
    out["A_giornaliero"] = {"giorni": int(len(dA)), "sharpe_365": float(dA["netto"].mean() / dA["netto"].std(ddof=1) * math.sqrt(365)),
                            "costo_medio_annuo": float(dA["spese"].mean() * 365), "funding_annuo": float(-dA["funding"].mean() * 365),
                            "prezzo_annuo": float(dA["lordo"].mean() * 365), "giro_annuo": float(dA["giro"].mean() * 365),
                            "peggior_giorno": float(dA["netto"].min()), "monete_in_posizione_medie": float(dA["monete"].mean()),
                            "giorni_fermi": int((dA["monete"] == 0).sum()), "primo_giorno_esame": sc.data(int(dA.index[0]))}
    out["B_costo_medio_annuo"] = float(wB["spese"].mean() * 52)
    out["G1_costo_medio_annuo"] = float(g1["spese"].mean() * 52)
    # anomalie: rendimenti estremi delle monete
    R = sc.rendimenti(pan)
    ixe = np.flatnonzero((np.abs(R) > 0.5).any(axis=1) & (np.arange(R.shape[0]) + DAY0 >= INIZIO_ESAME))
    out["anomalie_dati"]["rendimenti_giornalieri_oltre_50pc_dal_2024"] = int((np.abs(R[ixe]) > 0.5).sum())
    (RIS / "esame.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    # registro delle varianti
    def reg(vid, w, nn, esito, note, giorni):
        prove.registra(ID, vid, parametri | {"variante": vid}, scala, giorni,
                       {"annuo": nn["annuo"], "per_anno": nn["per_anno"], "sharpe_52": nn["sharpe"], "discesa": nn["discesa_max"], "settimane": nn["settimane"]},
                       esito, note, seme=SEME)
    for v in ("A", "B"):
        e = ev[v]["in_vigore"]; mm = m[v]
        reg(v, None, mm, e["esito"], f"in vigore: prob {e['probabilita']:.3f} t robusto {e['t']:.2f} sett.eff {e['settimane_efficaci']:.0f}; regola di prima: {ev[v]['regola_di_prima']['esito']} prob {ev[v]['regola_di_prima']['probabilita']:.3f}",
            int(out["A_giornaliero"]["giorni"]) if v == "A" else mm["settimane"] * 7)
    reg("A_controllo_ferma_20_39", None, m["A_ferma_20_39"], "controllo, non conta", "strategia ferma nei giorni con meno di 40 monete valide", int(len(d_ferma)))
    reg("A_controllo_scarto_severo", None, m["A_scarto_severo"], "controllo, non conta", "scarto 0,05% fuori dalle 30 monete piu' scambiate", int(len(d_sev)))
    reg("B_controllo_senza_costo_spostamento", None, m["B_senza_costo_spostamento"], "controllo, non conta", "B senza 1 USDT ogni lunedi'", 144 * 7)
    b = out["B_contro_G1"]
    for v in ("A", "B"):
        x = ev[v]["in_vigore"]; mm = m[v]
        log(f"{v}: annuo {pc(mm['annuo'])} anni {{{', '.join(f'{k}: {pc(a_)}' for k, a_ in mm['per_anno'].items())}}} Sharpe {mm['sharpe']:.2f} disc {pc(mm['discesa_max'])} "
            f"t {x['t_semplice']:.2f} robusto {x['t']:.2f} eff {x['settimane_efficaci']:.0f} prob {x['probabilita']:.3f} (prima {ev[v]['regola_di_prima']['probabilita']:.3f}) -> {x['esito']}")
    log(f"G1 stesse settimane: Sharpe {mg['sharpe']:.2f} disc {pc(mg['discesa_max'])} anni {mg['per_anno']}; B migliora: {b['migliora_la_strada']}")
    return out


if __name__ == "__main__":
    try:
        esegui()
    except Exception:  # noqa: BLE001
        prove.registra(ID, "ERRORE", {}, "giornaliera", 0, {}, "errore", traceback.format_exc()[-300:], seme=SEME)
        raise
