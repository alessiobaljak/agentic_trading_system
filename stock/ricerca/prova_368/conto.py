"""Prova 368: il conto (versioni A, B, C) con tutte le spese di stock/README.md. Un punteggio per riga -> serie giornaliera."""
import math
from pathlib import Path
import numpy as np, pandas as pd

D = Path(__file__).resolve().parents[1] / "dati"
BASE = 10_000.0
SEC, FINRA, FINRA_MAX, REGISTRO = 20.60e-6, 0.000166, 8.30, 0.000003
DEBITO = 0.0675


class Mercato:
    """Prezzi sul calendario; l'ultima colonna (indice S) è lo SPY con i dividendi."""

    def __init__(self, conto, righe):
        cal = pd.DatetimeIndex(conto["cal"]); self.cal = cal; T = len(cal)
        spy = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(cal)
        f = spy["Adj Close"] / spy.Close
        self.o = np.column_stack([conto["o"], spy.Open * f]); self.c = np.column_stack([conto["c"], spy["Adj Close"]])
        self.cr = np.column_stack([conto["cr"], spy.Close])
        self.S = self.o.shape[1] - 1
        self.spy_r = (spy["Adj Close"] / spy["Adj Close"].shift(1) - 1).to_numpy()
        self.spy_rmin = (spy.Low * f / spy["Adj Close"].shift(1) - 1).to_numpy()
        self.U, self.LIQ = conto["U"], conto["LIQ"]
        finito = np.isfinite(conto["c"])
        ultimo = T - 1 - np.argmax(finito[::-1], axis=0)
        self.ultimo = np.append(np.where(ultimo < T - 1, ultimo, -1), -1)         # seduta in cui la serie finisce
        tit = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
        facile = set(tit.index[tit.facile_prestito.astype(str) == "True"])
        self.difficile = np.array([s not in facile for s in conto["simboli"]] + [False])
        self.simboli = np.append(conto["simboli"], "SPY")
        t = righe.t.to_numpy()
        self.giorno = {int(x): slice(np.searchsorted(t, x), np.searchsorted(t, x, side="right")) for x in np.unique(t)}
        self.j = righe.j.to_numpy(); self.gruppo = righe.gruppo.to_numpy()
        self.r = righe.r.to_numpy(); self.rmin = righe.rmin.to_numpy()
        self.primo_2019 = int(np.searchsorted(cal.values, np.datetime64("2019-01-01")))
        self.decisioni = [x for x in sorted(self.giorno) if x + 1 >= self.primo_2019 and x + 1 < T]


