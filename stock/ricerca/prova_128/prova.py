"""Prova 128: gli acquisti dei dirigenti (OpenInsider) sopra lo SPY. Regole: REGOLE.md (con i chiarimenti del 22 dicembre);
letture: AMBIGUITA.md. Nessun dato dopo il 31/12/2024.
Lanciare dalla radice (dopo scarica.py, scarica_prezzi.py, scarica_entita.py):
    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.prova [--senza-registro]"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_128 import scarica_entita as SE

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
DATI, RIS, REGISTRO = QUI / "dati", QUI / "risultati", QUI / "varianti.csv"
INIZIO = "2016-01-04"
GIORNI, MAX_POS, BUCO = 252, 30, 10
SEME, N_CASO, SPOSTA = 128, 200, 63
DEBITO, PRESTITO, SEC = 0.0675 / 360, 0.03 / 360, 0.206e-4 / 1.0
SEC = 0.0000206                      # 0,00206% sulle vendite
SC_ETF, SC_LIQUIDO, SC_PICCOLO, SOGLIA_LIQUIDO = 0.0002, 0.0005, 0.0015, 1e7
# V: segnale, H, L = gamba dei dirigenti, sopra = SPY 100% e IWM corto di L
VARIANTI = {"V1": ("GRUPPO", 63, 1.0, False, False), "V2": ("GRUPPO", 63, 1.5, False, False), "V3": ("GRUPPO", 63, 0.4, True, False),
            "V4": ("CAPO", 63, 0.4, True, False), "V5": ("GRUPPO", 126, 0.4, True, False), "V6": ("GRUPPO", 63, 0.4, True, True)}
PROMOSSE = [13, 20, 50, 56, 88, 96, 116]


# ------------------------------------------------------------------------------------------------ dati
def fine_tratti(C: np.ndarray) -> np.ndarray:
    """Per ogni giorno con una barra, l'ultimo giorno dello stesso tratto continuo (buchi fino a 10 giorni di borsa); -1 altrove."""
    fine = np.full(C.shape, -1, np.int32)
    for j in range(C.shape[1]):
        v = np.flatnonzero(~np.isnan(C[:, j]))
        if not len(v):
            continue
        tagli = np.flatnonzero(np.diff(v) > BUCO + 1)
        for a, b in zip(np.r_[0, tagli + 1], np.r_[tagli, len(v) - 1]):
            fine[v[a]:v[b] + 1, j] = v[b]
    return fine


class Mercato:
    """Matrici giorni x titoli: prezzo rettificato, rendimento, mediana a 20 giorni dei controvalori, ammissibile, fine del tratto."""

    def __init__(self, cal, adj: pd.DataFrame, raw: pd.DataFrame, extra: pd.DataFrame):
        """adj, raw, vol sono DataFrame data x chiave; extra = SPY e IWM rettificati (ultime due colonne dei rendimenti)."""
        self.cal = cal
        self.nomi = list(adj.columns)
        C = adj.reindex(cal).to_numpy(float).copy()
        prezzo = raw["chiusura"].reindex(index=cal, columns=self.nomi).astype(float)
        volume = raw["volume"].reindex(index=cal, columns=self.nomi).astype(float).to_numpy()
        # controllo delle serie (buchi): una barra senza scambi non e' un prezzo (titoli fermi o simbolo gia' cambiato)
        self.barre_senza_scambi = int((volume == 0).sum())
        C[volume == 0] = np.nan
        # controllo delle serie (frazionamenti): rettificato oltre il 50% in un giorno con il non rettificato entro il 25% =
        # rettifica sbagliata; il passato di quel titolo si riallinea, cosi' il giorno rende come il non rettificato
        P = pd.DataFrame(np.where(np.isnan(C), np.nan, prezzo.to_numpy())).ffill(limit=BUCO).to_numpy()
        F = pd.DataFrame(C).ffill(limit=BUCO).to_numpy()
        ra, rr = F[1:] / F[:-1] - 1, P[1:] / P[:-1] - 1
        male = np.argwhere((np.abs(ra) > 0.5) & (np.abs(rr) < 0.25))
        self.rettifiche_corrette = []
        for t0, j in male:
            t = t0 + 1
            C[:t, j] *= (1 + ra[t0, j]) / (1 + rr[t0, j])
            self.rettifiche_corrette.append((self.nomi[j], str(cal[t].date()), round(float(ra[t0, j]), 3), round(float(rr[t0, j]), 3)))
        dollari = (raw["chiusura"].astype(float) * raw["volume"].astype(float)).reindex(index=cal, columns=self.nomi)
        med = dollari.rolling(20, min_periods=20).median()
        self.med = med.to_numpy(float)
        self.ok = ((prezzo >= 5) & (med >= 2e6)).to_numpy(bool)
        self.fine = fine_tratti(C)
        self.C = pd.DataFrame(C).ffill(limit=BUCO).to_numpy(float)
        tutti = np.c_[self.C, extra[["SPY", "IWM"]].reindex(cal).to_numpy(float)]
        r = np.zeros_like(tutti)
        r[1:] = tutti[1:] / tutti[:-1] - 1
        self.r = np.nan_to_num(r, posinf=0.0, neginf=0.0)
        n = len(self.nomi)
        self.i_spy, self.i_iwm = n, n + 1
        self.costo = np.where(np.nan_to_num(pd.DataFrame(self.med).ffill().to_numpy()) >= SOGLIA_LIQUIDO, SC_LIQUIDO, SC_PICCOLO)


