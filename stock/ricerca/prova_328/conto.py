"""Prova 328: il conto giorno per giorno (spese, prestito, interessi, margine). I costi sono elencati in AMBIGUITA.md."""
from __future__ import annotations
import math
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_328.comune import D, DATI, sedute, fondo

CAPITALE = 10_000.0
SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
PRESTITO, DEBITO = 0.03, 0.0675


def tasse_vendita(azioni, valore):
    return valore * SEC + min(azioni * FINRA, FINRA_MAX)


def costo(valore, prezzo, scarto, vendita):
    q = valore / prezzo
    return scarto * valore + ASTA * q + (tasse_vendita(q, valore) if vendita else 0.0)


class Mercato:
    def __init__(self):
        self.K = K = sedute()
        z = np.load(D / "tavole.npz")
        self.k_di = {int(j): n for n, j in enumerate(z["j"])}
        c_a, c_r = z["c_a"], z["c_r"]
        vivo = ~np.isnan(c_a)
        self.vivo = vivo
        self.ultimo = len(K) - 1 - np.argmax(vivo[::-1], axis=0)
        self.c_a = pd.DataFrame(c_a).ffill().to_numpy()
        self.c_r = pd.DataFrame(c_r).ffill().to_numpy()
        self.fondi = {n: fondo(n).reindex(K) for n in ("SPY", "IWM")}
        assert not any(f.isna().any().any() for f in self.fondi.values()), "mancano giorni dei fondi"
        self.fa = {n: f.c_a.to_numpy() for n, f in self.fondi.items()}
        self.fr = {n: f.c_r.to_numpy() for n, f in self.fondi.items()}
        self.cont = contanti_giornalieri(K).to_numpy()
        self.giorni = np.r_[0, np.diff(K.values).astype("timedelta64[D]").astype(int)]
        mese = K.to_period("M")
        self.fine_mese = np.r_[mese[1:] != mese[:-1], True]
        a = pd.read_csv(D / "aste.csv", keep_default_na=False)
        a = a[a.asta != ""]
        self.aste = {(g, s): float(p) for g, s, p in zip(a.giorno, a.simbolo, a.asta)}
        f = pd.read_csv(D / "aste_fondi.csv").dropna()
        self.aste_f = {(g, s): float(p) for g, s, p in zip(f.giorno, f.simbolo, f.asta)}
        self.usate, self.ripiego = set(), set()

    def asta(self, i, simbolo, barra, fondo_=False):
        """Prezzo d'asta; se manca o dista oltre il 5% dalla barra vale la barra (e si conta)."""
        g = str(self.K[i].date())
        p = (self.aste_f if fondo_ else self.aste).get((g, simbolo))
        self.usate.add((g, simbolo))
        if p is None or abs(p / barra - 1) > 0.05:
            self.ripiego.add((g, simbolo))
            return barra
        return p


