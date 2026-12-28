"""Prova 206: il conto. Ogni posizione stesso peso (al massimo 4%), il resto nell'indice (SPY o IWM); niente debito né corti. Vedi AMBIGUITA.md 15-17."""
import numpy as np, pandas as pd

PESO_MAX, SCARTO = 0.04, 0.25
C_INDICE, TASSA = 0.0002, 0.0000206


def uscite(B, buco=10):
    """fine[t, j]: ultima barra del tratto continuo (vuoti di al più `buco` sedute) che contiene la seduta t."""
    n, k = B.shape; fine = np.zeros((n, k), "int32")
    for j in range(k):
        idx = np.flatnonzero(B[:, j])
        if not len(idx): continue
        tagli = np.flatnonzero(np.diff(idx) > buco + 1); ultimi = np.append(idx[tagli], idx[-1]); primi = np.append(idx[0], idx[tagli + 1])
        for a, z in zip(primi, ultimi): fine[a:z + 1, j] = z
    return fine


def simula(eventi, P, B, fine, M, H, moltiplica=1.0, taglio=0.0):
    """eventi: dict con e (seduta d'entrata), col, costo (per lato), cancellato. P: chiusure portate avanti. M: chiusure dell'indice.
    moltiplica: fattore sulle spese dei titoli. taglio: perdita in più sull'ultimo prezzo dei cancellati.
    Restituisce (rendimenti giornalieri, posizioni aperte, operazioni, peso più grande visto)."""
    n = len(M); per = {}
    for ev in eventi: per.setdefault(ev["e"], []).append(ev)
    pos = {}; m = (1 - C_INDICE) / M[0]; prec = 1.0; rend = np.zeros(n); aperti = np.zeros(n); peso_max = 0.0; oper = []
    for t in range(n):
        cassa = 0.0; evento = False
        for col in [c for c, x in pos.items() if x["x"] == t]:
            x = pos.pop(col); c = x["costo"] * moltiplica; o = oper[x["k"]]
            v = x["q"] * P[t, col] * (1 - (taglio if o["sparito"] and o["cancellato"] else 0.0))
            cassa += v * (1 - c - TASSA); o["valore_uscita"] = v / x["q"]; evento = True
        nuovi = []
        for ev in per.get(t, []):
            col = ev["col"]
            if col in pos or col in [z["col"] for z in nuovi] or not B[t, col]: continue
            nuovi.append(ev); evento = True
        nomi = list(pos); v = {c: pos[c]["q"] * P[t, c] for c in nomi}
        tot = m * M[t] + cassa + sum(v.values())
        num = len(pos) + len(nuovi)
        if num:
            obj = min(PESO_MAX, 1.0 / num) * tot
            fuori = [c for c in nomi if abs(v[c] / obj - 1) > SCARTO]
            if evento or fuori:
                D = dict(v)
                for c in fuori: D[c] = obj
                for ev in nuovi: D[ev["col"]] = obj
                if evento and num > 1.0 / PESO_MAX: D = {c: obj for c in D}           # oltre 25 titoli: tutti a 1/n
                if sum(D.values()) > tot + 1e-12: D = {c: obj for c in D}
                costi = {z["col"]: z["costo"] * moltiplica for z in nuovi} | {c: pos[c]["costo"] * moltiplica for c in nomi}
                spesa = sum(abs(D[c] - v.get(c, 0.0)) * costi[c] + max(v.get(c, 0.0) - D[c], 0.0) * TASSA for c in D)
                nuovo_m = m * M[t] + cassa - (sum(D.values()) - sum(v.values())) - spesa
                d = nuovo_m - m * M[t]; nuovo_m -= abs(d) * C_INDICE + max(-d, 0.0) * TASSA
                if nuovo_m < 0:                                                        # niente debito: si riducono le posizioni
                    f = 1 + nuovo_m / sum(D.values()); D = {c: a * f for c, a in D.items()}; nuovo_m = 0.0
                for ev in nuovi:
                    col = ev["col"]; z = int(fine[t, col]); x = t + H; sparito = z < n - 1 and z + 1 <= x
                    x = z + 1 if sparito else x
                    pos[col] = dict(q=0.0, x=x, costo=ev["costo"], k=len(oper))
                    oper.append(dict(ev, x=min(x, n - 1), chiusa=x <= n - 1, sparito=bool(sparito)))
                for c in D: pos[c]["q"] = D[c] / P[t, c]
                m = nuovo_m / M[t]
            else:
                m += cassa / M[t]
        elif cassa:                                                                    # è uscito l'ultimo titolo: tutto torna nell'indice
            m += cassa * (1 - C_INDICE) / M[t]
        tot = m * M[t] + sum(x["q"] * P[t, c] for c, x in pos.items())
        assert m >= -1e-12
        rend[t] = tot / prec - 1; prec = tot; aperti[t] = len(pos)
        if pos: peso_max = max(peso_max, max(x["q"] * P[t, c] for c, x in pos.items()) / tot)
    for o in oper:
        if "valore_uscita" not in o: o["valore_uscita"] = P[o["x"], o["col"]]
    return rend, aperti, oper, peso_max


def operazioni(oper, P, M):
    """Rendimento di ogni operazione meno l'indice sugli stessi giorni, prima delle spese (prima) e dopo (dopo)."""
    R = []
    for o in oper:
        r = o["valore_uscita"] / P[o["e"], o["col"]] - 1; m = M[o["x"]] / M[o["e"]] - 1
        netto = (1 + r) * (1 - o["costo"] - TASSA) / (1 + o["costo"]) - 1
        R.append(dict(o, titolo=r, indice_stessi_giorni=m, prima=r - m, dopo=netto - m))
    return pd.DataFrame(R)
