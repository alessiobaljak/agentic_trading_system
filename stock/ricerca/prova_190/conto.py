"""Prova 190: il conto (SPY più al massimo 20 titoli al 5%), senza debito e senza corti."""
import numpy as np, pandas as pd

PESO, POSTI = 0.05, 20
C_TITOLI, C_ALTA, C_SPY, TASSA = 0.0005, 0.0015, 0.0002, 0.0000206


def simula(eventi, P, B, S, i0, H, costo=C_TITOLI):
    """eventi: lista di dict con e (indice di seduta), col (colonna), ordine (più grande prima).
    P: sedute x titoli, chiusure portate avanti; B: vero se quel giorno c'è una barra; S: chiusure dello SPY.
    Restituisce (serie giornaliera dei rendimenti del conto da i0, posizioni aperte, operazioni)."""
    n = len(S); per = {}
    for ev in eventi: per.setdefault(ev["e"], []).append(ev)
    spy = (1.0 - C_SPY) / S[i0]; pos = {}; prec = 1.0; rend = np.zeros(n - i0); aperti = np.zeros(n - i0); oper = []
    for t in range(i0, n):
        for col in [c for c, x in pos.items() if x[1] == t]:
            q, X, k = pos.pop(col); v = q * P[t, col]
            spy += v * (1 - costo - TASSA) / (S[t] * (1 + C_SPY))
        for ev in sorted(per.get(t, []), key=lambda z: (-z["ordine"], z["col"])):
            col = ev["col"]
            if col in pos or len(pos) >= POSTI or not B[t, col]: continue
            tot = spy * S[t] + sum(x[0] * P[t, c] for c, x in pos.items())
            v = min(PESO * tot, spy * S[t])
            if v <= 1e-12: continue
            spy -= v / S[t]; q = v * (1 - C_SPY - TASSA) / (1 + costo) / P[t, col]
            pos[col] = (q, t + H, len(oper)); oper.append(dict(ev, x=min(t + H, n - 1), chiusa=t + H <= n - 1))
        tot = spy * S[t] + sum(x[0] * P[t, c] for c, x in pos.items())
        assert spy >= -1e-12
        rend[t - i0] = tot / prec - 1; prec = tot; aperti[t - i0] = len(pos)
    return rend, aperti, oper


def operazioni(oper, P, S, costo=C_TITOLI):
    """Rendimento di ogni operazione meno lo SPY sugli stessi giorni, prima e dopo le spese."""
    R = []
    for o in oper:
        r = P[o["x"], o["col"]] / P[o["e"], o["col"]] - 1; m = S[o["x"]] / S[o["e"]] - 1
        netto = (1 + r) * (1 - costo - TASSA) / (1 + costo) - 1
        spy = (1 + m) * (1 - C_SPY - TASSA) / (1 + C_SPY) - 1
        R.append(dict(o, titolo=r, spy=m, prima=r - m, dopo=netto - m, dopo_con_spy=netto - spy))
    return pd.DataFrame(R)
