"""Prova 325: il conto giorno per giorno delle tre versioni, l'esame, il segnale rimescolato. Solo dati fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_325.conto"""
import json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault, giudizio as Gz
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_001 import esame as E

QUI = Path(__file__).parent; D = QUI.parent / "dati"; ESCE = D / "p325"
PER_AZIONE, SEC, FINRA, DEBITO, SEME, GIRI = 0.0043, 20.60e-6, 0.000166, 0.0675, 325, 100
VERSIONI = {"V1": dict(lungo=0.9, corto=0.9, spy=0.0), "V2": dict(lungo=0.9, corto=0.0, spy=0.9), "V3": dict(lungo=1.0, corto=0.0, spy=0.0)}
REGISTRO = QUI / "varianti.csv"


def carica():
    f = pd.read_parquet(ESCE / "candidati.parquet"); f = f.dropna(subset=["indice"]).sort_values(["data", "indice", "simbolo"]).reset_index(drop=True)
    col = set(f.col)
    p = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "data", "c_a", "c_r", "dollari"])
    p = p[(p.dollari > 0) & p.col.isin(col) & (p.data <= vault.FINE_SVILUPPO)]
    CA = p.pivot(index="data", columns="col", values="c_a"); CR = p.pivot(index="data", columns="col", values="c_r"); del p
    vault.controlla_serie(CA)
    # correggi() lavora per simbolo: ogni serie si corregge col suo simbolo
    nomi = f.drop_duplicates("col").set_index("col").simbolo
    gruppi = nomi.reset_index(); gruppi["giro"] = gruppi.groupby("simbolo").cumcount()
    for _, g in gruppi.groupby("giro"):
        m = dict(zip(g.col, g.simbolo)); T = CA[list(m)].rename(columns=m)
        spy0 = spy_serie().pct_change()
        T = correggi(T, mercato=spy0); CA[list(m)] = T[[m[c] for c in m]].to_numpy()
    return f, CA, CR


def spy_serie():
    s = pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"]
    return vault.taglia(s)


