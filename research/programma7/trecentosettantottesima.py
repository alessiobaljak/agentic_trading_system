"""Prova 378: sensibilità alla liquidità del mercato (regole: TRECENTOSETTANTOTTESIMA.md).

Uso: python3 -m research.programma7.trecentosettantottesima
Le date sono parametri di `conto_dei_lunedi`; per il periodo chiuso servono solo `lettori.apri(378)` e le date nuove.
"""
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, prove

QUI = Path(__file__).resolve().parent
FUORI = QUI / "risultati_trecentosettantottesima"
ID, SEME, ESTRAZIONI = "trecentosettantottesima", 378, 200
VERSIONI = ("A", "B", "C")
STABILI = {s + "USDT" for s in "USDC BUSD TUSD FDUSD USDP DAI USDE UST EUR GBP PAX USDS USDSB SUSD AUD WBTC WBETH PAXG".split()}
FILTRI = json.loads((QUI.parent / "src" / "minimi_binance.json").read_text())["filtri"]


def g(a, m, d):
    return (date(a, m, d) - date(1970, 1, 1)).days


def nome_pulito(s):
    return s.split("_prima_del_")[0]


# ---------------------------------------------------------------- dati
class Dati:
    def __init__(self, pan, contratti=True):
        self.t0, self.nomi = int(pan["t0"]), list(pan["simboli"])
        self.o, self.c, self.qv = (np.array(pan[k], float) for k in ("open", "close", "quote_volume"))
        self.T, self.N = self.c.shape
        self.contratti = contratti
        if contratti:
            self.h, self.l = np.array(pan["high"], float), np.array(pan["low"], float)
            self.stim = np.array(pan["funding_stimato"], bool)
        self.vivo = np.isfinite(self.c) & np.isfinite(self.o) & (self.qv > 0)
        for j, s in enumerate(self.nomi):
            if s in STABILI:
                self.vivo[:, j] = False
        self.ultimo = np.array([np.flatnonzero(v)[-1] if v.any() else -1 for v in self.vivo.T])
        self.segnato = pd.DataFrame(np.where(self.vivo, self.c, np.nan)).ffill().to_numpy()
        f = [FILTRI.get(nome_pulito(s), {}) for s in self.nomi]
        self.passo = np.array([x.get("passo", 0.0) for x in f], float)
        self.minimo = np.array([x.get("valore_minimo", 5.0) for x in f], float)
        self.scarto = np.array([0.0001 if nome_pulito(s) in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for s in self.nomi])
        self.alfa = np.argsort(np.argsort(self.nomi))
        self.segnali()

    def segnali(self):
        """Universo di ogni giorno (30 giorni prima), I, m, L."""
        T, N = self.T, self.N
        self.r = np.full((T, N), np.nan)
        ok = self.vivo[1:] & self.vivo[:-1]
        self.r[1:][ok] = self.c[1:][ok] / self.c[:-1][ok] - 1
        self.U = np.zeros((T, N), bool)
        self.medv = np.full((T, N), np.nan)
        I, self.m = np.full(T, np.nan), np.full(T, np.nan)
        for d in range(30, T):
            buoni = np.flatnonzero(self.vivo[d - 30:d].all(0))
            if not len(buoni):
                continue
            med = np.median(self.qv[d - 30:d, buoni], axis=0)
            self.medv[d, buoni] = med
            ordine = np.lexsort((self.alfa[buoni], np.round(med, 12)))
            u = buoni[ordine][-100:]
            self.U[d, u] = True
            r = self.r[d, u]
            ha = np.isfinite(r)
            if ha.any():
                self.m[d] = r[ha].mean()
            nz = ha & (r != 0)
            if nz.any():
                I[d] = np.log(np.median(np.abs(r[nz]) / self.qv[d, u][nz]))
        self.L = np.full(T, np.nan)
        for d in range(30, T):
            if np.isfinite(I[d - 30:d]).all():
                self.L[d] = -(I[d] - I[d - 30:d].mean())

    def b(self, i):
        """Per il lunedì di indice i: (monete, b con il mercato, b senza), solo dati fino a i-1."""
        if i < 90 or not (np.isfinite(self.L[i - 90:i]).all() and np.isfinite(self.m[i - 90:i]).all()):
            return np.array([], int), np.array([]), np.array([])
        mon = np.flatnonzero(self.U[i] & np.isfinite(self.r[i - 90:i]).all(0))
        if not len(mon):
            return mon, np.array([]), np.array([])
        L, m, Y = self.L[i - 90:i], self.m[i - 90:i], self.r[i - 90:i][:, mon]
        con = np.linalg.lstsq(np.column_stack([np.ones(90), L, m]), Y, rcond=None)[0][1]
        senza = np.linalg.lstsq(np.column_stack([np.ones(90), L]), Y, rcond=None)[0][1]
        return mon, con, senza


