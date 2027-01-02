"""Prova 369: il conto di 10.000 $, giorno per giorno. Acquisti all'apertura, uscite in chiusura, SPY (lungo o venduto a quote intere) nei due istanti."""
import mattoni as MT            # prima di numpy
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri

import scelta

SEC, TAF, TAF_MAX, CAT = 20.60 / 1e6, 0.000166, 8.30, 0.000003


def segnali(B, regole_anno):
    """Per ogni giorno di segnale i candidati in ordine: (serie, uscita, numero di regole vere). Le regole sono quelle dell'anno del giorno d'entrata."""
    giorni = B["giorni"]
    out = [[] for _ in giorni]
    anno_entrata = np.r_[giorni.year[1:], giorni.year[-1] + 1]
    anno_riga = anno_entrata[B["g"]]
    for anno, regole in regole_anno.items():
        righe = np.flatnonzero(anno_riga == anno)
        if not regole or not len(righe):
            continue
        M = B["M"][righe]
        V = np.column_stack([scelta.maschera(M, r["combo"]) for r in regole])          # colonne in ordine di voto
        n = V.sum(1)
        x = np.flatnonzero(n)
        prima = V[x].argmax(1)
        tab = pd.DataFrame(dict(g=B["g"][righe][x], n=n[x], med=B["med"][righe][x], s=B["serie"][righe][x], h=[regole[p]["uscita"] for p in prima]))
        tab = tab.sort_values(["g", "n", "med", "s"], ascending=[True, False, False, True], kind="stable")
        for g, s, h, k in zip(tab.g, tab.s, tab.h, tab.n):
            out[g].append((int(s), int(h), int(k)))
    return out