class Mercato:
    def __init__(self, CA, CR, spy):
        self.giorni = CA.index; self.col = {c: i for i, c in enumerate(CA.columns)}
        self.vivo = CA.notna().to_numpy(); self.CA = CA.ffill().to_numpy(float); self.CR = CR.ffill().to_numpy(float)
        self.ultimo = len(self.giorni) - 1 - self.vivo[::-1].argmax(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.r = np.vstack([np.zeros((1, self.CA.shape[1])), self.CA[1:] / self.CA[:-1] - 1])
        self.r = np.nan_to_num(self.r)
        self.spy = spy.reindex(self.giorni).ffill().to_numpy(float)
        self.spyr = np.r_[0, self.spy[1:] / self.spy[:-1] - 1]; self.spyr = np.nan_to_num(self.spyr)
        self.cash = contanti_giornalieri(self.giorni).to_numpy(float)
        self.cal = np.r_[1, np.diff(self.giorni.values).astype("timedelta64[D]").astype(int)]


def liste(f, M, facile=None):
    """giorno (posizione) -> (lunghi, corti): elenchi di (colonna, fra le 100)."""
    L = {}
    for T, x in f.groupby("data", sort=True):
        if len(x) < 50: raise ValueError(f"meno di 50 società il {T}")
        basso = x.head(25); alto = x.tail(25)
        if facile is not None: alto = alto[alto.simbolo.isin(facile)]
        L[M.giorni.get_loc(T)] = tuple([(M.col[c], bool(k)) for c, k in zip(z.col, z.cento)] for z in (basso, alto))
    return L


def conta(M, L, v, prestito=0.03, prudente=False, dettagli=False):
    cfg = VERSIONI[v]; n = M.r.shape[1]
    inizio = min(L); G = len(M.giorni)
    val = np.zeros(n)        # valore con segno di ogni titolo (corti negativi)
    cento = np.zeros(n, bool)
    sp = 0.0                 # valore (positivo) dello SPY venduto
    conto = 10000.0; serie = np.zeros(G - inizio); serie[:] = np.nan
    S = dict(spese_scambi=0.0, prestito=0.0, interessi_debito=0.0, interessi_contanti=0.0, dividendi=None, operazioni=0, corti_previsti=0,
             corti_troppo_cari=0, corti_201=0, forzate=0, gamba_corta=[], gamba_lunga=[], lordo_max=0.0, uscite=0)
    nozionale = 0.0

    def scambia(delta, prezzo, e100):
        """delta = dollari con segno (comprati positivi). Rende le spese."""
        nonlocal nozionale
        x = abs(delta)
        if x < 0.01: return 0.0
        az = x / prezzo
        costo = x * (0.0002 if e100 else 0.0005) + az * PER_AZIONE
        if delta < 0: costo += x * SEC + min(az * FINRA, 8.30)
        S["operazioni"] += 1; nozionale += x
        return costo

    for t in range(inizio, G):
        prima = conto
        if t > inizio:
            lunghi = val[val > 0].sum(); corti = -val[val < 0].sum() + sp; g = M.cal[t]
            base = conto - lunghi + (0 if prudente else corti)
            ic = max(base, 0) * M.cash[t]; pr = corti * prestito * g / 360; deb = max(lunghi - conto, 0) * DEBITO * g / 360
            mosso = val * M.r[t]
            conto += mosso.sum() - sp * M.spyr[t] + ic - pr - deb
            val = val + mosso; sp *= 1 + M.spyr[t]
            S["interessi_contanti"] += ic; S["prestito"] += pr; S["interessi_debito"] += deb
        # titoli finiti: chiusura all'ultimo prezzo
        morti = np.nonzero((val != 0) & (M.ultimo <= t) & (M.ultimo < G - 1))[0]
        for i in morti:
            c = scambia(-val[i], M.CR[t, i], cento[i]); conto -= c; S["spese_scambi"] += c; val[i] = 0; S["uscite"] += 1
        # margine
        idx = np.nonzero(val)[0]
        if len(idx) or sp:
            need = 0.30 * sp
            for i in idx:
                x = val[i]
                if x > 0: need += 0.25 * x
                else:
                    p = M.CR[t, i]; q = -x / p
                    need += max(5 * q, 0.30 * -x) if p >= 5 else max(2.5 * q, -x)
            S["lordo_max"] = max(S["lordo_max"], (np.abs(val).sum() + sp) / max(conto, 1e-9))
            if conto < need:
                for i in idx:
                    c = scambia(-val[i], M.CR[t, i], cento[i]); conto -= c; S["spese_scambi"] += c
                if sp: c = scambia(sp, M.spy[t], True); conto -= c; S["spese_scambi"] += c; sp = 0.0
                val[:] = 0; S["forzate"] += 1
        if t in L:
            lunghi, corti = L[t]; base = conto; nuovo = np.zeros(n); nc = cento.copy()
            ql = cfg["lungo"] * base / 25; qc = cfg["corto"] * base / 25
            for i, k in lunghi: nuovo[i] = ql; nc[i] = k
            if cfg["corto"]:
                for i, k in corti:
                    S["corti_previsti"] += 1; p = M.CR[t, i]; q = math.floor(qc / p); vec = min(val[i], 0.0)
                    if q < 1: S["corti_troppo_cari"] += 1
                    nv = -q * p
                    giu = M.r[t, i] <= -0.10 or M.r[t - 1, i] <= -0.10
                    if giu and nv < vec: nv = vec; S["corti_201"] += 1
                    nuovo[i] = nv; nc[i] = k
            for i in np.nonzero((val != 0) | (nuovo != 0))[0]:
                if M.ultimo[i] <= t and M.ultimo[i] < G - 1: nuovo[i] = 0
                c = scambia(nuovo[i] - val[i], M.CR[t, i], nc[i] or cento[i]); conto -= c; S["spese_scambi"] += c
            if cfg["spy"]:
                obj = math.floor(cfg["spy"] * base / M.spy[t]) * M.spy[t]
                c = scambia(sp - obj, M.spy[t], True); conto -= c; S["spese_scambi"] += c; sp = obj
            val = nuovo; cento = nc
            S["gamba_corta"].append((-val[val < 0].sum() + sp) / conto); S["gamba_lunga"].append(val[val > 0].sum() / conto)
        serie[t - inizio] = conto / prima - 1
    x = pd.Series(serie, index=M.giorni[inizio:])
    # il primo giorno è solo l'entrata: le sue spese restano nel conto
    return (x, S) if dettagli else x


def misura(x, spy, c):
    """esame intero, con i giorni efficaci mai sopra quelli veri e gli anni a guadagno composto."""
    anni = (1 + x).groupby(x.index.year).prod() - (1 + c).groupby(c.index.year).prod()
    return [int(a) for a, v in anni.items() if not v > 0]


def registra(v, cosa, esito):
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", encoding="utf-8") as h:
        if nuovo: h.write("ora_utc,versione,variante,seme,esito\n")
        h.write(f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())},{v},{cosa},{SEME},\"{json.dumps(esito, ensure_ascii=False).replace(chr(34), chr(39))}\"\n")