def simula(M, s, versione="A", prestito=0.03, scarto=None, senza_difficili=False, compensato=False, registro=False):
    """s = punteggio per riga (più alto = meglio). Rende serie, statistiche e (se registro) le posizioni."""
    N = M.S + 1; T = len(M.cal)
    quote = {"A": (25, 25, 0.0384, 5, 0.0), "B": (25, 0, 0.0384, 5, -0.96), "C": (12, 12, 0.04, 3, 1.0)}[versione]
    n_su, n_giu, peso, per_gruppo, spy_peso = quote
    V = np.zeros(N); lato = np.zeros(N, np.int8); px = np.zeros(N); cassa = BASE
    ordini = None; num_dec = 0
    inizio = M.decisioni[0] + 1
    eq = np.full(T, np.nan); lunghi = np.zeros(T); corti = np.zeros(T)
    st = dict(spese_scarto=0.0, tasse=0.0, prestito=0.0, debito=0.0, scambiato=0.0, aperture=0, non_apribili=0, chiusure_margine=0,
              saltate_201=0, senza_barra=0, n_corte=0.0, n_lunghe=0.0, giorni=0, serie_finite=0)
    pos = {}; chiuse = []; pnl_j = np.zeros(N)

    def scambia(d, j, nuovo, quante, liq, prezzo_grezzo):
        """Porta la posizione j (valore assoluto) a `nuovo` al prezzo corrente; lato[j] già fissato."""
        nonlocal cassa
        delta = nuovo - V[j]; val = abs(delta)
        if val == 0:
            return
        tasso = (0.0002 if (liq or j == M.S) else 0.0005) if scarto is None else scarto
        c_sc = tasso * val
        vendita = (delta < 0) if lato[j] > 0 else (delta > 0)
        c_t = tasse_vendita(val, quante) if vendita else 0.0
        c_t += REGISTRO * quante
        cassa -= lato[j] * delta + c_sc + c_t
        V[j] = nuovo
        st["spese_scarto"] += c_sc; st["tasse"] += c_t; st["scambiato"] += val; pnl_j[j] -= c_sc + c_t
        if registro:
            p = pos.setdefault(j, dict(j=j, simbolo=M.simboli[j], lato=int(lato[j]), apertura=M.cal[d], prezzo_apertura=prezzo_grezzo,
                                       valore_apertura=val, guadagno=0.0, spese=0.0))
            p["spese"] += c_sc + c_t
            if p["apertura"] != M.cal[d] and nuovo > 0:
                p["ritocchi"] = p.get("ritocchi", 0) + 1

    def tasse_vendita(val, quante):
        return val * SEC + min(quante * FINRA, FINRA_MAX)

    def segna(j, nuovo_px):
        d_v = V[j] * (nuovo_px / px[j] - 1)
        V[j] += d_v; px[j] = nuovo_px; pnl_j[j] += lato[j] * d_v
        if registro and j in pos:
            pos[j]["guadagno"] += lato[j] * d_v

    def chiudi(d, j):
        if registro and j in pos:
            p = pos.pop(j); p["chiusura"] = M.cal[d]; p["prezzo_chiusura"] = M.cr[d, j]; chiuse.append(p)
        lato[j] = 0; V[j] = 0.0

    for d in range(inizio, T):
        # costi della notte (e del fine settimana) sui valori di ieri sera
        tenute = np.flatnonzero(lato)
        if d > inizio and len(tenute):
            giorni = (M.cal[d] - M.cal[d - 1]).days
            L = V[lato > 0].sum(); S = V[lato < 0].sum()
            corte = np.flatnonzero(lato < 0)
            cp = V[corte] * prestito * giorni / 360; cd = max(0.0, L - eq[d - 1] - (S if compensato else 0)) * DEBITO * giorni / 360
            cassa -= cp.sum() + cd; st["prestito"] += cp.sum(); st["debito"] += cd
            pnl_j[corte] -= cp
            if registro:
                for j, x in zip(corte, cp):
                    if j in pos:
                        pos[j]["spese"] += x
        # ordini d'apertura decisi alla chiusura di ieri
        o_d, c_d = M.o[d], M.c[d]
        if ordini is not None:
            t = d - 1
            for j, nuovo_lato, n_q, liq in ordini:
                if not (o_d[j] > 0):
                    st["senza_barra"] += 1
                    continue
                if n_q == 0 and lato[j] == 0:
                    continue
                if lato[j] != 0:
                    segna(j, o_d[j])
                # prezzo grezzo d'apertura nella scala delle quote decise in t; senza barra in t si usa quella di oggi
                pr = M.cr[t, j] * o_d[j] / M.c[t, j] if M.cr[t, j] > 0 else M.cr[d, j] * o_d[j] / c_d[j]
                n_ora = V[j] / pr if lato[j] != 0 else 0.0
                if lato[j] == 0:
                    lato[j] = nuovo_lato; px[j] = o_d[j]; st["aperture"] += int(j != M.S)
                scambia(d, j, n_q * pr if n_q else 0.0, abs(n_q - n_ora), liq, pr)
                if n_q == 0:
                    chiudi(d, j)
            ordini = None
        # alla chiusura
        for j in np.flatnonzero(lato):
            if c_d[j] > 0:
                segna(j, c_d[j])
        for j in np.flatnonzero(lato):
            if M.ultimo[j] == d:
                st["serie_finite"] += 1
                scambia(d, j, 0.0, V[j] / M.cr[d, j], M.LIQ[d, j], M.cr[d, j]); chiudi(d, j)
        L = V[lato > 0].sum(); S = V[lato < 0].sum(); E = cassa + L - S
        req = 0.0
        for j in np.flatnonzero(lato):
            prezzo = M.cr[d, j] if M.cr[d, j] > 0 else px[j]
            if lato[j] > 0:
                req += V[j] * (0.30 if j == M.S else 0.25)
            else:
                az = V[j] / prezzo
                req += max(2.5 * az, V[j]) if prezzo < 5 else max(5 * az, 0.30 * V[j])
        if E < req:
            st["chiusure_margine"] += 1
            for j in np.flatnonzero(lato):
                scambia(d, j, 0.0, V[j] / (M.cr[d, j] if M.cr[d, j] > 0 else px[j]), j < M.S and M.LIQ[d, j], M.cr[d, j]); chiudi(d, j)
            L = S = 0.0; E = cassa
        assert E > 0, "conto sotto zero"
        eq[d] = E; lunghi[d] = L / E; corti[d] = S / E
        st["n_lunghe"] += ((lato > 0)[:M.S]).sum(); st["n_corte"] += ((lato < 0)[:M.S]).sum(); st["giorni"] += 1
        if d in M.giorno and d + 1 < T:
            num_dec += 1
            ordini = decidi(M, s, d, E, V, lato, num_dec, n_su, n_giu, peso, per_gruppo, spy_peso, senza_difficili, st, L + S > 2.0 * E)
    if registro:
        for j, p in list(pos.items()):
            p["chiusura"] = pd.NaT; p["prezzo_chiusura"] = M.cr[T - 1, j]; chiuse.append(p)
    x = pd.Series(eq[inizio:], index=M.cal[inizio:])
    rend = x / x.shift(1).fillna(BASE) - 1
    st["lordo_lunghi"] = float(lunghi[inizio:].mean()); st["lordo_corti"] = float(corti[inizio:].mean())
    st["lordo_max"] = float((lunghi + corti)[inizio:].max())
    st["ricambio_annuo"] = float(st["scambiato"] / x.mean() / (len(x) / 252))
    return dict(rend=rend, eq=x, st=st, posizioni=pd.DataFrame(chiuse) if registro else None, pnl_j=pnl_j)