def larga(f: pd.DataFrame, col: str) -> pd.DataFrame:
    x = f.pivot_table(index="data", columns="simbolo", values=col, aggfunc="last")
    x.index = pd.to_datetime(x.index)
    return x


def mercato_a_caso(cal, extra):
    a = SE.leggi(DATI / "tutti_all.csv.gz")
    b = SE.leggi(DATI / "tutti_raw.csv.gz")
    adj = larga(a[~a["simbolo"].isin(["SPY", "IWM"])], "chiusura")
    b = b[b["simbolo"].isin(adj.columns)]
    raw = pd.concat({"chiusura": larga(b, "chiusura"), "volume": larga(b, "volume")}, axis=1)
    return Mercato(cal, adj, raw, extra)


def calendario():
    a = SE.leggi(DATI / "tutti_all.csv.gz")
    x = larga(a[a["simbolo"].isin(["SPY", "IWM"])], "chiusura")
    x = x[(x.index >= INIZIO) & (x.index <= vault.FINE_SVILUPPO)]
    x = x[x["SPY"].notna()]
    vault.controlla_serie(x, prova=128)
    return x.index, x


def mercato_eventi(cal, extra):
    """Sceglie per ogni (simbolo, anno) la serie (asof 30/6 o la seconda passata), controlla il prezzo del modulo, unisce gli anni
    dello stesso titolo. Torna (Mercato, eventi con la colonna `j` e lo stato)."""
    e = pd.read_csv(DATI / "eventi.csv.gz", parse_dates=["giorno", "fd", "data_op"], dtype={"simbolo": str}, keep_default_na=False,
                    na_values={"prezzo_modulo": [""]})
    e["anno"] = e["giorno"].dt.year
    rip = {a: SE.leggi(DATI / f"rip_{a}.csv.gz") for a in ("raw", "all")}
    entita: dict[str, list] = {}           # simbolo -> [[adj Series, raw DataFrame]]
    e["stato"], e["j"], e["passata"] = "", "", 1
    for y in range(2016, 2025):
        g = e[e["anno"] == y]
        if not len(g):
            continue
        raw = SE.leggi(DATI / f"ev_{y}_raw.csv.gz")
        adj = SE.leggi(DATI / f"ev_{y}_all.csv.gz")
        r2, a2 = rip["raw"][rip["raw"]["anno"] == y], rip["all"][rip["all"]["anno"] == y]

        def valuta(barre):
            q = SE.rapporto_prezzo(g, barre)
            st = np.where((q >= 0.5) & (q <= 2.0), "ok", np.where(np.isnan(q), "senza_prezzo", "prezzo_diverso"))
            # prima del 2016 Alpaca non ha barre: non si può controllare, vale se la serie c'è
            vecchio = (g["data_op"] < "2016-01-11").to_numpy() & np.isnan(q) & g["simbolo"].isin(barre["simbolo"]).to_numpy()
            return pd.Series(np.where(vecchio, "ok", st), index=g.index)

        s1 = valuta(raw)
        s2 = valuta(r2[["simbolo", "data", "chiusura"]]) if len(r2) else pd.Series("senza_prezzo", index=g.index)
        buoni = pd.DataFrame({"s": g["simbolo"], "a": s1 == "ok", "b": s2 == "ok"}).groupby("s")[["a", "b"]].sum()
        seconda = set(buoni.index[buoni["b"] > buoni["a"]])
        st = s1.where(~g["simbolo"].isin(seconda), s2)
        e.loc[g.index, "stato"] = st
        e.loc[g.index, "passata"] = np.where(g["simbolo"].isin(seconda), 2, 1)
        R1, A1 = dict(tuple(raw.groupby("simbolo"))), dict(tuple(adj.groupby("simbolo")))
        R2, A2 = dict(tuple(r2.groupby("simbolo"))), dict(tuple(a2.groupby("simbolo")))
        for s, idx in g[st == "ok"].groupby("simbolo").groups.items():
            R, A = (R2, A2) if s in seconda else (R1, A1)
            a = A[s].set_index("data")["chiusura"].astype(float)
            r = R[s].set_index("data")[["chiusura", "volume"]]
            lista = entita.setdefault(s, [])
            for k, (a0, r0) in enumerate(lista):
                com = a0.index.intersection(a.index)
                if len(com) and np.median(np.abs(a.loc[com] / a0.loc[com] - 1)) < 0.005:
                    lista[k] = [a0.combine_first(a), r0.combine_first(r)]
                    break
            else:
                k = len(lista)
                lista.append([a, r])
            e.loc[idx, "j"] = f"{s}#{k}"
    adj, prez, vol = {}, {}, {}
    for s, lista in entita.items():
        for k, (a, r) in enumerate(lista):
            adj[f"{s}#{k}"], prez[f"{s}#{k}"], vol[f"{s}#{k}"] = a, r["chiusura"], r["volume"]
    def tabella(d):
        x = pd.DataFrame(d)
        x.index = pd.to_datetime(x.index)
        return x.sort_index()
    adj = tabella(adj)
    raw = pd.concat({"chiusura": tabella(prez), "volume": tabella(vol)}, axis=1)
    return Mercato(cal, adj, raw, extra), e


