"""Prova 308: il conto giorno per giorno. Corti sugli eventi, IWM comprato per lo stesso valore. Dove sta ogni costo: AMBIGUITA.md."""
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri

SCARTO, SCARTO_IWM, DEBITO, TETTO_TITOLO = 0.0005, 0.0002, 0.0675, 0.05


def tasse(valore, azioni):
    return 20.6e-6 * valore + np.minimum(0.000166 * azioni, 8.30)


def conto(M, eventi, tenuta=126, prestito=0.03, lotti="difficili", compensato=False, capitale=10000.0):
    """eventi: tabella (e, j, cik). lotti: difficili | nessuno | tutti. Rende rendimenti giornalieri, conteggi, operazioni."""
    N, C, R, barra, iwm = M.N, M.C, M.R, M.barra, M.iwm
    K = M.K
    cont = contanti_giornalieri(K).to_numpy()
    giorni = np.r_[0, np.diff(K.to_numpy()).astype("timedelta64[D]").astype(int)]
    primo = np.r_[False, K[1:].month != K[:-1].month]
    n_ev = len(eventi)
    E_j, E_e, E_cik = eventi.j.to_numpy(), eventi.e.to_numpy(), eventi.cik.to_numpy()
    da = np.searchsorted(E_e, np.arange(N + 1))
    # posizioni aperte: vettori paralleli
    J = np.zeros(0, int); u = np.zeros(0); X = np.zeros(0, int); ID = np.zeros(0, int); pnl = np.zeros(0); nozz = np.zeros(0)
    cassa, w, E = capitale, 0.0, capitale
    eq = np.empty(N); eq[0] = capitale
    ops = []
    st = dict(aperte=0, care=0, gia_aperta=0, forzate=0, sparite=0, prestito=0.0, debito=0.0, spese=0.0, interessi=0.0, max_corti=0.0, max_posti=0, posti=0.0, corti_medi=0.0, a_zero_quote=0)

    def ordine(quali, nuove_u, d):
        """Porta le posizioni `quali` alle unità nuove, alla chiusura di d."""
        nonlocal cassa
        v = (nuove_u - u[quali]) * C[d, J[quali]]          # positivo = si vende allo scoperto di più
        az = np.abs(v) / R[d, J[quali]]
        costo = SCARTO * np.abs(v) + np.where(v > 0, tasse(v, az), 0.0)
        costo[v == 0] = 0.0
        cassa += v.sum() - costo.sum()
        pnl[quali] += v - costo
        st["spese"] += costo.sum()
        u[quali] = nuove_u

    def iwm_a(valore, d):
        nonlocal cassa, w
        nuovo = valore / iwm[d]
        v = (nuovo - w) * iwm[d]
        if v == 0:
            return
        costo = SCARTO_IWM * abs(v) + (tasse(-v, abs(nuovo - w)) if v < 0 else 0.0)
        cassa -= v + costo
        st["spese"] += costo
        w = nuovo

    def togli(maschera, d):
        nonlocal J, u, X, ID, pnl, nozz
        for k in np.flatnonzero(maschera):
            ops.append((int(ID[k]), d, float(pnl[k]), float(nozz[k]), int(J[k]), bool(M.ultima[J[k]] <= d and M.ultima[J[k]] < N - 1)))
        t = ~maschera
        J, u, X, ID, pnl, nozz = J[t], u[t], X[t], ID[t], pnl[t], nozz[t]

    for d in range(1, N):
        if len(J):
            val = u * C[d - 1, J]
            base = val.copy()
            if lotti != "nessuno":
                lot = np.ceil(val / R[d - 1, J] / 100 - 1e-9) * 100 * R[d - 1, J]
                base = lot if lotti == "tutti" else np.where(M.difficile[J], lot, val)
            cp = prestito * giorni[d] / 360 * base
            pnl -= cp
            corti_ieri = val.sum()
        else:
            cp = np.zeros(0); corti_ieri = 0.0
        lunghi = w * iwm[d - 1]
        deb = DEBITO * giorni[d] / 360 * max(0.0, lunghi - E - (corti_ieri if compensato else 0.0))
        frutto = cont[d] * max(0.0, E - lunghi)
        cassa += frutto - deb - cp.sum()
        st["prestito"] += cp.sum(); st["debito"] += deb; st["interessi"] += frutto
        mosso = False
        if len(J):
            fine = (M.ultima[J] <= d) & (M.ultima[J] < N - 1)
            esce = fine | ((d >= X) & barra[d, J])
            if esce.any():
                q = np.flatnonzero(esce)
                st["sparite"] += int((fine & (d < X)).sum())
                ordine(q, np.zeros(len(q)), d)
                togli(esce, d); mosso = True
        E = cassa + w * iwm[d] - (u * C[d, J]).sum()
        nuovi = []
        if da[d + 1] > da[d]:
            visti = set(E_cik[ID])
            for k in range(da[d], da[d + 1]):
                if E_cik[k] in visti:
                    st["gia_aperta"] += 1
                else:
                    nuovi.append(k); visti.add(E_cik[k])
        posti = len(J) + len(nuovi)
        quota = min(1.0 / posti, TETTO_TITOLO) * E if posti and E > 0 else 0.0
        if primo[d] and len(J):
            n = np.floor(quota / R[d, J])
            nu = np.where(barra[d, J], n * R[d, J] / C[d, J], u)          # senza barra oggi non si tocca
            ordine(np.arange(len(J)), nu, d); mosso = True
            st["a_zero_quote"] += int((n == 0).sum())
        if nuovi:
            k = np.array(nuovi); j = E_j[k]
            n = np.floor(quota / R[d, j])
            st["care"] += int((n < 1).sum())
            k, j, n = k[n >= 1], j[n >= 1], n[n >= 1]
            if len(k):
                nuovo_valore = (n * R[d, j]).sum()
                vecchio = (u * C[d, J]).sum()
                if vecchio + nuovo_valore > E and vecchio > 0:          # mai oltre il 200% fra comprati e venduti
                    f = max(0.0, E - nuovo_valore) / vecchio
                    q = np.flatnonzero(barra[d, J])
                    ordine(q, np.floor(u[q] * C[d, J[q]] * f / R[d, J[q]]) * R[d, J[q]] / C[d, J[q]], d)
                m = len(J)
                J = np.r_[J, j]; u = np.r_[u, np.zeros(len(k))]; X = np.r_[X, E_e[k] + tenuta]; ID = np.r_[ID, k]
                pnl = np.r_[pnl, np.zeros(len(k))]; nozz = np.r_[nozz, n * R[d, j]]
                ordine(np.arange(m, len(J)), n * R[d, j] / C[d, j], d)
                st["aperte"] += len(k); mosso = True
        if mosso or primo[d]:
            iwm_a((u * C[d, J]).sum(), d)
        E = cassa + w * iwm[d] - (u * C[d, J]).sum()
        while len(J):          # margine minimo, chiusura forzata alla chiusura
            val = u * C[d, J]; r = R[d, J]; az = val / r
            minimo = 0.30 * w * iwm[d] + np.where(r < 5, np.maximum(2.5 * az, val), np.maximum(5.0 * az, 0.30 * val)).sum()
            if E >= minimo:
                break
            z = int(np.argmax(val))
            ordine(np.array([z]), np.zeros(1), d)
            togli(np.arange(len(J)) == z, d); st["forzate"] += 1
            iwm_a((u * C[d, J]).sum(), d)
            E = cassa + w * iwm[d] - (u * C[d, J]).sum()
        if E <= 1.0:
            st["azzerato"] = str(K[d].date())
            eq[d:] = 1.0
            break
        corti = (u * C[d, J]).sum()
        st["max_corti"] = max(st["max_corti"], corti / E)
        st["max_posti"] = max(st["max_posti"], len(J))
        st["posti"] += len(J) / (N - 1); st["corti_medi"] += corti / E / (N - 1)
        eq[d] = E
    for k in range(len(J)):      # aperte a fine 2024, valutate alla chiusura
        ops.append((int(ID[k]), N - 1, float(pnl[k] - u[k] * C[N - 1, J[k]]), float(nozz[k]), int(J[k]), False))
    r = pd.Series(eq, index=K).pct_change().iloc[1:]
    st["finale"] = float(eq[-1])
    return r, st, ops