def decidi(M, s, t, E, V, lato, num_dec, n_su, n_giu, peso, per_gruppo, spy_peso, senza_difficili, st, troppo):
    """Alla chiusura di t: elenco (titolo, lato, quote volute, fra le 100 più scambiate)."""
    sl = M.giorno[t]; jj = M.j[sl]; ss = s[sl]
    valido = np.isfinite(ss)
    ordine = np.lexsort((jj[valido], -ss[valido])); alto = jj[valido][ordine]; k_riga = np.flatnonzero(valido)[ordine]
    n_val = len(alto)
    posto = {int(j): i for i, j in enumerate(alto)}
    riga = {int(j): i for i, j in enumerate(jj)}
    gruppo = M.gruppo[sl]; r, rmin = M.r[sl], M.rmin[sl]
    ogni4 = num_dec % 4 == 0
    ordini = []; restano = {1: [], -1: []}

    def nq(j, p=peso):
        return math.floor(p * E / M.cr[t, j])

    def n_ora(j):
        return V[j] / M.cr[t, j]

    for j in np.flatnonzero(lato[:M.S]):
        j = int(j); q = int(lato[j])
        fuori = not M.U[t, j]
        if not fuori and j in posto:
            fuori = (posto[j] >= 100) if q > 0 else (n_val - 1 - posto[j] >= 100)
        if not fuori and M.cr[t, j] > 0 and nq(j) < 1:
            fuori = True
        if fuori:
            ordini.append((j, q, 0, bool(M.LIQ[t, j])))
        else:
            restano[q].append(j)
    usciti = {o[0] for o in ordini}
    for q, quanti, sequenza in ((1, n_su, range(n_val)), (-1, n_giu, range(n_val - 1, -1, -1))):
        conta = {}
        for j in restano[q]:
            g = gruppo[riga[j]] if j in riga else -1
            conta[g] = conta.get(g, 0) + 1
        n = len(restano[q])
        for i in sequenza:
            if n >= quanti or troppo:
                break
            j = int(alto[i]); k = k_riga[i]
            if lato[j] != 0 and j not in usciti:
                continue
            g = gruppo[k]
            if g >= 0 and conta.get(g, 0) >= per_gruppo:
                continue
            if q < 0 and senza_difficili and M.difficile[j]:
                continue
            if q < 0 and (r[k] <= -0.10 or rmin[k] <= -0.10):
                st["saltate_201"] += 1
                continue
            z = nq(j)
            if z < 1:
                st["non_apribili"] += 1
                continue
            if lato[j] != 0:          # esce da un lato ed entra dall'altro: prima la chiusura, già in elenco
                pass
            ordini.append((j, q, z, bool(M.LIQ[t, j]))); conta[g] = conta.get(g, 0) + 1; n += 1
    for q in (1, -1):
        for j in restano[q]:
            if not M.cr[t, j] > 0:
                continue
            z, ora = nq(j), n_ora(j)
            if ogni4 or abs(ora - z) > 0.25 * z:
                if z > ora:
                    if troppo:
                        continue
                    if q < 0 and j in riga and (r[riga[j]] <= -0.10 or rmin[riga[j]] <= -0.10):
                        st["saltate_201"] += 1
                        continue
                if abs(z - ora) > 1e-9:
                    ordini.append((j, q, z, bool(M.LIQ[t, j])))
    if spy_peso != 0:
        S = M.S; q = 1 if spy_peso > 0 else -1
        z = math.floor(abs(spy_peso) * E / M.cr[t, S]); ora = n_ora(S) if lato[S] != 0 else 0.0
        if lato[S] == 0:
            tocca = True
        elif spy_peso > 0:
            tocca = ogni4
        else:
            tocca = ogni4 or abs(ora - z) > 0.25 * z
        if tocca and z > ora:
            if troppo:
                tocca = False
            elif q < 0 and (M.spy_r[t] <= -0.10 or M.spy_rmin[t] <= -0.10):
                st["saltate_201"] += 1; tocca = False
        if tocca and abs(z - ora) > 1e-9:
            ordini.append((S, q, z, True))
    return ordini