def simula(B, cand, coperta_sempre=False, prestito=0.03, caso=None, registra=None, traccia=None):
    """coperta_sempre: versione B. caso=(piano, generatore): segnale rimescolato. Rende (serie dei rendimenti, registro del conto)."""
    giorni, O, C, R = B["giorni"], B["O"], B["C"], B["R"]
    S = MT.spy()
    prec = S.loc[:giorni[0]].index[-2]
    idx = pd.DatetimeIndex([prec]).append(giorni)
    So, Sc = S.o.reindex(idx).to_numpy(), S.c.reindex(idx).to_numpy()
    Go, Gc, su = S.grezzo_o.reindex(idx).to_numpy(), S.grezzo_c.reindex(idx).to_numpy(), S.su.reindex(idx).to_numpy()
    calo = np.r_[False, Gc[1:] / Gc[:-1] - 1 <= -0.10]
    tasso = contanti_giornalieri(giorni).to_numpy()
    if "_top" not in B:                                # una volta sola: il rimescolato richiama il conto 100 volte
        B["_top"], B["_universo"] = set(), {}
        for g, s, r in zip(B["g"].tolist(), B["serie"].tolist(), B["rango"].tolist()):
            B["_universo"].setdefault(g, []).append(s)
            if r <= 100:
                B["_top"].add((g, s))
    top, universo = B["_top"], B["_universo"]
    cassa, q, stato = 10000.0, 0.0, None               # q = unità di SPY al prezzo corretto (negative = venduto)
    mani = {}                                          # serie -> [unità, indice di uscita, scarto, prezzo d'entrata, giorno d'entrata]
    eq_prec, val_prec, spy_prec = 10000.0, 0.0, 0.0
    rend, D = [], dict(operazioni=0, scarto=0.0, tasse=0.0, prestito=0.0, debito=0.0, interessi=0.0, quota_azioni=[], copertura=[], massimo_lordo=0.0, trade=[], piano=[], cassa_min=0.0, senza_barra_uscita=0)

    def tasse(valore, grezzo):
        az = valore / grezzo
        t = valore * SEC + min(az * TAF, TAF_MAX) + az * CAT
        D["tasse"] += t
        return t

    def scambia_spy(dv, prezzo, grezzo, dove):
        """dv = valore di SPY (a prezzo di mercato) da comprare (+) o vendere (-)."""
        nonlocal cassa, q
        if abs(dv) < 1e-9:
            return
        cassa -= dv + abs(dv) * 0.0002
        D["scarto"] += abs(dv) * 0.0002
        if dv < 0:
            cassa -= tasse(-dv, grezzo)
        else:
            cassa -= abs(dv) / grezzo * CAT
            D["tasse"] += abs(dv) / grezzo * CAT
        q += dv / prezzo
        if traccia is not None:
            traccia.append(("SPY", dove, dv / prezzo, prezzo, dv))

    def sistema_spy(lungo, prezzo, grezzo, val_azioni, vietato, dove):
        v = q * prezzo
        if lungo:
            if v < 0:
                scambia_spy(-v, prezzo, grezzo, dove); v = 0.0
            if cassa > 0:
                scambia_spy(cassa / (1.0002 + CAT / grezzo), prezzo, grezzo, dove)
            elif cassa < 0:
                scambia_spy(max(cassa / (1 - 0.0002 - SEC - (TAF + CAT) / grezzo), -q * prezzo), prezzo, grezzo, dove)
        else:
            if v > 0:
                scambia_spy(-v, prezzo, grezzo, dove); v = 0.0
            n = round(val_azioni / grezzo)
            ora = round(-v / grezzo)
            if n != ora and not (vietato and n > ora):
                scambia_spy(-n * grezzo - v, prezzo, grezzo, dove)

    for i, giorno in enumerate(giorni):
        k = i + 1                                       # indice nei vettori dello SPY
        # interessi sui soldi liberi e prestito sullo SPY venduto, sulle posizioni della sera prima
        interessi = max(0.0, cassa + min(0.0, spy_prec)) * tasso[i]
        costo = max(0.0, -spy_prec) * prestito * (giorno - idx[k - 1]).days / 360.0
        debito = max(0.0, val_prec + max(0.0, spy_prec) - eq_prec) * 0.0675 * (giorno - idx[k - 1]).days / 360.0          # comprato oltre il 100% (sera prima)
        cassa += interessi - costo - debito
        D["debito"] += debito
        D["interessi"] += interessi; D["prestito"] += costo
        lungo = (not coperta_sempre) and bool(su[k - 1])
        prima_o = {s: (O[i, s] if O[i, s] > 0 else C[i - 1, s]) for s in mani}
        val_o = sum(p[0] * prima_o[s] for s, p in mani.items())
        eq_o = cassa + val_o + q * So[k]
        comprati = []
        if i > 0:
            liberi = 20 - len(mani)
            if caso is None:
                lista = cand[i - 1]
            else:
                piano, gen = caso
                ammessi = [s for s in universo.get(i - 1, []) if s not in mani and O[i, s] > 0]
                scelti = gen.choice(ammessi, size=min(len(piano[i]), len(ammessi)), replace=False) if piano[i] else []
                lista = [(int(s), h, 0) for s, h in zip(scelti, piano[i])]
            for s, h, nr in lista:
                if liberi <= 0:
                    break
                if s in mani or not O[i, s] > 0:
                    continue
                sc = 0.0002 if (i - 1, s) in top else 0.0005
                spazio = (eq_o - val_o) / (1 + sc + 1e-5)
                importo = min(0.05 * eq_prec, spazio)
                if importo < 1:
                    break
                px = O[i, s]
                grezzo = R[i - 1, s] if R[i - 1, s] > 0 else px
                g_o = R[i, s] * px / C[i, s] if R[i, s] > 0 else grezzo
                cassa -= importo * (1 + sc) + importo / g_o * CAT
                D["scarto"] += importo * sc; D["tasse"] += importo / g_o * CAT
                mani[s] = [importo / px, i + h - 1, sc, px, i]
                val_o += importo
                liberi -= 1
                comprati.append(h)
                if traccia is not None:
                    traccia.append((s, "apertura", importo / px, px, importo))
        D["piano"].append(comprati)
        if comprati or stato != lungo:
            sistema_spy(lungo, So[k], Go[k], val_o, calo[k - 1], "apertura")
            stato = lungo
        D["cassa_min"] = min(D["cassa_min"], (cassa + min(0.0, q * So[k]) if not lungo else cassa) / eq_o)
        D["massimo_lordo"] = max(D["massimo_lordo"], (val_o + abs(q * So[k])) / eq_o)
        venduti = [s for s, p in mani.items() if p[1] == i]
        for s in venduti:
            u, _, sc, px_in, g_in = mani.pop(s)
            px = C[i, s]
            v = u * px
            ultimo = R[: i + 1, s]
            grezzo = ultimo[np.isfinite(ultimo)][-1]
            if not np.isfinite(R[i, s]):
                D["senza_barra_uscita"] += 1
            cassa += v * (1 - sc) - tasse(v, grezzo)
            D["scarto"] += v * sc
            D["operazioni"] += 1
            D["trade"].append((g_in, i, s, px_in, px, px * (1 - sc) / (px_in * (1 + sc)) - 1, (px / px_in - 1) - (Sc[k] / So[idx.get_loc(giorni[g_in])] - 1)))
            if traccia is not None:
                traccia.append((s, "chiusura", -u, px, -v))
        val_c = sum(p[0] * C[i, s] for s, p in mani.items())
        if venduti:
            sistema_spy(lungo, Sc[k], Gc[k], val_c, calo[k - 1] or calo[k], "chiusura")
        eq = cassa + val_c + q * Sc[k]
        rend.append(eq / eq_prec - 1)
        if traccia is not None:
            traccia.append(("SERA", giorno, cassa, q, q * Sc[k], val_c, eq, interessi, costo, {s: (p[0], C[i, s]) for s, p in mani.items()}))
        D["quota_azioni"].append(val_c / eq)
        if not lungo and val_c > 0:
            D["copertura"].append(-q * Sc[k] / val_c)
        eq_prec, val_prec, spy_prec = eq, val_c, q * Sc[k]
    D["finale"] = eq_prec
    return pd.Series(rend, index=giorni), D
