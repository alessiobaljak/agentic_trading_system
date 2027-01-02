"""Prova 370: il conto di 10.000 $ giorno per giorno. Si decide alla chiusura dell'ultima seduta della settimana, si opera all'apertura dopo.
I prezzi sono quelli corretti (dividendi dentro: chi e' venduto li paga); quote intere e soglie di prezzo col prezzo grezzo del giorno."""
import comune as K
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri

SEC, TAF, TAF_MAX, CAT = 20.60 / 1e6, 0.000166, 8.30, 0.000003
POSTI, SOGLIA = 25, 100


def carica(cartella="vero/"):
    T = np.load(K.P + cartella + "tavole.npz"); S = np.load(K.P + cartella + "S.npz")
    giorni = pd.DatetimeIndex(T["giorni"].astype("datetime64[ns]"))
    B = {k: T[k] for k in ("O", "C", "L", "R", "Cg")}
    B.update(giorni=giorni, colonne=T["colonne"], g=S["g"], serie=S["serie"], med=S["med"], rango=S["rango"], data=S["data"])
    el = pd.read_csv(K.D + "titoli_alpaca.csv", keep_default_na=False)
    facili = set(el.simbolo[el.facile_prestito.astype(str).eq("True") & el.vendibile_scoperto.astype(str).eq("True")])
    B["facile"] = np.array([c.split("~")[0] in facili for c in B["colonne"]])
    s = pd.read_csv(K.D + "SPY.csv", parse_dates=["Date"]).set_index("Date").loc[:"2024-12-31"]
    a = s["Adj Close"]
    spy = pd.DataFrame(dict(c=a, o=s.Open * a / s.Close, grezzo_o=s.Open, grezzo_c=s.Close, su=a > a.rolling(200).mean(), min=s.Low * a / s.Close))
    B["spy_storia"] = spy
    return B


def ordini(B, punteggio, caso=None):
    """Per ogni giorno di decisione: le serie dell'universo dalla piu' alta alla piu' bassa (parita': piu' scambi), con il loro rango per scambi.
    caso = generatore: i punteggi si rimescolano fra i titoli di ogni settimana."""
    ok = np.flatnonzero(np.isfinite(punteggio))
    ok = ok[np.argsort(B["g"][ok], kind="stable")]
    giorni, inizio = np.unique(B["g"][ok], return_index=True)
    out = {}
    for g, a, b in zip(giorni.tolist(), inizio, np.r_[inizio[1:], len(ok)]):
        x = ok[a:b]
        p = punteggio[x] if caso is None else caso.permutation(punteggio[x])
        x = x[np.lexsort((-B["med"][x], -p))]
        out[g] = (B["serie"][x].tolist(), dict(zip(B["serie"][x].tolist(), B["rango"][x].tolist())))
    return out