def prepara_eventi(M: Mercato, e: pd.DataFrame) -> pd.DataFrame:
    """Indici di calendario: i = ultima chiusura nota al deposito, e = giorno dell'ordine, ip = ultimo giorno prima del deposito."""
    x = e[(e["stato"] == "ok") & (e["giorno"] >= INIZIO)].copy()
    cal = M.cal
    x["col"] = pd.Index(M.nomi).get_indexer(x["j"])
    x["i"] = cal.searchsorted(x["giorno"].to_numpy(), side="right") - 1
    x["e"] = x["i"] + 1
    x["ip"] = cal.searchsorted(x["giorno"].to_numpy(), side="left") - 1
    return x[(x["col"] >= 0) & (x["i"] >= 0) & (x["e"] < len(cal))]


def candidati(M: Mercato, ev: pd.DataFrame, segnale: str, sceso: bool = False, sposta: int = 0) -> pd.DataFrame:
    x = ev[ev["segnale"] == segnale].copy()
    x["i"] += sposta
    x["e"] += sposta
    x = x[x["e"] < len(M.cal)]
    i, e_, col, ip = x["i"].to_numpy(), x["e"].to_numpy(), x["col"].to_numpy(), x["ip"].to_numpy()
    tieni = M.ok[i, col] & (M.fine[e_, col] >= 0)
    if sceso:
        prima = np.where(ip >= 63, M.C[np.maximum(ip, 0), col] / M.C[np.maximum(ip - 63, 0), col] - 1, np.nan)
        tieni &= np.nan_to_num(prima, nan=0.0) <= -0.20
    return x[tieni]


