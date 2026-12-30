"""Prova 245: conto da 10.000 $ con il 100% in SPY e sopra al massimo 2 coppie (comprato il fondo indietro, venduto il più scambiato del gruppo)."""
import numpy as np
import pandas as pd

CAPITALE, QUOTA, MAX_COPPIE, SEDUTE = 10000.0, 0.25, 2, 5
PRESTITO, DEBITO = 0.03, 0.0675
SEC, FINRA, FINRA_MAX, ASTA, SPREAD = 20.60e-6, 0.000166, 8.30, 0.0043, 0.0005


class Mercato:
    """Tavole numpy giorni x fondi. ao = asta d'apertura corretta; ap = asta grezza; c = chiusura corretta; cr = chiusura grezza."""

    def __init__(self, C, CR, aste, G, scarti, spy, facile):
        self.giorni = C.index
        self.col = {s: i for i, s in enumerate(C.columns)}
        self.c, self.cr = C.to_numpy(float), CR.to_numpy(float)
        ap = aste.pivot_table(index="g", columns="s", values="ap", aggfunc="last").reindex(index=C.index, columns=C.columns)
        self.ap = ap.where(ap > 0).to_numpy(float)
        self.ao = self.ap * (self.c / self.cr)
        self.ultima = np.array([np.flatnonzero(np.isfinite(x))[-1] if np.isfinite(x).any() else -1 for x in self.c.T])
        self.G, self.S, self.spy = G, scarti, spy.reindex(C.index).to_numpy(float)
        self.facile = facile
        self.cal = np.r_[0, np.diff(C.index.values).astype("timedelta64[D]").astype(int)]


def costi(qta, prezzo, vendita, illiquido, spread):
    v = qta * prezzo
    x = qta * ASTA
    if vendita: x += v * SEC + min(qta * FINRA, FINRA_MAX)
    if spread and illiquido: x += v * SPREAD
    return x