def simula(M: Mercato, piani: list, spy=False, prestito=PRESTITO, compensato=False):
    """piani = lista di dict(anno, verso +1/-1, e, u, peso, righe=[(j, simbolo, posto)]): a fine seduta e si aprono i titoli
    (peso = quota del conto in tutto, n = quante quote) e IWM dall'altro lato per lo stesso valore; a fine seduta u si chiude. spy = SPY al 100%."""
    n = len(M.K)
    entrate = {}
    for p in piani:
        entrate.setdefault(p["e"], []).append(p)
    mesi = set(np.nonzero(M.fine_mese)[0]) if spy else set()
    E = CAPITALE
    pos = []                      # [tipo, chiave, verso, u, valore, uscita, scarto, simbolo, anno]
    r = np.zeros(n)
    info = dict(operazioni=0, spese=0.0, prestito=0.0, interessi_debito=0.0, sparite=0, non_comprate=0, margine_min=math.inf,
                margine_sotto=0, lordo_max=0.0, giorni_lordo_oltre_2=0, venduta=[], comprata=[], iwm=[], per_posizione=[], finestre=[])

    def apri(tipo, chiave, verso, notional, i, prezzo, scarto, simbolo, uscita, anno):
        barra = M.fr[chiave][i] if tipo == "fondo" else M.c_r[i, chiave]
        adj = M.fa[chiave][i] if tipo == "fondo" else M.c_a[i, chiave]
        u = notional * barra / (prezzo * adj)
        spesa = costo(notional, prezzo, scarto, verso < 0)
        pos.append([tipo, chiave, verso, u, notional, uscita, scarto, simbolo, anno, notional])
        info["operazioni"] += 1
        return spesa

    def chiudi(x, i, prezzo):
        info["operazioni"] += 1
        return costo(x[4], prezzo, x[6], x[2] > 0)

    for i in range(0, n):
        attivo = bool(pos) or i in entrate or spy
        if not attivo:
            r[i] = M.cont[i]
            E *= 1 + r[i]
            continue
        inizio = E
        lungo = sum(x[4] for x in pos if x[2] > 0)
        corto = sum(x[4] for x in pos if x[2] < 0)
        g = M.cont[i] * max(0.0, inizio - lungo)
        interessi_debito = DEBITO * max(0.0, lungo - inizio - (corto if compensato else 0.0)) * M.giorni[i] / 360
        g -= interessi_debito
        info["interessi_debito"] += interessi_debito
        spese = 0.0
        resta = []
        for x in pos:
            tipo, chiave, verso, u, vecchio, uscita = x[:6]
            barra = M.fr[chiave][i] if tipo == "fondo" else M.c_r[i, chiave]
            nuovo = u * (M.fa[chiave][i] if tipo == "fondo" else M.c_a[i, chiave])
            sparito = tipo == "titolo" and M.ultimo[chiave] <= i and M.ultimo[chiave] < n - 1
            prezzo = barra
            if uscita == i and not sparito:
                prezzo = M.asta(i, x[7], barra, tipo == "fondo")
                nuovo *= prezzo / barra
            g += verso * (nuovo - vecchio)
            if verso < 0:
                p = prestito * vecchio * M.giorni[i] / 365
                g -= p
                info["prestito"] += p
            x[4] = nuovo
            if uscita == i or sparito:
                spese += chiudi(x, i, prezzo)
                info["sparite"] += int(sparito and uscita != i)
                if x[7] not in ("SPY", "IWM"):
                    info["per_posizione"].append((x[8], x[7], verso, nuovo / x[9] - 1))
            else:
                resta.append(x)
        pos = resta

        if spy and (i == 0 or i in mesi or i in entrate or any(p["u"] == i for p in piani)):      # SPY al 100%
            adesso = inizio + g - spese
            mio = [x for x in pos if x[7] == "SPY"]
            prezzo = M.fr["SPY"][i]
            if i in entrate or any(p["u"] == i for p in piani):
                prezzo = M.asta(i, "SPY", prezzo, True)
            if not mio:
                spese += apri("fondo", "SPY", 1, adesso, i, prezzo, 0.0002, "SPY", -1, 0)
            else:
                x = mio[0]
                dv = adesso - x[4]
                if abs(dv) > 1e-9:
                    spese += costo(abs(dv), prezzo, 0.0002, dv < 0)
                    x[3] *= adesso / x[4]
                    x[4] = adesso
                    info["operazioni"] += 1

        for p in entrate.get(i, []):
            adesso = inizio + g - spese
            fatto = 0.0
            quota = p["peso"] * adesso / p["n"]                  # n = quote scritte: chi salta lascia la quota vuota
            for j, simbolo, posto in p["righe"]:
                k = M.k_di[j]
                if not M.vivo[i, k] or M.ultimo[k] < i:
                    info["non_comprate"] += 1
                    continue
                prezzo = M.asta(i, simbolo, M.c_r[i, k])
                notional = quota if p["verso"] > 0 else math.floor(quota / prezzo) * prezzo
                if notional <= 0:
                    info["non_comprate"] += 1
                    continue
                spese += apri("titolo", k, p["verso"], notional, i, prezzo, 0.0002 if posto <= 100 else 0.0005, simbolo, p["u"], p["anno"])
                fatto += notional
            pi = M.asta(i, "IWM", M.fr["IWM"][i], True)
            cop = math.floor(fatto / pi) * pi
            if cop > 0:
                spese += apri("fondo", "IWM", -p["verso"], cop, i, pi, 0.0002, "IWM", p["u"], p["anno"])
            info["comprata" if p["verso"] > 0 else "venduta"].append(fatto / (p["peso"] * adesso))
            if fatto:
                info["iwm"].append(cop / fatto)

        g -= spese
        info["spese"] += spese
        E = inizio + g
        r[i] = g / inizio
        minimo = lordo = 0.0
        for x in pos:
            v = x[4]
            lordo += v
            if x[2] > 0:
                minimo += (0.30 if x[0] == "fondo" else 0.25) * v
            elif x[0] == "fondo":
                minimo += 0.30 * v
            else:
                prezzo = M.c_r[i, x[1]]
                q = v / prezzo
                minimo += max(2.5 * q, v) if prezzo < 5 else max(5 * q, 0.30 * v)
        if minimo > 0:
            info["margine_min"] = min(info["margine_min"], E / minimo)
            info["margine_sotto"] += int(E < minimo)
        info["lordo_max"] = max(info["lordo_max"], lordo / E)
        info["giorni_lordo_oltre_2"] += int(lordo / E > 2.005)
    info["finale"] = E
    assert info["margine_sotto"] == 0, "margine sotto il minimo: la chiusura forzata non e' scritta"
    r[1] = (1 + r[0]) * (1 + r[1]) - 1                       # le spese del primo acquisto (V3) restano nella serie
    return pd.Series(r[1:], index=M.K[1:]), info