# ------------------------------------------------------------------------------------------------ scelta (lettura B)
def scegli(M: Mercato, c: pd.DataFrame, H: int):
    """Tetto all'ingresso. Torna: tenuti[t] (colonne dopo la chiusura di t), ingressi [col, e, uscita, sparito], conteggi."""
    T = len(M.cal)
    per_giorno: dict[int, list] = {}
    g = c.sort_values(["fd", "valore"], ascending=False, kind="stable")
    for t, col, fd, val in zip(g["e"], g["col"], g["fd"], g["valore"]):
        per_giorno.setdefault(int(t), []).append(int(col))
    aperte: dict[int, list] = {}
    tenuti, ingressi = [], []
    presi = persi = allungati = 0

    def uscita(col, t):
        f = int(M.fine[t, col])
        return (f, f < T - 1) if f < t + H else (t + H, False)

    for t in range(T):
        oggi = list(dict.fromkeys(per_giorno.get(t, [])))        # già in ordine: deposito più recente, poi valore
        for col in oggi:
            if col in aperte and M.fine[t, col] >= 0:
                u, sp = uscita(col, t)
                if u > aperte[col][2]:
                    aperte[col][2], aperte[col][3] = u, sp
                    allungati += 1
        for col in [k for k, p in aperte.items() if p[2] <= t]:
            ingressi.append(aperte.pop(col))
        for col in oggi:
            if col in aperte:
                continue
            u, sp = uscita(col, t)
            if u <= t:
                continue
            if len(aperte) < MAX_POS:
                aperte[col] = [col, t, u, sp]
                presi += 1
            else:
                persi += 1
        tenuti.append(np.array(list(aperte), int))
    ingressi += list(aperte.values())
    return tenuti, ingressi, {"presi": presi, "scartati": persi, "allungati": allungati}


# ------------------------------------------------------------------------------------------------ conto
def simula(M: Mercato, tenuti, L: float, spy: float, corto_iwm: float, cs: float = 1.0, compensato: bool = False,
           spariti=None, senza_costi: bool = False):
    """Conto giornaliero a pesi fissi. L = gamba dei titoli (posti vuoti in IWM), spy = quota di SPY, corto_iwm = IWM venduto.
    Costi addebitati il giorno dell'ordine; debito e prestito sui giorni di calendario."""
    T = len(M.cal)
    giorni = np.r_[0, np.diff(M.cal.values).astype("timedelta64[D]").astype(int)]
    x = np.zeros(T); costo = np.zeros(T); debito = np.zeros(T); prestito = np.zeros(T); margine = 0; lordo_max = 0.0
    idx, w = np.zeros(0, int), np.zeros(0)
    scratch = np.zeros(M.r.shape[1])
    iwm, isp = M.i_iwm, M.i_spy
    for t in range(T):
        r = M.r[t, idx].copy()
        if spariti and t in spariti:
            r[np.isin(idx, spariti[t])] = (1 + r[np.isin(idx, spariti[t])]) * 0.7 - 1
        lunghi, corti = w[w > 0].sum(), -w[w < 0].sum()
        debito[t] = max(0.0, lunghi - 1 - (corti if compensato else 0.0)) * DEBITO * giorni[t]
        prestito[t] = corti * PRESTITO * giorni[t]
        lordo = float(w @ r) - debito[t] - prestito[t]
        dopo = w * (1 + r)
        if (1 + lordo) < 0.25 * dopo[dopo > 0].sum() + 0.30 * (-dopo[dopo < 0].sum()) - 1e-12:
            margine += 1
        deriva = dopo / (1 + lordo)
        # obiettivo alla chiusura di t
        tn = tenuti[t]
        netto_iwm = (MAX_POS - len(tn)) / MAX_POS * L - corto_iwm
        nidx = np.r_[tn, iwm, isp].astype(int)
        nw = np.r_[np.full(len(tn), L / MAX_POS), netto_iwm, spy]
        scratch[nidx] += nw
        scratch[idx] -= deriva
        u = np.union1d(nidx, idx)
        d = scratch[u]
        scratch[u] = 0.0
        sc = np.where(u >= iwm - 1, SC_ETF, 0.0)
        az = u < isp
        sc[~az] = SC_ETF
        sc[az] = M.costo[max(t - 1, 0), u[az]]
        if not senza_costi:
            costo[t] = float(np.abs(d) @ sc) * cs + float(np.clip(-d, 0, None).sum()) * SEC
        x[t] = lordo - costo[t]
        lordo_max = max(lordo_max, float(np.abs(nw).sum()))
        idx, w = nidx, nw
    return {"x": x, "costo": costo, "debito": debito, "prestito": prestito, "margine": margine, "lordo_max": lordo_max}


def variante(M, ev, v, H=None, sposta=0):
    seg, h, L, sopra, sceso = VARIANTI[v]
    c = candidati(M, ev, seg, sceso, sposta)
    tenuti, ingressi, conti = scegli(M, c, H or h)
    return tenuti, ingressi, conti, len(c)


