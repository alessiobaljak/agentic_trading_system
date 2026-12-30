"""Prova 220: il conto (SPY più al massimo 10 titoli al 10%), senza debito e senza corti. Costi di stock/README.md (vedi AMBIGUITA.md, punto 14)."""
import numpy as np

PESO, POSTI = 0.10, 10
AZIONE, FINRA, SEC = 0.0043, 0.000166, 0.0000206      # $ per azione per lato; $ per azione venduta; quota del venduto


class Serie:
    """Una serie sulle sedute: v = chiusura corretta (portata avanti), x = prezzo d'asta riportato sulla serie corretta, raw = prezzo vero (portato avanti),
    barra = c'è la barra quel giorno, ultima = indice dell'ultima barra."""
    def __init__(self, v, x, raw, barra):
        self.v, self.x, self.raw, self.barra = v, x, raw, barra
        self.ultima = int(np.flatnonzero(barra)[-1]) if barra.any() else -1


def compra(s, t, extra=0.0): return AZIONE / s.raw[t] + extra
def vendi(s, t, extra=0.0): return (AZIONE + FINRA) / s.raw[t] + SEC + extra
def prezzo(s, t): return s.x[t] if np.isfinite(s.x[t]) else s.v[t]


def simula(eventi, S, spy, H, extra=0.0):
    """eventi: dict con e (seduta di entrata), k (serie), cik, ordine. S: {k: Serie}. spy: Serie. Rende (rendimenti giornalieri, quota impegnata, operazioni)."""
    n = len(spy.v); per = {}
    for ev in eventi: per.setdefault(ev["e"], []).append(ev)
    u = 1.0 / (1 + compra(spy, 0)) / prezzo(spy, 0); pos, rend, quota, oper, prec = [], np.zeros(n), np.zeros(n), [], 1.0
    for t in range(n):
        for p in [p for p in pos if p["esce"] == t]:
            s = S[p["k"]]; incasso = p["q"] * prezzo(s, t) * (1 - vendi(s, t, extra))
            u += incasso / (1 + compra(spy, t)) / prezzo(spy, t); pos.remove(p); oper[p["n"]]["uscita"] = t
        for ev in sorted(per.get(t, []), key=lambda z: z["ordine"]):
            s = S[ev["k"]]
            if len(pos) >= POSTI or any(p["cik"] == ev["cik"] for p in pos) or not s.barra[t]: continue
            tot = u * spy.v[t] + sum(p["q"] * S[p["k"]].v[t] for p in pos)
            val = min(PESO * tot, u * prezzo(spy, t))
            if val <= 1e-12: continue
            u -= val / prezzo(spy, t)
            q = val * (1 - vendi(spy, t)) / (1 + compra(s, t, extra)) / prezzo(s, t)
            esce = t + H
            if s.ultima < min(esce, n - 1): esce = max(s.ultima, t + 1)          # il titolo sparisce prima: ultima chiusura
            pos.append(dict(k=ev["k"], cik=ev["cik"], q=q, esce=esce, n=len(oper))); oper.append(dict(ev, uscita=None))
        impegno = sum(p["q"] * S[p["k"]].v[t] for p in pos); tot = u * spy.v[t] + impegno
        assert u >= -1e-12
        rend[t] = tot / prec - 1; prec = tot; quota[t] = impegno / tot
    return rend, quota, oper


def solo_spy(spy):
    u = 1.0 / (1 + compra(spy, 0)) / prezzo(spy, 0); eq = u * spy.v
    return np.diff(np.concatenate([[1.0], eq])) / np.concatenate([[1.0], eq[:-1]])


def totale(r): return float(np.prod(1 + r) - 1)
def discesa(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r)]); return float((eq / np.maximum.accumulate(eq) - 1).min())
def criterio(r, m): return totale(r) > totale(m) and discesa(r) >= discesa(m)