def orari(D):
    """Funding per unità di quantità (tasso per apertura dell'ora), la parte delle 01:00 e l'apertura delle 01:00."""
    F, F1, O1 = (np.zeros((D.T, D.N)) for _ in range(3))
    O1[:] = np.nan
    mancanti = []
    usate = np.flatnonzero(D.U.any(0))
    for j in usate:
        s = D.nomi[j]
        try:
            h, f = lettori.ore(s), lettori.funding(s)
        except lettori.DatoMancante:
            mancanti.append(s)
            continue
        ore = h.index.to_numpy()
        ap, ch = h["open"].to_numpy(), h["close"].to_numpy()
        k = ore % 24 == 1
        d = ore[k] // 24 - D.t0
        dentro = (d >= 0) & (d < D.T)
        O1[d[dentro], j] = ap[k][dentro]
        ts = f["ts"].to_numpy()
        ts = ts[ts < (D.t0 + D.T) * 86_400_000]
        tasso = f["tasso"].to_numpy()[:len(ts)]
        minuto = (ts + 30_000) // 60_000
        ora = minuto // 60
        pos = np.searchsorted(ore, ora, side="left")
        esatta = (pos < len(ore)) & (ore[np.minimum(pos, len(ore) - 1)] == ora)
        prezzo = np.where(esatta, ap[np.minimum(pos, len(ore) - 1)], ch[np.maximum(pos - 1, 0)])
        d = (minuto - 1) // 1440 - D.t0
        dentro = (d >= 0) & (d < D.T)
        np.add.at(F[:, j], d[dentro], (tasso * prezzo)[dentro])
        presto = dentro & ((minuto - 1) % 1440 < 60)
        np.add.at(F1[:, j], d[presto], (tasso * prezzo)[presto])
    F[~D.vivo] = 0
    F1[~D.vivo] = 0
    return F, F1, O1, mancanti


# ---------------------------------------------------------------- pesi
def scegli(D, i, mon, b):
    k = len(mon) // 5
    if k < 5:
        return None
    ordine = np.lexsort((D.alfa[mon], np.round(b, 12)))
    return mon[ordine][-k:], mon[ordine][:k]


def pesi(D, lunedi, scelte, gruppi):
    """{indice del lunedì: pesi obiettivo}. scelte[i] = (comprate, vendute) o None; gruppi = 1 (A, C) o 4 (B)."""
    fatti, out = [], {}
    for i in lunedi:
        w = np.zeros(D.N)
        if scelte[i] is not None:
            su, giu = scelte[i]
            w[su] = 0.5 / len(su) / gruppi
            w[giu] = -0.5 / len(giu) / gruppi
        fatti.append(w)
        out[i] = np.sum(fatti[-gruppi:], axis=0)
    return out


