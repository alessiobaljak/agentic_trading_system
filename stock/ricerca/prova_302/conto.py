"""Prova 302: il motore del conto. Una posizione è un valore in dollari (negativo se corta) che segue il prezzo corretto (dividendi compresi)."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def spese(dollari, grezzo):
    """dollari scambiati: positivo compra, negativo vende."""
    if dollari == 0:
        return 0.0
    q = abs(dollari) / grezzo
    return COMM * q + (SEC * abs(dollari) + min(FINRA * q, FINRA_MAX) if dollari < 0 else 0.0)


def richiesta(v, grezzo):
    if v >= 0:
        return 0.25 * v
    q = -v / grezzo
    return max(2.5 * q, -v) if grezzo < 5 else max(5 * q, -0.30 * v)


def gira(M, ev, i0, peso, modo, zeri=None, posti=40, prestito=PRESTITO, compensa=False, frazioni=False, conto=10000.0):
    """ev: {giorno: [(intensità, col, cik, giorno d'uscita)]}; modo «iwm» o «zero» (corte scelte in zeri: {giorno: [(col, cik)] dalla più scambiata}). Rende (rendimenti, diario)."""
    K, P, RAW, A, AR, C = (M[k] for k in ("K", "P", "RAW", "A", "AR", "cont"))
    iwm_a, iwm_g = M["iwm_a"], M["iwm_g"]
    cassa, hval, pos = conto, 0.0, []                      # pos: [col, cik, valore, uscita, operazione]
    prima, lungo, corto = conto, 0.0, 0.0
    n = len(K) - i0
    out = np.zeros(n)
    d = dict(operazioni=0, corte=0, corte_zero_quote=0, corte_senza_compagna=0, forzate=0, spese=0.0, interessi=0.0, prestito=0.0, interessi_contanti=0.0, senza_barra=0,
             oltre_2_volte=0, esposizione_max=0.0, posti_pieni=0, scartati_posti=0, margine_min=9e9, da_lunghi=0.0, da_corti=0.0, da_copertura=0.0, posizioni_medie=0.0)
    ops = []
    for t, i in enumerate(range(i0, len(K))):
        if t:
            nd = (K[i] - K[i - 1]).days
            ii = max(0.0, lungo - prima - (corto if compensa else 0.0)) * DEBITO * nd / 360
            pp = corto * prestito * nd / 360
            cc = max(0.0, prima - lungo) * C[i]
            cassa += cc - ii - pp
            d["interessi"] += ii; d["prestito"] += pp; d["interessi_contanti"] += cc
            if hval:
                nuovo = hval * iwm_a[i] / iwm_a[i - 1]
                d["da_copertura"] += nuovo - hval; hval = nuovo
        resta = []
        for p in pos:
            c, cik, v, iu, op = p
            esce = iu == i
            px = A[i, c] if esce and A[i, c] > 0 else P[i, c]
            nuovo = v * px / P[i - 1, c]
            d["da_lunghi" if v > 0 else "da_corti"] += nuovo - v
            op["pnl"] += nuovo - v
            if esce:
                g = AR[i, c] if AR[i, c] > 0 else RAW[i, c]
                k = spese(-nuovo, g)
                cassa += nuovo - k; d["spese"] += k; op["pnl"] -= k; op["iu"] = i
            else:
                p[2] = nuovo; resta.append(p)
        pos = resta
        cand = ev.get(i, [])
        if cand:
            eq = cassa + hval + sum(p[2] for p in pos)
            tenute = {p[1] for p in pos}
            liberi = posti - sum(p[2] > 0 for p in pos)
            corte = [z for z in (zeri or {}).get(i, []) if z[1] not in tenute] if modo == "zero" else []
            usate = set()
            for inten, c, cik, iu in sorted(cand, key=lambda z: (-z[0], z[1])):
                if cik in tenute or iu <= i:
                    continue
                if not A[i, c] > 0:
                    d["senza_barra"] += 1; continue
                if liberi <= 0:
                    d["scartati_posti"] += 1; continue
                nuove = [(c, cik, peso * eq, AR[i, c])]
                if modo == "zero":
                    z = next((z for z in corte if z[1] not in tenute and z[1] != cik and z[1] not in usate and A[i, z[0]] > 0), None)
                    if z is None:
                        d["corte_senza_compagna"] += 1
                    else:
                        usate.add(z[1])
                        g = AR[i, z[0]]
                        q = peso * eq / g if frazioni else np.floor(peso * eq / g)
                        if q > 0:
                            nuove.append((z[0], z[1], -q * g, g))
                        else:
                            d["corte_zero_quote"] += 1
                for col, k_, amm, g in nuove:
                    costo = spese(amm, g)
                    v = amm * P[i, col] / A[i, col]
                    cassa -= amm + costo; d["spese"] += costo
                    d["da_lunghi" if amm > 0 else "da_corti"] += v - amm
                    op = dict(col=col, cik=k_, ii=i, iu=len(K), lato=1 if amm > 0 else -1, valore=abs(amm), pnl=v - amm - costo, intensita=inten if amm > 0 else 0.0)
                    ops.append(op)
                    pos.append([col, k_, v, iu, op]); tenute.add(k_)
                    d["operazioni" if amm > 0 else "corte"] += 1
                liberi -= 1
        L = sum(p[2] for p in pos if p[2] > 0)
        if modo == "iwm":
            q = L / iwm_g[i] if frazioni else np.floor(L / iwm_g[i])
            voglio = -q * iwm_g[i]
            delta = voglio - hval
            costo = spese(delta, iwm_g[i]) if abs(delta) > 1e-9 else 0.0
            cassa -= delta + costo; hval = voglio; d["spese"] += costo
        S = -sum(p[2] for p in pos if p[2] < 0) - hval
        eq = cassa + hval + sum(p[2] for p in pos)
        req = sum(richiesta(p[2], RAW[i, p[0]]) for p in pos) + (richiesta(hval, iwm_g[i]) if hval else 0.0)
        if req > 0:
            d["margine_min"] = min(d["margine_min"], eq / req)
        d["esposizione_max"] = max(d["esposizione_max"], (L + S) / eq)
        d["oltre_2_volte"] += int((L + S) / eq > 2.0001)
        d["posti_pieni"] += int(sum(p[2] > 0 for p in pos) >= posti)
        if eq < req:                                                     # chiusura forzata di tutto alla chiusura del giorno
            d["forzate"] += 1
            costo = sum(spese(-p[2], RAW[i, p[0]]) for p in pos) + (spese(-hval, iwm_g[i]) if hval else 0.0)
            cassa += hval + sum(p[2] for p in pos) - costo; d["spese"] += costo
            for p in pos:
                p[4]["iu"] = i
            pos, hval, L, S = [], 0.0, 0.0, 0.0
            eq = cassa
        lungo, corto = L, S
        d["posizioni_medie"] += len(pos) / n
        out[t] = eq / prima - 1
        prima = eq
    d["valore_finale"] = prima
    d["ops"] = ops
    return out, d