def pesi(v):
    _, _, L, sopra, _ = VARIANTI[v]
    return (L, 1.0 if sopra else 0.0, L if sopra else 0.0)


def giorni_spariti(ingressi):
    out: dict[int, list] = {}
    for col, e, u, sp in ingressi:
        if sp:
            out.setdefault(u, []).append(col)
    return out


# ------------------------------------------------------------------------------------------------ misure
def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.cumprod(1 + np.asarray(x))
    return float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def misure(x, spy, c, idx):
    xs, ss = pd.Series(x, index=idx), pd.Series(spy, index=idx)
    e = E.esame(xs, ss, contanti=pd.Series(c, index=idx))
    iv = e["in_vigore"]
    crit = bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy))
    brutti = spy < -0.02
    anni = {int(a): float((1 + g).prod() - 1) for a, g in xs.groupby(xs.index.year)}
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "t": iv["t_robusto"], "p_fortuna": iv["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])), "esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": "; ".join(e["esame"]["motivi"]), "criterio": crit,
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1)), "anni": anni,
            "giorni_spy_sotto_2": int(brutti.sum()), "media_quei_giorni": float(np.mean(x[brutti])),
            "media_spy_quei_giorni": float(np.mean(spy[brutti]))}


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni_anno",
       "costi_anno", "debito_anno", "prestito_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti",
       "t_robusto", "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]
SCALA = "giorni di borsa; ordine alla chiusura del giorno dopo il deposito; conto su 252 giorni"


def registra(nome, par, m=None, costi=None, note="", esito="ok"):
    par_s = json.dumps(par, sort_keys=True, default=str)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 128, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
         "commit": "non committato (regole committate dalla sessione principale)", "seme": SEME, "esito": esito, "note": note}
    if m:
        r.update({"giorni": m["giorni"], "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5),
                  "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5), "sharpe_oltre_contanti": round(m["sharpe"], 3),
                  "t_robusto": round(m["t"], 2), "anni_non_positivi": m["anni_neg"], "prob_batte_spy": round(m["p_spy"], 3),
                  "criterio_proprietario": m["criterio"], "esame": m["esame"]})
    r.update(costi or {})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def a_caso(M, ME, ingressi):
    """Stesse date e stesse uscite; titolo pescato fra gli ammissibili dello stesso quinto di controvalore di quel giorno."""
    rng = np.random.default_rng(SEME)
    T = len(M.cal)
    lista = []
    cache: dict[int, list] = {}
    for col, e, u, sp in ingressi:
        i = e - 1
        if i not in cache:
            amm = np.flatnonzero(ME.ok[i] & (ME.fine[e] >= 0))
            ordine = amm[np.argsort(ME.med[i, amm], kind="stable")]
            gruppi = np.array_split(ordine, 5)
            cache[i] = (np.quantile(ME.med[i, amm], [0.2, 0.4, 0.6, 0.8]) if len(amm) else None, gruppi)
        soglie, gruppi = cache[i]
        q = int(np.searchsorted(soglie, M.med[i, col], side="right"))
        lista.append((e, u, gruppi[q]))
    for _ in range(N_CASO):
        tenuti = [[] for _ in range(T)]
        for e, u, g in lista:
            k = int(g[rng.integers(len(g))])
            f = int(ME.fine[e, k])
            for t in range(e, min(u, f)):
                tenuti[t].append(k)
        yield [np.array(a, int) for a in tenuti]