def simula(B, decisioni, versione, prestito=0.03, traccia=None):
    """versione "A", "B" o "C". Rende (serie dei rendimenti dalla prima esecuzione, registro del conto). posizioni: serie -> [unita' (<0 venduto)]."""
    giorni, O, C, L, R, Cg, facile = B["giorni"], B["O"], B["C"], B["L"], B["R"], B["Cg"], B["facile"]
    S = B["spy_storia"]
    da = min(decisioni)                                  # prima decisione: il conto parte dalla seduta dopo
    sp = S.reindex(giorni)
    So, Sc, Go, Gc, Smin, su = (sp[k].to_numpy() for k in ("o", "c", "grezzo_o", "grezzo_c", "min", "su"))
    tasso = contanti_giornalieri(giorni).to_numpy()
    cassa, q, pos = 10000.0, 0.0, {}
    eq_prec, lunghi_prec, corti_prec, spy_prec, mese = 10000.0, 0.0, 0.0, 0.0, None
    rend = []
    D = dict(operazioni=0, scarto=0.0, tasse=0.0, prestito=0.0, debito=0.0, interessi=0.0, massimo_lordo=0.0, chiusure_forzate=0,
             saltati_prezzo=0, saltati_201=0, gamba_venduta=[], gamba_comprata=[], copertura=[], senza_barra=0)

    def paga(valore, grezzo, scarto):
        """Spese di uno scambio di `valore` dollari (>0 comprato, <0 venduto): escono dalla cassa."""
        nonlocal cassa
        v = abs(valore); az = v / grezzo
        t = az * CAT + (v * SEC + min(az * TAF, TAF_MAX) if valore < 0 else 0.0)
        cassa -= valore + v * scarto + t
        D["scarto"] += v * scarto; D["tasse"] += t

    for i in range(da + 1, len(giorni)):
        gg = (giorni[i] - giorni[i - 1]).days
        interessi = max(0.0, cassa - corti_prec - max(0.0, -spy_prec)) * tasso[i]          # il ricavato dei corti non rende
        costo = (corti_prec + max(0.0, -spy_prec)) * prestito * gg / 360.0
        debito = max(0.0, lunghi_prec - eq_prec) * 0.0675 * gg / 360.0
        cassa += interessi - costo - debito
        D["interessi"] += interessi; D["prestito"] += costo; D["debito"] += debito
        d = i - 1
        if d in decisioni:
            ordine, rango = decisioni[d]
            apre = {}
            def px(s):
                return O[i, s] if O[i, s] > 0 else C[d, s]
            def grezzo(s):
                return R[i, s] * px(s) / C[i, s] if R[i, s] > 0 else R[np.flatnonzero(np.isfinite(R[: i, s]))[-1], s]
            def sc(s):
                return 0.0002 if rango.get(s, 9999) <= 100 else 0.0005
            def limitato(s):                                    # regola SEC 201: -10% il giorno della decisione o gia' all'apertura
                prima = Cg[: d, s]; prima = prima[np.isfinite(prima)]
                basso = L[d, s] if np.isfinite(L[d, s]) else C[d, s]
                return bool((len(prima) and basso <= 0.9 * prima[-1]) or O[i, s] <= 0.9 * C[d, s])
            def muovi(s, unita):                                # compra (>0) o vende (<0) unita' del titolo s all'apertura
                paga(unita * px(s), grezzo(s), sc(s))
                pos[s] = pos.get(s, 0.0) + unita
                D["operazioni"] += 1
                if traccia is not None:
                    traccia.append((giorni[i], int(s), unita, px(s), grezzo(s), sc(s)))
                if abs(pos[s] * px(s)) < 1e-6:
                    del pos[s]
            tieni_su = set(ordine[:SOGLIA]); tieni_giu = set(ordine[-SOGLIA:])
            # uscite
            for s in list(pos):
                u = pos[s]
                if (u > 0 and s not in tieni_su) or (u < 0 and s not in tieni_giu):
                    if not O[i, s] > 0:
                        D["senza_barra"] += 1
                    muovi(s, -u)
            eq = cassa + sum(u * px(s) for s, u in pos.items()) + q * So[i]
            quota = 0.04 * eq
            nuovo_mese = mese != (giorni[i].year, giorni[i].month)
            mese = (giorni[i].year, giorni[i].month)
            if nuovo_mese:                                      # una volta al mese tutte e due le gambe al peso scritto
                for s in sorted(pos):
                    if not O[i, s] > 0:
                        continue
                    u = pos[s]
                    if u > 0:
                        muovi(s, quota / px(s) - u)
                    else:
                        n = int(quota // R[d, s]); ora = round(-u * px(s) / grezzo(s))
                        if n > ora and limitato(s):
                            D["saltati_201"] += 1; continue
                        if n != ora:
                            muovi(s, -(n * grezzo(s)) / px(s) - u)
            # entrate
            for s in ordine:
                if sum(u > 0 for u in pos.values()) >= POSTI:
                    break
                if s in pos or not O[i, s] > 0:
                    continue
                lunghi = sum(u * px(x) for x, u in pos.items() if u > 0)
                soldi = (eq - lunghi) / 1.001
                if soldi < 1:
                    break
                muovi(s, min(quota, soldi) / px(s))
            if versione == "C":
                for s in ordine[::-1]:
                    if sum(u < 0 for u in pos.values()) >= POSTI:
                        break
                    if s in pos or not O[i, s] > 0 or not facile[s]:
                        continue
                    n = int(quota // R[d, s])
                    if n == 0:
                        D["saltati_prezzo"] += 1; continue
                    if limitato(s):
                        D["saltati_201"] += 1; continue
                    muovi(s, -(n * grezzo(s)) / px(s))
            else:
                lunghi = sum(u * px(x) for x, u in pos.items() if u > 0)
                n = int(round(lunghi / Go[i])) if (versione == "B" or not su[d]) else 0
                ora = round(-q * So[i] / Go[i])
                vietato = Smin[d] <= 0.9 * Sc[d - 1] or So[i] <= 0.9 * Sc[d]
                if n != ora and not (vietato and n > ora):
                    dv = -n * Go[i] - q * So[i]
                    paga(dv, Go[i], 0.0002); q += dv / So[i]
                    if traccia is not None:
                        traccia.append((giorni[i], "SPY", dv / So[i], So[i], Go[i], 0.0002))
            eq = cassa + sum(u * px(s) for s, u in pos.items()) + q * So[i]
            lu = sum(u * px(s) for s, u in pos.items() if u > 0); co = -sum(u * px(s) for s, u in pos.items() if u < 0)
            D["massimo_lordo"] = max(D["massimo_lordo"], (lu + co + abs(q * So[i])) / eq)
            D["gamba_comprata"].append(lu / eq)
            if versione == "C":
                D["gamba_venduta"].append(co / eq)
            elif q < 0 and lu > 0:
                D["copertura"].append(-q * So[i] / lu)
        # chiusura del giorno
        lunghi = sum(u * C[i, s] for s, u in pos.items() if u > 0)
        corti = -sum(u * C[i, s] for s, u in pos.items() if u < 0)
        eq = cassa + lunghi - corti + q * Sc[i]
        margine = 0.25 * lunghi
        for s, u in pos.items():
            if u < 0:
                v = -u * C[i, s]
                ultimo = R[i, s] if R[i, s] > 0 else R[np.flatnonzero(np.isfinite(R[: i + 1, s]))[-1], s]
                az = v / ultimo * C[i, s] / C[i, s]
                margine += max(5 * az, 0.30 * v) if ultimo >= 5 else max(2.5 * az, v)
        if q < 0:
            margine += max(5 * -q * Sc[i] / Gc[i], 0.30 * -q * Sc[i])
        if eq < margine:                                   # chiusura forzata alla chiusura del giorno
            D["chiusure_forzate"] += 1
            for s, u in list(pos.items()):
                v = u * C[i, s]; paga(-v, R[i, s] if R[i, s] > 0 else C[i, s], 0.0005); del pos[s]
            if q:
                paga(-q * Sc[i], Gc[i], 0.0002); q = 0.0
            lunghi = corti = 0.0; eq = cassa
        rend.append(eq / eq_prec - 1)
        if traccia is not None:
            traccia.append(("SERA", giorni[i], cassa, q, Sc[i], {int(s): (u, C[i, s]) for s, u in pos.items()}, eq, interessi, costo, debito))
        eq_prec, lunghi_prec, corti_prec, spy_prec = eq, lunghi, corti, q * Sc[i]
    D["finale"] = eq_prec
    return pd.Series(rend, index=giorni[da + 1:]), D
