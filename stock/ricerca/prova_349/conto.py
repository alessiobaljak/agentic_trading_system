"""Il conto giorno per giorno della prova 349. Tutti i costi sono elencati in AMBIGUITA.md."""
import math
import numpy as np

SERIE_SPESA, PFF_SPESA, SPY_SPESA = 0.0015, 0.0005, 0.0002
ASTA, SEC, TAF, TAF_MAX = 0.0043, 20.6e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def uscita(giorni, e):
    """Ultima seduta del mese di entrata se restano almeno 3 sedute, altrimenti del mese dopo (mai oltre l'ultimo giorno dei dati)."""
    mesi = giorni.month.to_numpy() + 12 * giorni.year.to_numpy()
    fine = int(np.searchsorted(mesi, mesi[e], side="right")) - 1
    if fine - e >= 3: return fine
    return int(np.searchsorted(mesi, mesi[e] + 1, side="right")) - 1


def conto(M, casi, copertura=True, spy=False, spese_serie=SERIE_SPESA, prestito=PRESTITO, capitale=10000.0, compensa=False):
    """M = mercato: giorni, tasso (per seduta), cal (giorni di calendario), pff/spy con c, asta, div, basso; casi = lista di dict
    (e, x, c = chiusure per seduta, asta = prezzo d'esecuzione per seduta, div per seduta, dec = prezzo noto prima dell'ordine di entrata)."""
    N = len(M["giorni"]); P, S = M["pff"], M["spy"]
    entra, esce = {}, {}
    for i, k in enumerate(casi): entra.setdefault(k["e"], []).append(i); esce.setdefault(k["x"], []).append(i)
    cassa, E = capitale, capitale; q, sh, qs = {}, 0, 0
    r = np.zeros(N); tot = dict(spese=0.0, prestito=0.0, debito=0.0, interessi=0.0, cedole=0.0)
    inv, corto, lordo_max, margine_min, saltati = np.zeros(N), np.zeros(N), 0.0, 9.9, 0

    def scambia(dq, prezzo, scarto):
        nonlocal cassa
        if dq == 0: return
        v = abs(dq) * prezzo; costo = v * scarto + abs(dq) * ASTA
        if dq < 0: costo += v * SEC + min(abs(dq) * TAF, TAF_MAX)
        cassa -= dq * prezzo + costo; tot["spese"] += costo

    lunghi, corti = 0.0, 0.0
    for t in range(N):
        libero = E - lunghi                                           # contanti non investiti alla chiusura di ieri
        if compensa: libero += corti
        i = libero * M["tasso"][t] if libero > 0 else libero * DEBITO * M["cal"][t] / 360
        cassa += i; tot["interessi" if libero > 0 else "debito"] += i
        b = corti * prestito * M["cal"][t] / 365; cassa -= b; tot["prestito"] += b
        ced = sum(n * casi[k]["div"].get(t, 0.0) for k, n in q.items()) + qs * S["div"][t] - sh * P["div"][t]
        cassa += ced; tot["cedole"] += ced
        evento = t in entra or t in esce
        fine_mese = t + 1 == N or M["giorni"][t].month != M["giorni"][t + 1].month
        if fine_mese and not evento and E > 0 and (lunghi + corti) / E > 2.0: evento = True
        for k in esce.get(t, []):
            if k in q: scambia(-q.pop(k), casi[k]["asta"][t], spese_serie)
        if evento or (spy and (fine_mese or t == 0)):
            nuovi = [k for k in entra.get(t, []) if casi[k]["x"] > t]
            aperti = list(q) + nuovi
            peso = min(1 / 8, 1 / len(aperti)) if aperti else 0.0
            valore = 0.0
            for k in aperti:
                c = casi[k]; dec = c["dec"] if k in nuovi else c["c"][t - 1]
                n = int(peso * E / dec)
                scambia(n - q.get(k, 0), c["asta"][t], spese_serie); q[k] = n; valore += n * dec
            if copertura:
                nuovo = int(valore / P["c"][t - 1]) if t else 0
                calo = any(P["basso"][u] for u in (t, t - 1) if u >= 0)
                if calo and nuovo > sh: nuovo = sh; saltati += 1
                if t == N - 1: nuovo = 0
                scambia(-(nuovo - sh), P["asta"][t], PFF_SPESA); sh = nuovo
            if spy:
                n = int(E / S["c"][t - 1]) if t else int(E / S["c"][t])
                if t == N - 1: n = qs
                scambia(n - qs, S["c"][t], SPY_SPESA); qs = n
        lunghi = sum(n * casi[k]["c"][t] for k, n in q.items()) + qs * S["c"][t]
        corti = sh * P["c"][t]
        nuovo_E = cassa + lunghi - corti
        r[t] = nuovo_E / E - 1; E = nuovo_E
        inv[t], corto[t] = (lunghi - qs * S["c"][t]) / E, corti / E
        lordo_max = max(lordo_max, (lunghi + corti) / E)
        richiesto = 0.25 * (lunghi - qs * S["c"][t]) + 0.30 * qs * S["c"][t] + max(0.30 * corti, 5 * sh)
        if richiesto > 0: margine_min = min(margine_min, E / richiesto)
    return dict(r=r, finale=E, investito=inv, corto=corto, lordo_max=lordo_max, margine_min=margine_min, coperture_saltate=saltati, **tot)