def principale(registrare=True):
    RIS.mkdir(exist_ok=True)
    cal, extra = calendario()
    M, e = mercato_eventi(cal, extra)
    ev = prepara_eventi(M, e)
    spy = M.r[:, M.i_spy].copy()
    cont = contanti_giornalieri(cal).to_numpy(float)
    anni = len(cal) / GIORNI
    reg = registra if registrare else (lambda *a, **k: None)
    righe, serie, scelte, dettagli = [], {}, {}, {}

    def giro(nome, v, tenuti, ingressi, conti, note="", tipo="variante", **kw):
        L, sp, ci = pesi(v)
        sim = simula(M, tenuti, L, sp, ci, **kw)
        x = sim["x"]
        vault.controlla_serie(pd.Series(x, index=cal), prova=128)
        m = misure(x, spy, cont, cal)
        chiusi = sum(1 for _, _, u, _ in ingressi if u < len(cal) - 1)
        costi = {"operazioni_anno": round((len(ingressi) + chiusi) / anni, 1), "costi_anno": round(float(sim["costo"].sum() / anni), 5),
                 "debito_anno": round(float(sim["debito"].sum() / anni), 5), "prestito_anno": round(float(sim["prestito"].sum() / anni), 5)}
        par = {"v": v, "segnale_H_L_sopra_sceso": VARIANTI[v], "tetto": MAX_POS, "costi": [SC_LIQUIDO, SC_PICCOLO, SC_ETF], "extra": kw.get("etichetta", nome)}
        reg(nome, par, m, costi, note)
        durate = [u - en for _, en, u, _ in ingressi]
        r = {"nome": nome, "tipo": tipo, **{k: val for k, val in m.items() if k != "anni"}, **{f"a{a}": val for a, val in m["anni"].items()}, **costi,
             **conti, "ingressi": len(ingressi), "tenuta_mediana": float(np.median(durate)) if durate else 0,
             "spariti": int(sum(1 for i in ingressi if i[3])), "posti_medi": float(np.mean([len(a) for a in tenuti])),
             "margine_violato": sim["margine"], "lordo_max": sim["lordo_max"]}
        righe.append(r)
        serie[nome] = x
        return sim

    for v in VARIANTI:
        try:
            tenuti, ingressi, conti, n_c = variante(M, ev, v)
            conti["candidati"] = n_c
            scelte[v] = (tenuti, ingressi, conti)
            giro(v, v, tenuti, ingressi, conti, "variante dichiarata")
        except Exception as ex:
            reg(v, {"v": v}, note=repr(ex)[:200], esito="errore")
            raise
    for v, (tenuti, ingressi, conti) in scelte.items():
        x_base = serie[v]
        L, sp, ci = pesi(v)
        for nome, kw, nota in ((f"{v}_costi_doppi", {"cs": 2.0}, "controllo: scarto doppio (titoli, IWM, SPY)"),
                               (f"{v}_sparito_meno30", {"spariti": giorni_spariti(ingressi)}, "controllo: -30% il giorno di uscita dei titoli spariti")):
            giro(nome, v, tenuti, ingressi, conti, nota, "controllo", **kw)
        if VARIANTI[v][3]:
            giro(f"{v}_debito_compensato", v, tenuti, ingressi, conti, "solo informazione: debito compensato dal ricavato del corto", "informazione", compensato=True)
    # spostata di 63 giorni
    tn, ing, conti, n_c = variante(M, ev, "V3", sposta=SPOSTA)
    conti["candidati"] = n_c
    giro("V3_spostata_63", "V3", tn, ing, conti, "controllo: data spostata di 63 giorni avanti", "controllo")
    # sola gamba
    tn, ing, conti = scelte["V3"]
    g = simula(M, tn, 0.4, 0.0, 0.4)
    xg = g["x"]
    gamba = {"annuo_senza_interessi": annuo(xg), "discesa": discesa(xg), "sharpe_senza_contanti": E.sharpe(pd.Series(xg)),
             "annuo_lordo_senza_costi_e_prestito": annuo(xg + g["costo"] + g["prestito"]),
             "t_robusto": E.esame(pd.Series(xg, index=cal))["in_vigore"]["t_robusto"],
             "anni": {int(a): float((1 + s).prod() - 1) for a, s in pd.Series(xg, index=cal).groupby(cal.year)}}
    serie["V3_sola_gamba"] = xg
    reg("V3_sola_gamba", {"v": "V3", "extra": "40% dirigenti - 40% IWM senza SPY"}, None,
        {"giorni": len(xg), "annuo_conto": round(gamba["annuo_senza_interessi"], 5), "discesa": round(gamba["discesa"], 5),
         "sharpe_oltre_contanti": round(gamba["sharpe_senza_contanti"], 3), "t_robusto": round(gamba["t_robusto"], 2)},
        "controllo: sola gamba, senza interessi sul conto (spread netto di costi e prestito)")
    # portafogli a caso
    ME = mercato_a_caso(cal, extra)
    va, vs = annuo(serie["V3"]), E.sharpe(pd.Series(serie["V3"] - cont))
    ann, shp = [], []
    for tenuti in a_caso(M, ME, scelte["V3"][1]):
        x = simula(ME, tenuti, *pesi("V3"))["x"]
        ann.append(annuo(x)); shp.append(E.sharpe(pd.Series(x - cont)))
    ann, shp = np.array(ann), np.array(shp)
    caso = {"n": N_CASO, "annuo_V3": va, "annuo_p95": float(np.percentile(ann, 95)), "annuo_mediana": float(np.median(ann)),
            "percentile_V3_annuo": float((ann < va).mean()), "sharpe_V3": vs, "sharpe_p95": float(np.percentile(shp, 95)),
            "percentile_V3_sharpe": float((shp < vs).mean()), "passa": bool(va > np.percentile(ann, 95))}
    pd.DataFrame({"annuo": ann, "sharpe": shp}).to_csv(RIS / "portafogli_a_caso.csv", index=False)
    reg("V3_200_a_caso", {"v": "V3", "n": N_CASO, "seme": SEME}, None, {"giorni": len(cal), "annuo_conto": round(caso["annuo_mediana"], 5)},
        f"controllo: mediana dei 200; p95 {caso['annuo_p95']:.4f}; V3 {va:.4f} al percentile {caso['percentile_V3_annuo']:.3f}")
    # correlazioni con le promosse
    from stock.ricerca.prova_120 import serie as S
    corr = {}
    for n in PROMOSSE:
        s = S.serie_2016_2024(n)
        if S.S20[n][2] != "E":
            s = s - pd.Series(cont, index=cal).reindex(s.index)
        for v in VARIANTI:
            a = pd.Series(serie[v] - cont, index=cal)
            com = a.index.intersection(s.dropna().index)
            corr.setdefault(v, {})[n] = float(np.corrcoef(a.loc[com], s.loc[com])[0, 1])
    # copertura dei prezzi
    g = e[e["giorno"] >= INIZIO]
    cop = {}
    for seg in ("GRUPPO", "CAPO"):
        h = g[g["segnale"] == seg]
        senza = h[h["stato"] != "ok"]
        cop[seg] = {"eventi": len(h), "senza_barre": int((h["stato"] == "senza_prezzo").sum()), "prezzo_diverso": int((h["stato"] == "prezzo_diverso").sum()),
                    "senza_con_prezzo_modulo_almeno_5": int((senza["prezzo_modulo"] >= 5).sum()), "recuperati_seconda_passata": int(((h["passata"] == 2) & (h["stato"] == "ok")).sum()),
                    "per_anno_quota_senza": {int(a): round(float((s["stato"] != "ok").mean()), 3) for a, s in h.groupby("anno")},
                    "ammissibili": int(len(candidati(M, ev, seg)))}
    e[(e["giorno"] >= INIZIO) & (e["stato"] != "ok")].to_csv(RIS / "eventi_senza_prezzo.csv", index=False)
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame({**serie, "SPY": spy, "contanti": cont}, index=cal).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    pos = [(v, M.nomi[c].split("#")[0], str(cal[en].date()), str(cal[u].date()), int(sp)) for v, (_, ing, _) in scelte.items() for c, en, u, sp in ing]
    pd.DataFrame(pos, columns=["variante", "simbolo", "ingresso", "uscita", "sparito"]).to_csv(RIS / "posizioni.csv", index=False)
    serie_info = {"barre_senza_scambi_eventi": M.barre_senza_scambi, "rettifiche_corrette_eventi": M.rettifiche_corrette,
                  "barre_senza_scambi_tutti": ME.barre_senza_scambi, "rettifiche_corrette_tutti": len(ME.rettifiche_corrette)}
    json.dump({"a_caso": caso, "sola_gamba": gamba, "correlazioni": corr, "copertura": cop, "serie": serie_info},open(RIS / "controlli.json", "w"), indent=1)
    return righe, caso, gamba, cop


if __name__ == "__main__":
    righe, caso, gamba, cop = principale(registrare="--senza-registro" not in sys.argv)
    for r in righe:
        if r["tipo"] == "variante" or r["nome"].startswith("V3"):
            print(f"{r['nome']:22s} annuo {r['annuo']:+.3f} dd {r['discesa']:+.3f} sh {r['sharpe']:.2f} t {r['t']:.2f} neg[{r['anni_neg']}] crit {r['criterio']} esame {r['esame']}")
    print("SPY", round(righe[0]["annuo_spy"], 4), round(righe[0]["discesa_spy"], 4), "| caso pct", caso["percentile_V3_annuo"], "| gamba", round(gamba["annuo_senza_interessi"], 4))