# ---------------------------------------------------------------- conto
def conto(D, P, da, a, orario=None, capitale=1000.0, severo=False, ritardo=False, chiusura_finale=False, dettagli=True):
    """Conto composto dal giorno di indice `da` al giorno `a` compreso. P = {indice: pesi obiettivo}."""
    N = D.N
    q, segno_q = np.zeros(N), np.zeros(N)
    mark = np.where(np.isfinite(D.segnato[da - 1]), D.segnato[da - 1], 0.0)
    E = capitale
    n = a - da + 1
    rend, lordo, spese, fund, eq, peggio = (np.zeros(n) for _ in range(6))
    lati = np.zeros((n, 2, 3))                      # [giorno, comprato/venduto, lordo/spese/funding] in frazione del conto
    top, tfee, tfund, tin, te, tstim = (np.zeros(N) for _ in range(6))
    ops = []
    c = dict(saltati=0, valore_saltato=0.0, ordini=0, scambiato=0.0, stimati=0, sbil=[], maxpeso=[], nlati=[], zero=None, senza_ora=0)
    slip = np.full(N, 0.001) if severo else D.scarto
    costo = (0.0005 + slip) if D.contratti else np.full(N, 0.0015)

    def muovi(nuovo, E0, k):
        d = q * (nuovo - mark)
        for lato, sel in enumerate((q > 0, q < 0)):
            lati[k, lato, 0] += d[sel].sum() / E0
        np.add(top, d, out=top)
        return d.sum()

    def chiudi_op(j, giorno, tipo):
        netto = top[j] - tfee[j] - tfund[j]
        ops.append((giorno + D.t0, D.nomi[j], int(segno_q[j]), int(tin[j]) + D.t0, giorno - int(tin[j]), top[j], tfee[j], tfund[j], netto,
                    netto / te[j], tipo, int(tstim[j])))
        top[j] = tfee[j] = tfund[j] = tstim[j] = 0

    def ordina(tgt, px, giorno, k, E0, tipo):
        nonlocal E
        delta = tgt - q
        for j in np.flatnonzero(delta != 0):
            p, v, t = px[j], q[j], tgt[j]
            chiude = v != 0 and (t == 0 or t * v < 0)
            apre = t != 0 and (v == 0 or t * v < 0)
            if chiude:
                f = abs(v) * p * costo[j]
                E -= f
                tfee[j] += f
                lati[k, 0 if v > 0 else 1, 1] += f / E0
                spese[k] += f / E0
                c["ordini"] += 1
                c["scambiato"] += abs(v) * p
                q[j] = 0
                chiudi_op(j, giorno, tipo if t == 0 or tipo != "ribilanciamento" else "cambio di lato")
                segno_q[j] = v = 0
                if t == 0:
                    continue
            ordine = t - v
            if abs(ordine) * p < D.minimo[j] or ordine == 0:
                if ordine != 0:
                    c["saltati"] += 1
                    c["valore_saltato"] += abs(ordine) * p / E0
                continue
            f = abs(ordine) * p * costo[j]
            E -= f
            if apre:
                tin[j], te[j], segno_q[j] = giorno, E0, np.sign(t)
            tfee[j] += f
            lati[k, 0 if t > 0 else 1, 1] += f / E0
            spese[k] += f / E0
            c["ordini"] += 1
            c["scambiato"] += abs(ordine) * p
            q[j] = t

    for i in range(da, a + 1):
        k, E0 = i - da, E
        vivo = D.vivo[i]
        po = np.where(vivo, D.o[i], mark)
        E += muovi(po, E0, k)
        lordo[k] += (q * (po - mark)).sum() / E0
        mark = po.copy()
        spariti = (q != 0) & (i > D.ultimo)
        if spariti.any():
            ordina(np.where(spariti, 0.0, q), mark, i, k, E0, "moneta sparita")
        f_da_fare = orario[0][i] if orario is not None else None
        if i in P:
            px, scambia = po, vivo.copy()
            if ritardo:
                F1, O1 = orario[1][i], orario[2][i]
                ha = np.isfinite(O1) & vivo
                c["senza_ora"] += int(((~ha) & vivo & ((q != 0) | (P[i] != 0))).sum())
                p1 = np.where(ha, O1, mark)
                x = q * F1
                E -= x.sum()
                for lato, sel in enumerate((q > 0, q < 0)):
                    lati[k, lato, 2] += x[sel].sum() / E0
                tfund += x
                fund[k] += x.sum() / E0
                d = muovi(p1, E0, k)
                E += d
                lordo[k] += d / E0
                mark = p1.copy()
                px = p1
                f_da_fare = orario[0][i] - F1
            if E <= 0:
                c["zero"] = i + D.t0
                break
            with np.errstate(invalid="ignore", divide="ignore"):
                grezzo = np.where(scambia & (px > 0), np.abs(P[i]) * E / px, 0.0)
                gradini = np.floor(np.round(grezzo / np.where(D.passo > 0, D.passo, 1), 9))
            tgt = np.sign(P[i]) * np.where(D.passo > 0, np.round(gradini * D.passo, 9), grezzo)
            tgt = np.where(scambia, tgt, q)
            E_dec = E
            ordina(tgt, px, i, k, E_dec, "ribilanciamento" if P[i].any() else "fine periodo")
            if P[i].any():
                v = q * mark / E
                c["sbil"].append(abs(v.sum()))
                c["maxpeso"].append(np.abs(v).max())
                c["nlati"].append((int((q > 0).sum()), int((q < 0).sum())))
        if f_da_fare is not None:
            x = q * f_da_fare
            st = D.stim[i] & (q != 0)
            if st.any():
                x = np.where(st, np.abs(q) * mark * 0.0015, x)
                c["stimati"] += int(st.sum())
                tstim[st] += 1
            E -= x.sum()
            for lato, sel in enumerate((q > 0, q < 0)):
                lati[k, lato, 2] += x[sel].sum() / E0
            tfund += x
            fund[k] += x.sum() / E0
        if D.contratti:
            ext = np.where(q > 0, D.l[i], D.h[i])
            peggio[k] = E + np.where(vivo & (q != 0), q * (np.nan_to_num(ext) - mark), 0).sum()
        chiude = np.where(vivo, D.c[i], mark)
        d = muovi(chiude, E0, k)
        E += d
        lordo[k] += d / E0
        mark = chiude.copy()
        if chiusura_finale and i == a:
            ordina(np.zeros(N), mark, i, k, E0, "fine periodo")
        eq[k] = E
        rend[k] = E / E0 - 1
        if E <= 0:
            c["zero"] = i + D.t0
            break
    giorni = np.arange(da, a + 1) + D.t0
    out = dict(giorni=giorni, rend=rend, lordo=lordo, spese=spese, funding=fund, eq=eq, peggio=peggio, lati=lati, cont=c, capitale=capitale)
    if dettagli:
        out["ops"] = pd.DataFrame(ops, columns="uscita moneta lato entrata durata_giorni lordo spese funding netto netto_sul_conto tipo giorni_funding_stimato".split())
    return out