def main():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    for v in VERSIONI: registra(v, "avvio", "inizio del calcolo")
    f, CA, CR = carica(); spy = spy_serie(); M = Mercato(CA, CR, spy); L = liste(f, M)
    ris = {}
    for v in VERSIONI: ris[v] = conta(M, L, v, dettagli=True)
    X = {v: r[0] for v, r in ris.items()}; idx = X["V1"].index
    s = spy.reindex(CA.index).pct_change().reindex(idx); s.iloc[0] = 0.0
    c = contanti_giornalieri(idx); c.iloc[0] = 0.0
    sh = [E.sharpe(x - c) for x in X.values()]; shd = [E.sharpe(x - s) for x in X.values()]
    ms = E.misure(s); out = {"giorni": len(idx), "da": str(idx[0].date()), "a": str(idx[-1].date()), "spy": dict(ms, sharpe_oltre=E.sharpe(s - c))}
    for v, x in X.items():
        S = ris[v][1]
        es = E.esame(x, confronto=s, contanti=c, sharpe_versioni=sh, n_versioni=3); G = Gz.giudizio(es)
        d = E.esame(x - s, sharpe_versioni=shd, n_versioni=3)
        m = E.misure(x); mc = es["confronto_spy"]["misure"]
        n_eff = min(es["in_vigore"]["giorni_efficaci"], len(x))
        t = es["misure"]["sharpe"] * math.sqrt(n_eff / 252)
        p_conf = E.prob_non_fortuna(es["misure"]["sharpe"], n_eff, es["misure"]["asimmetria"], es["misure"]["curtosi"], mc["sharpe"])
        anni = m["giorni"] / 252
        out[v] = dict(
            misure=m, crit1=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]),
            p_sharpe=es["confronto_spy"]["probabilita_di_battere_lo_spy"], p_sharpe_giorni_veri=p_conf,
            p_differenza=d["esame"]["sconto"]["probabilita"], sharpe_oltre=es["misure"]["sharpe"], spy_sharpe_oltre=mc["sharpe"],
            t=es["in_vigore"]["t_robusto"], t_giorni_veri=t, p_esame=es["esame"]["sconto"]["probabilita"], giorni_efficaci=es["in_vigore"]["giorni_efficaci"],
            anni_perdita=G["anni_in_perdita"], anni_perdita_composto=misura(x, s, c), scritta=G["scritta"], motivi=G["motivi"],
            per_anno={str(a): [round(float((1 + g).prod() - 1), 4), round(float((1 + s[g.index]).prod() - 1), 4), round(float((1 + c[g.index]).prod() - 1), 4)] for a, g in x.groupby(x.index.year)},
            operazioni=S["operazioni"], spese_scambi=S["spese_scambi"], prestito=S["prestito"], interessi_debito=S["interessi_debito"], interessi_contanti=S["interessi_contanti"],
            finale=float(10000 * (1 + x).prod()), corti_previsti=S["corti_previsti"], corti_troppo_cari=S["corti_troppo_cari"], corti_201=S["corti_201"], uscite=S["uscite"],
            forzate=S["forzate"], gamba_corta=float(np.mean(S["gamba_corta"])), gamba_lunga=float(np.mean(S["gamba_lunga"])), lordo_max=S["lordo_max"])
        registra(v, "fissata" if v == "V1" else "versione", {k: out[v][k] for k in ("crit1", "p_sharpe", "p_differenza", "t", "p_esame", "anni_perdita", "scritta")} | {"annuo": m["annuo_composto"], "discesa": m["discesa_max"]})
        x.to_frame("r").to_csv(ESCE / f"serie_{v}.csv")
    # informazione: prestito zero, cinque volte, senza i titoli oggi non facili, contanti prudenti
    nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    facile = set(nomi.simbolo[(nomi.facile_prestito.astype(str) == "True") & (nomi.vendibile_scoperto.astype(str) == "True")])
    Lf = liste(f, M, facile)
    for nome, kw, LL in (("prestito_zero", dict(prestito=0.0), L), ("prestito_x5", dict(prestito=0.15), L), ("solo_facili", {}, Lf), ("contanti_prudenti", dict(prudente=True), L)):
        Y = {v: conta(M, LL, v, **kw) for v in VERSIONI}; shy = [E.sharpe(y - c) for y in Y.values()]
        for v, y in Y.items():
            es = E.esame(y, confronto=s, contanti=c, sharpe_versioni=shy, n_versioni=3); m = E.misure(y)
            info = dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], crit1=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]),
                        scritta=Gz.giudizio(es)["scritta"], p_sharpe=es["confronto_spy"]["probabilita_di_battere_lo_spy"])
            out.setdefault("info", {}).setdefault(nome, {})[v] = info; registra(v, f"informazione_{nome}", info)
    # segnale rimescolato
    rng = np.random.default_rng(SEME); passa = {v: 0 for v in VERSIONI}; annui = {v: [] for v in VERSIONI}; base = f[["data", "col", "simbolo", "cento", "indice"]]
    for giro in range(GIRI):
        g = base.copy(); g["indice"] = g.groupby("data").indice.transform(lambda z: rng.permutation(z.to_numpy()))
        Lg = liste(g.sort_values(["data", "indice", "simbolo"]), M)
        for v in VERSIONI:
            y = conta(M, Lg, v); m = E.misure(y); annui[v].append(m["annuo_composto"])
            passa[v] += int(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"])
    for v in VERSIONI:
        a = np.array(annui[v]); out[v]["rimescolato"] = dict(passa=passa[v], mediana=float(np.median(a)), q95=float(np.quantile(a, .95)), sopra_il_vero=int((a >= out[v]["misure"]["annuo_composto"]).sum()))
        registra(v, "segnale_rimescolato_100", out[v]["rimescolato"])
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print("giorni", out["giorni"], out["da"], "SPY annuo", round(ms["annuo_composto"], 4), "discesa", round(ms["discesa_max"], 4), "sharpe", round(ms["sharpe"], 2))
    for v in VERSIONI:
        o = out[v]; print(v, "annuo", round(o["misure"]["annuo_composto"], 4), "dis", round(o["misure"]["discesa_max"], 4), "p", round(o["p_sharpe"], 2), round(o["p_differenza"], 2), "t", round(o["t"], 2), "pe", round(o["p_esame"], 2), "rim", o["rimescolato"]["passa"], o["anni_perdita"])


if __name__ == "__main__":
    main()