def simula(M, ordini, spread=True):
    """ordini: {indice del giorno del segnale: [(chiave gruppo, fondo da comprare, fondo da vendere), ...] in ordine di precedenza}."""
    g = M.giorni
    i0 = g.searchsorted(pd.Timestamp("2017-01-01"))
    E = CAPITALE
    aperte, rend, comp, operazioni = [], [], [], []
    n = dict(senza_asta=0, zero_azioni=0, difficile=0, posti_pieni=0, gia_aperta=0, chiusure_forzate=0, chiusi_senza_asta=0, uscite_rinviate=0)
    tot = dict(costi=0.0, prestito=0.0, debito=0.0, debito_compensato=0.0, lordo=0.0)
    compensato_giorno = []

    def chiudi(p, gamba, t, prezzo_adj, spread_forzato=False):
        nonlocal E
        L = p[gamba]
        nuovo = L["n0"] * prezzo_adj / L["a0"]
        pl = (nuovo - L["v"]) * L["segno"]
        prezzo = L["p0"] * prezzo_adj / L["a0"]
        x = costi(L["q"], prezzo, gamba == "lungo", L["illiq"], spread or spread_forzato)
        if spread_forzato and not L["illiq"]: x += L["q"] * prezzo * SPREAD
        E += pl - x
        p["netto"] += pl - x; tot["costi"] += x; tot["lordo"] += pl
        L["aperta"], L["v"] = False, 0.0

    for t in range(i0, len(g)):
        prima = E
        notti = M.cal[t]
        lunghi = sum(p["lungo"]["v"] for p in aperte); corti = sum(p["corto"]["v"] for p in aperte)
        fp, fd = corti * PRESTITO * notti / 360, lunghi * DEBITO * notti / 360
        E += prima * M.spy[t] - fp - fd
        if t == i0: E -= prima * 0.0002
        tot["prestito"] += fp; tot["debito"] += fd
        fdc = max(0.0, lunghi - corti) * DEBITO * notti / 360
        compensato_giorno.append((fd - fdc) / prima); tot["debito_compensato"] += fdc
        for p in aperte:                                   # prestito e debito divisi per coppia
            p["netto"] -= p["corto"]["v"] * PRESTITO * notti / 360 + p["lungo"]["v"] * DEBITO * notti / 360
        # apertura: uscite
        for p in aperte:
            if not p["esce"]: continue
            for gamba in ("lungo", "corto"):
                L = p[gamba]
                if not L["aperta"]: continue
                j = L["j"]
                if np.isfinite(M.ao[t, j]): chiudi(p, gamba, t, M.ao[t, j])
                elif t > M.ultima[j]: n["chiusi_senza_asta"] += 1; chiudi(p, gamba, t, M.c[M.ultima[j], j], True)
                else: n["uscite_rinviate"] += 1
        for p in aperte:
            if not (p["lungo"]["aperta"] or p["corto"]["aperta"]): operazioni.append(_riga(g, p, t))
        aperte = [p for p in aperte if p["lungo"]["aperta"] or p["corto"]["aperta"]]
        # apertura: entrate dal segnale di ieri
        for chiave, a, b in ordini.get(t - 1, []):
            if len(aperte) >= MAX_COPPIE: n["posti_pieni"] += 1; continue
            if any(p["lungo"]["s"] == a for p in aperte): n["gia_aperta"] += 1; continue
            if b in M.facile: n["difficile"] += 1; continue
            ja, jb = M.col[a], M.col[b]
            if not (np.isfinite(M.ao[t, ja]) and np.isfinite(M.ao[t, jb])): n["senza_asta"] += 1; continue
            gamba = {}
            for nome, s, j, segno in (("lungo", a, ja, 1), ("corto", b, jb, -1)):
                rif = M.cr[t - 1, j]
                if not np.isfinite(rif): rif = M.ap[t, j]
                q = int(QUOTA * prima // rif)
                gamba[nome] = dict(s=s, j=j, segno=segno, q=q, p0=M.ap[t, j], a0=M.ao[t, j], n0=q * M.ap[t, j], v=q * M.ap[t, j],
                                   illiq=M.G[chiave]["med"][s] < 1e7, aperta=True)
            if not (gamba["lungo"]["q"] and gamba["corto"]["q"]): n["zero_azioni"] += 1; continue
            p = dict(gamba, chiave=chiave, t0=t, esce=False, netto=0.0, conto=prima)
            for nome in ("lungo", "corto"):
                L = p[nome]
                x = costi(L["q"], L["p0"], nome == "corto", L["illiq"], spread)
                E -= x; p["netto"] -= x; tot["costi"] += x
            aperte.append(p)
        # chiusura: valori, margine, uscite da decidere
        for p in aperte:
            for gamba in ("lungo", "corto"):
                L = p[gamba]
                if not L["aperta"] or not np.isfinite(M.c[t, L["j"]]): continue
                nuovo = L["n0"] * M.c[t, L["j"]] / L["a0"]
                pl = (nuovo - L["v"]) * L["segno"]
                E += pl; p["netto"] += pl; tot["lordo"] += pl; L["v"] = nuovo
        richiesto = 0.30 * (prima * (1 + M.spy[t]) + sum(p["lungo"]["v"] for p in aperte))
        for p in aperte:
            L = p["corto"]
            if L["aperta"]:
                px = L["p0"] * (L["v"] / L["n0"])
                richiesto += L["q"] * (max(5.0, 0.3 * px) if px >= 5 else max(2.5, px))
        if aperte and E < richiesto:
            n["chiusure_forzate"] += 1
            for p in aperte:
                for gamba in ("lungo", "corto"):
                    L = p[gamba]
                    if L["aperta"]: chiudi(p, gamba, t, L["a0"] * L["v"] / L["n0"], True)
                operazioni.append(_riga(g, p, t))
            aperte = []
        for p in aperte:
            if p["esce"]: continue
            s, membri = M.S[p["chiave"]]
            v = s.get((t, p["lungo"]["s"]), np.nan)
            if v >= 0 or t - p["t0"] >= SEDUTE - 1: p["esce"] = True
        rend.append(E / prima - 1)
    for p in aperte: operazioni.append(_riga(g, p, len(g) - 1, aperta=True))
    idx = g[i0:]
    return dict(r=pd.Series(rend, idx), compensato=pd.Series(rend, idx) + pd.Series(compensato_giorno, idx), op=pd.DataFrame(operazioni), n=n, tot=tot, finale=E)


def _riga(g, p, t, aperta=False):
    return dict(entrata=g[p["t0"]].date(), uscita=g[t].date(), comprato=p["lungo"]["s"], venduto=p["corto"]["s"], sedute=t - p["t0"],
                netto=p["netto"], netto_su_conto=p["netto"] / p["conto"], illiquido=p["lungo"]["illiq"], aperta=aperta)