# ---------------------------------------------------------------- misure
def settimane(R, primo, ultimo):
    s = pd.Series(R["rend"], index=R["giorni"])
    s = s[(s.index >= primo) & (s.index <= ultimo)]
    return (1 + s).groupby(((s.index - primo) // 7) * 7 + primo).prod() - 1


def misure(rend, w, capitale, peggio=None):
    eq = capitale * np.cumprod(1 + rend)
    picco = np.maximum.accumulate(np.maximum(eq, capitale))
    m = dict(composto=eq[-1] / capitale - 1, somma=float(w.sum()), finale=eq[-1], discesa=float((1 - eq / picco).max()),
             sharpe=float(w.mean() / w.std(ddof=1) * np.sqrt(52)) if w.std() > 0 else 0.0)
    if peggio is not None and np.any(peggio):
        m["discesa_ai_prezzi_peggiori"] = float((1 - peggio / picco).max())
    return m


def per_anno(R):
    s = pd.DataFrame({k: R[k] for k in ("rend", "lordo", "spese", "funding")}, index=pd.to_datetime(R["giorni"] * 86400, unit="s"))
    out = {}
    for a, x in s.groupby(s.index.year):
        out[int(a)] = dict(composto=float((1 + x.rend).prod() - 1), somma=float(x.rend.sum()), lordo=float(x.lordo.sum()),
                           spese=float(x.spese.sum()), funding=float(x.funding.sum()))
    anni = pd.to_datetime(R["giorni"] * 86400, unit="s").year.to_numpy()
    for a in out:
        for lato, nome in enumerate(("comprato", "venduto")):
            lo, sp, fu = R["lati"][anni == a, lato].sum(0)
            out[a][nome] = float(lo - sp - fu)
    return out


def riassunto_ops(o):
    anno = pd.to_datetime(o.uscita * 86400, unit="s").dt.year

    def uno(x):
        v, p = x[x.netto > 0], x[x.netto <= 0]
        return dict(operazioni=len(x), durata_media=float(x.durata_giorni.mean()), quota_vinte=float(len(v) / len(x)),
                    vincita_media=float(v.netto.mean()), perdita_media=float(p.netto.mean()), uscite=x.tipo.value_counts().to_dict())
    return dict(tutto=uno(o), **{str(a): uno(x) for a, x in o.groupby(anno)},
                peggiori=o.nsmallest(5, "netto")[["uscita", "moneta", "lato", "netto", "netto_sul_conto"]].values.tolist(),
                netto_senza_funding_stimato=float(o[o.giorni_funding_stimato == 0].netto.sum()), netto_usdt=float(o.netto.sum()))


def contatori(R):
    c = R["cont"]
    n = np.array(c["nlati"]) if c["nlati"] else np.zeros((1, 2))
    return dict(ordini=c["ordini"], saltati=c["saltati"], valore_saltato_in_conti=c["valore_saltato"],
                costo_medio_per_lato=float(R["spese_usdt"] / c["scambiato"]) if c["scambiato"] else 0.0,
                funding_stimato_giorni=c["stimati"], sbilancio_medio=float(np.mean(c["sbil"])), sbilancio_massimo=float(np.max(c["sbil"])),
                peso_massimo=float(np.max(c["maxpeso"])), monete_per_lato_min=n.min(0).tolist(), monete_per_lato_mediana=np.median(n, 0).tolist(),
                conto_a_zero=c["zero"], ore_mancanti=c["senza_ora"])


def spese_usdt(R):
    prima = np.concatenate([[R["capitale"]], R["eq"][:-1]])
    R["spese_usdt"] = float((R["spese"] * prima).sum())
    return R


def esame(serie):
    e = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    return {k: e[k]["in_vigore"] for k in serie}


# ---------------------------------------------------------------- il conto dei lunedì
def conto_dei_lunedi(D, dal, al, ultimo_lunedi, chiusura, minimo_monete=0):
    """Scelte di ogni lunedì, fra `dal` e `ultimo_lunedi` (numeri di giorno)."""
    lun = [d - D.t0 for d in range(dal + (-(dal + 3)) % 7, ultimo_lunedi + 1, 7)]
    B = {i: D.b(i) for i in lun}
    if minimo_monete:
        primo = next(i for i in lun if len(B[i][0]) >= minimo_monete)
        lun = [i for i in lun if i >= primo]
    scelte = {v: {} for v in VERSIONI}
    for i in lun:
        mon, con, senza = B[i]
        scelte["A"][i] = scelte["B"][i] = scegli(D, i, mon, con)
        scelte["C"][i] = scegli(D, i, mon, senza)
    P = {v: pesi(D, lun, scelte[v], 4 if v == "B" else 1) for v in VERSIONI}
    if chiusura is not None:
        for v in VERSIONI:
            P[v][chiusura - D.t0] = np.zeros(D.N)
    return lun, B, scelte, P


def casuali(D, lun, B, gruppi, rng, chiusura):
    sc = {}
    for i in lun:
        mon = B[i][0]
        k = len(mon) // 5
        if k < 5:
            sc[i] = None
            continue
        x = rng.permutation(mon)
        sc[i] = (x[:k], x[k:2 * k])
    P = pesi(D, lun, sc, gruppi)
    P[chiusura - D.t0] = np.zeros(D.N)
    return P


def somiglianza(D, lun, B):
    out = {"A_volume": [], "A_volatilita": [], "C_volume": [], "C_volatilita": []}
    for i in lun:
        mon, con, senza = B[i]
        if len(mon) < 5:
            continue
        vol = D.r[i - 30:i][:, mon].std(0, ddof=1)
        for v, b in (("A", con), ("C", senza)):
            rb = pd.Series(b).rank()
            out[v + "_volume"].append(rb.corr(pd.Series(D.medv[i, mon]).rank()))
            out[v + "_volatilita"].append(rb.corr(pd.Series(vol).rank()))
    return {k: dict(media=float(np.mean(v)), lunedi=len(v)) for k, v in out.items()}


def main():
    FUORI.mkdir(exist_ok=True)
    D = Dati(lettori.giornaliere())
    orario = orari(D)
    dal, al = g(2021, 1, 1), g(2024, 12, 31)
    primo_lun, ultima_sett, chiusura = g(2021, 1, 4), g(2024, 12, 29), g(2024, 12, 30)
    lun, B, scelte, P = conto_dei_lunedi(D, dal, al, g(2024, 12, 23), chiusura)
    da, a = dal - D.t0, al - D.t0
    ris = dict(lunedi=len(lun), orari_mancanti=orario[3])

    # conteggi e prova contro lo sguardo nel futuro
    anni = np.array([pd.Timestamp((i + D.t0) * 86400, unit="s").year for i in lun])
    vita = np.cumsum(np.isfinite(D.c), axis=0)
    n92 = np.array([int((D.U[i] & (vita[i - 1] >= 92)).sum()) for i in lun])
    nb = np.array([len(B[i][0]) for i in lun])
    ris["casi"] = {int(y): dict(vita92=[int(n92[anni == y].min()), float(np.median(n92[anni == y]))],
                                con_b=[int(nb[anni == y].min()), float(np.median(nb[anni == y]))]) for y in np.unique(anni)}
    diversi = 0
    pan = lettori.giornaliere()
    for i in lun[::13]:
        taglio = {k: (v[:i + 1].copy() if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in pan.items()}
        for k in ("open", "high", "low", "close", "quote_volume"):
            taglio[k][i] = np.nan                   # la riga del lunedì non deve servire
        mon, con, senza = Dati(taglio).b(i)
        diversi += int(not (np.array_equal(mon, B[i][0]) and np.allclose(con, B[i][1]) and np.allclose(senza, B[i][2])))
    ris["prova_futuro"] = dict(lunedi_controllati=len(lun[::13]), diversi=diversi)
    ris["somiglianza"] = somiglianza(D, lun, B)

    serie, serie10 = {}, {}
    for v in VERSIONI:
        gruppi = 4 if v == "B" else 1
        x = ris[v] = {}
        try:
            for nome, extra in (("vero", {}), ("conto_10000", dict(capitale=10_000.0)), ("ritardo", dict(ritardo=True)), ("severo", dict(severo=True))):
                R = spese_usdt(conto(D, P[v], da, a, orario, **extra))
                w = settimane(R, primo_lun, ultima_sett)
                assert len(w) == (ultima_sett - primo_lun + 1) // 7
                x[nome] = dict(**misure(R["rend"], w, R["capitale"], R["peggio"]), anni=per_anno(R), contatori=contatori(R),
                               operazioni=riassunto_ops(R["ops"]))
                if nome == "vero":
                    serie[v] = w
                    base = R
                    pd.DataFrame({"settimana": w.index, "netto": w.values}).to_csv(FUORI / f"settimane_{v}.csv", index=False)
                    pd.DataFrame({"giorno": R["giorni"], "netto": R["rend"], "lordo": R["lordo"], "spese": R["spese"], "funding": R["funding"],
                                  "conto": R["eq"], "conto_ai_prezzi_peggiori": R["peggio"]}).to_csv(FUORI / f"giorni_{v}.csv", index=False)
                    R["ops"].to_csv(FUORI / f"operazioni_{v}.csv.gz", index=False)
                    x["fuori_esame"] = {str(d): float(r) for d, r in zip(R["giorni"], R["rend"]) if d < primo_lun or d > ultima_sett}
                if nome == "conto_10000":
                    serie10[v] = w
            r = base["rend"].copy()
            r[np.argsort(r)[-5:]] = 0
            s5 = settimane(dict(rend=r, giorni=base["giorni"]), primo_lun, ultima_sett)
            x["senza_5_giorni"] = misure(r, s5, 1000.0)
            x["senza_settimana_migliore"] = float((1 + serie[v].drop(serie[v].idxmax())).prod() - 1)
            rng = np.random.default_rng(SEME)
            caso = []
            for _ in range(ESTRAZIONI):
                R = conto(D, casuali(D, lun, B, gruppi, rng, chiusura), da, a, orario, dettagli=False)
                m = misure(R["rend"], settimane(R, primo_lun, ultima_sett), 1000.0)
                caso.append((m["composto"], m["sharpe"]))
            caso = np.array(caso)
            pd.DataFrame(caso, columns=["composto", "sharpe"]).to_csv(FUORI / f"caso_{v}.csv", index=False)
            x["caso"] = dict(estrazioni=ESTRAZIONI, sotto_composto=int((caso[:, 0] < x["vero"]["composto"]).sum()),
                             sotto_sharpe=int((caso[:, 1] < x["vero"]["sharpe"]).sum()), mediana_composto=float(np.median(caso[:, 0])),
                             mediana_sharpe=float(np.median(caso[:, 1])))
        except Exception as err:
            prove.registra(ID, v, parametri(v), "settimanale", 0, {}, "interrotta", repr(err), SEME)
            raise

    for nome, s in (("esame", serie), ("esame_10000", serie10)):
        ris[nome] = esame(s)
    for v in VERSIONI:
        e, m = ris["esame"][v], ris[v]["vero"]
        prove.registra(ID, v, parametri(v), "settimanale", m["operazioni"]["tutto"]["operazioni"],
                       dict(composto=m["composto"], somma=m["somma"], sharpe=m["sharpe"], discesa=m["discesa"], esame=e,
                            composto_10000=ris[v]["conto_10000"]["composto"]), str(e.get("verdetto", e.get("esito", ""))), "2021-2024", SEME)

    # 2018-2020, a pronti: informa
    S = Dati(lettori.pronti_2018_2020(), contratti=False)
    fine = g(2020, 12, 27) - S.t0
    lun2, _, _, P2 = conto_dei_lunedi(S, S.t0, fine + S.t0, g(2020, 12, 21), None, minimo_monete=20)
    ris["pronti"] = dict(primo_lunedi=str(pd.Timestamp((lun2[0] + S.t0) * 86400, unit="s").date()))
    for v in VERSIONI:
        R = spese_usdt(conto(S, P2[v], lun2[0], fine, chiusura_finale=True))
        w = settimane(R, lun2[0] + S.t0, fine + S.t0)
        ris["pronti"][v] = dict(**misure(R["rend"], w, 1000.0), anni=per_anno(R), contatori=contatori(R), operazioni=riassunto_ops(R["ops"]))
        pd.DataFrame({"giorno": R["giorni"], "netto": R["rend"]}).to_csv(FUORI / f"controllo_2018_2020_{v}.csv", index=False)

    (FUORI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float, ensure_ascii=False))
    for v in VERSIONI:
        m = ris[v]["vero"]
        print(v, f"composto {m['composto']:.3f} somma {m['somma']:.3f} sharpe {m['sharpe']:.2f} discesa {m['discesa']:.3f}",
              {a: round(y["composto"], 3) for a, y in m["anni"].items()})
        print(v, ris["esame"][v])
    print("casi", ris["casi"], ris["prova_futuro"], "orari mancanti", orario[3])


def parametri(v):
    return dict(universo=100, finestra_b=90, media_I=30, quinto=5, lato=0.5, mercato_in_regressione=v != "C", gruppi=4 if v == "B" else 1,
                dal="2021-01-01", al="2024-12-31")


if __name__ == "__main__":
    main()
