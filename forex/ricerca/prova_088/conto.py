"""Punti 6 e 7: prezzi d'ordine, spese e conto giornaliero in dollari. Il prezzo e' quello di vendita."""
import numpy as np, pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

C = "/home/user/agentic_trading_system/forex/ricerca/dati/p088/cache/"
CAL = dati.calendario()
N = len(CAL)
FUSI = dict(BCE="Europe/Berlin", FED="America/New_York", BOE="Europe/London", BOJ="Asia/Tokyo", RBA="Australia/Sydney", SNB="Europe/Zurich", RIKSBANK="Europe/Stockholm", NORGES="Europe/Oslo")

def ns(i):
    return np.asarray(i.values).astype("datetime64[ns]").astype(np.int64)

def locale(giorni, ora, fuso):
    h, m = ora.split(":")
    return ns((pd.DatetimeIndex(giorni) + pd.Timedelta(hours=int(h), minutes=int(m))).tz_localize(fuso).tz_convert("UTC").tz_localize(None))

def prepara():
    """Per ogni coppia: primo minuto fra 16:35 e 17:35 di Francoforte di ogni giorno e chiusura delle 17:00 di New York."""
    inizio, fine = locale(CAL, "16:35", "Europe/Berlin"), locale(CAL, "17:35", "Europe/Berlin")
    ora, prezzo, chiusa = {}, {}, {}
    for c in TUTTE:
        d = dati.minuti(c); t = ns(d.index)
        i = np.searchsorted(t, inizio); j = np.minimum(i, len(t) - 1); ok = (i < len(t)) & (t[j] <= fine)
        ora[c] = np.where(ok, t[j], 0); prezzo[c] = np.where(ok, d["o"].to_numpy()[j], np.nan)
        g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        gg = d.groupby(g)["c"].agg(["last", "size"]); chiusa[c] = gg["last"].where(gg["size"] >= 60).reindex(CAL).ffill().bfill()
    pd.DataFrame(ora, index=CAL).to_parquet(C + "ora.parquet"); pd.DataFrame(prezzo, index=CAL).to_parquet(C + "prezzo.parquet"); pd.DataFrame(chiusa, index=CAL).to_parquet(C + "chiusa.parquet")

def forti(istanti):
    """Vero entro 5 minuti da una riunione o da una delle ore fisse della scheda."""
    t = np.asarray(istanti, np.int64); giorni = pd.DatetimeIndex(t.astype("datetime64[ns]")).normalize(); out = np.zeros(len(t), bool); cinque = 5 * 60 * 10**9
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    riunioni = []
    for banca, g in b.groupby("banca"):
        fuso = FUSI[banca.upper()]
        riunioni += list(ns(pd.DatetimeIndex(pd.to_datetime(g["data"] + " " + g["ora_locale"])).tz_localize(fuso).tz_convert("UTC").tz_localize(None)))
    riunioni = np.sort(np.array(riunioni)); i = np.searchsorted(riunioni, t)
    for k in (i - 1, i):
        out |= np.abs(riunioni[np.clip(k, 0, len(riunioni) - 1)] - t) <= cinque
    for ora, fuso, da, a in [("08:30", "America/New_York", "2016", "2025"), ("10:00", "America/New_York", "2016", "2025"), ("14:00", "America/New_York", "2016", "2025"),
                             ("07:00", "Europe/London", "2020", "2025"), ("09:30", "Europe/London", "2016", "2020"), ("12:00", "Europe/London", "2016", "2025"),
                             ("13:45", "Europe/Berlin", "2016", "2022-07-01"), ("14:15", "Europe/Berlin", "2022-07-01", "2025")]:
        vale = (giorni >= pd.Timestamp(da)) & (giorni < pd.Timestamp(a))
        out |= vale & (np.abs(locale(giorni, ora, fuso) - t) <= cinque)
    return out

class Mercato:
    def __init__(self):
        self.ora, self.prezzo, self.chiusa = (pd.read_parquet(C + f"{n}.parquet") for n in ("ora", "prezzo", "chiusa"))
        self.conv, self.nl, self.ns_, self.diff, self.forte, self.scarto = {}, {}, {}, {}, {}, {}
        for c in TUTTE:
            v = c[3:]
            self.conv[c] = np.ones(N) if v == "USD" else self.chiusa[v + "USD"].to_numpy() if v + "USD" in TUTTE else 1 / self.chiusa["USD" + v].to_numpy()
            self.nl[c], self.ns_[c] = spese.notte(c, CAL, 1), spese.notte(c, CAL, -1)
            t = self.ora[c].to_numpy(); ok = t > 0; dove = np.where(ok, t, locale(CAL, "16:35", "Europe/Berlin")); self.forte[c] = forti(dove)
            self.diff[c] = spese.differenza(c, pd.DatetimeIndex(dove.astype("datetime64[ns]")), forti=self.forte[c]); self.scarto[c] = spese.scarto(c) * np.where(self.forte[c], 3, 1)

    def primo_giorni(self, decisioni):
        return np.array([CAL.searchsorted(d, side="right") for d in decisioni])

    def conto(self, coppie, decisioni, W, k_diff=1.0, k_scarto=1.0, k_margine=1.0, lira=0.0, ordini=False):
        """W[k, j] = posizione voluta (frazione del conto) decisa alla decisione k. Ritorna le parti del guadagno giorno per coppia."""
        n = len(coppie)
        P = np.column_stack([self.prezzo[c] for c in coppie]); CH = np.column_stack([self.chiusa[c] for c in coppie]); CV = np.column_stack([self.conv[c] for c in coppie])
        NL = np.column_stack([self.nl[c] for c in coppie]); NS = np.column_stack([self.ns_[c] for c in coppie]); T = np.column_stack([self.ora[c] for c in coppie])
        D = np.column_stack([self.diff[c] for c in coppie]); S = np.column_stack([self.scarto[c] for c in coppie])
        tasso, margine = (NL - NS) / 2, (NL + NS) / 2
        vende_lire = np.array([c in ("USDTRY", "EURTRY") for c in coppie])
        notti = np.column_stack([np.where(CAL.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1) for c in coppie])
        partenze = {int(i): k for k, i in enumerate(self.primo_giorni(decisioni))}
        parti = {k: np.zeros((N, n)) for k in ("cambi", "incassati", "pagati", "margine", "differenza", "scarto", "lira")}
        U, Uprima, FILL, TE = np.zeros((N, n)), np.zeros((N, n)), np.full((N, n), np.nan), np.zeros((N, n), np.int64)
        E, unita, voluta, attesa, prove = 10000.0, np.zeros(n), np.zeros(n), np.zeros(n, bool), 0
        conto_prima, leva, leva_apre, lista = np.zeros(N), np.zeros(N), [], []
        for d in range(N):
            if d in partenze: voluta, attesa, prove = W[partenze[d]].copy(), np.ones(n, bool), 0
            fine = d == N - 1
            if fine: voluta, attesa = np.zeros(n), np.ones(n, bool)
            prima = unita.copy(); du = np.zeros(n); fill = CH[d].copy(); conto_prima[d] = E
            cp, cvp = CH[d - 1] if d else CH[0], CV[d - 1] if d else CV[0]
            if attesa.any():
                ha = np.isfinite(P[d]); fatti = attesa & (ha | fine)
                fill = np.where(ha, P[d], CH[d])
                cur = unita * fill * cvp / E
                scambia = fatti & ((np.abs(voluta - cur) >= 0.02) | fine) & ((np.abs(voluta - cur) > 0))
                nuove = np.where(scambia, voluta * E / (fill * cvp), unita)
                du = nuove - unita; unita = nuove; attesa &= ~fatti; prove += 1
                if prove >= 4: attesa[:] = False
                if scambia.any(): leva_apre.append(np.abs(unita * fill * cvp).sum() / E)
            valore_scambio = np.abs(du) * fill * CV[d]
            parti["cambi"][d] = (prima * (CH[d] - cp) + du * (CH[d] - fill)) * CV[d] / E
            parti["differenza"][d] = -k_diff * np.where(du > 0, valore_scambio * D[d], 0) / E
            parti["scarto"][d] = -k_scarto * valore_scambio * S[d] / E
            val = unita * CH[d] * CV[d] / E
            i = val * tasso[d]; parti["incassati"][d] = np.maximum(i, 0); parti["pagati"][d] = np.minimum(i, 0)
            parti["margine"][d] = k_margine * np.abs(val) * margine[d]
            if lira: parti["lira"][d] = -np.where(vende_lire & (val > 0), val * lira / 360 * notti[d], 0)
            U[d], Uprima[d], FILL[d] = unita, prima, fill; TE[d] = np.where(du != 0, np.where(T[d] > 0, T[d], ns(CAL[[d]])[0] + 20 * 3600 * 10**9), 0)
            leva[d] = np.abs(val).sum()
            if ordini:
                for j in np.flatnonzero(du):
                    lista.append((d, coppie[j], "compra" if du[j] > 0 else "vende", valore_scambio[j] / E, parti["differenza"][d, j] + parti["scarto"][d, j], TE[d, j], j))
            E *= 1 + sum(parti[k][d].sum() for k in parti)
        netto = sum(parti.values())
        return dict(coppie=coppie, parti=parti, serie=pd.Series(netto.sum(axis=1), CAL), netto_coppia=netto, U=U, Uprima=Uprima, FILL=FILL, TE=TE, E=conto_prima, leva=pd.Series(leva, CAL), leva_apre=leva_apre, ordini=lista)

def dentro_il_giorno(M, conti):
    """Perdita peggiore dentro ogni giorno (dal conto della sera prima), minuto per minuto, per piu' conti insieme."""
    t0, passo = ns(pd.DatetimeIndex(["2016-01-01"]))[0], 60 * 10**9
    griglia = t0 + passo * np.arange(int((ns(pd.DatetimeIndex(["2025-01-02"]))[0] - t0) // passo))
    gny = (pd.DatetimeIndex(griglia.astype("datetime64[ns]")).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    di = CAL.get_indexer(gny); valido = di >= 0
    acc = [np.zeros(len(griglia)) for _ in conti]; aperto = np.zeros(len(griglia), bool)
    for c in sorted(set().union(*[x["coppie"] for x in conti])):
        d = dati.minuti(c); t = ns(d.index); cl = d["c"].to_numpy()
        i = np.searchsorted(t, griglia, side="right") - 1; p = cl[np.maximum(i, 0)]; vivo = (i >= 0) & (griglia - t[np.maximum(i, 0)] < passo)
        aperto |= vivo
        ch, cv = M.chiusa[c].to_numpy(), M.conv[c]; cp = np.r_[ch[0], ch[:-1]]
        k = di[valido]; pv = p[valido]; tv = griglia[valido]
        for n, x in enumerate(conti):
            if c not in x["coppie"]: continue
            j = x["coppie"].index(c)
            ua, ub, f, te = x["U"][:, j], x["Uprima"][:, j], x["FILL"][:, j], x["TE"][:, j]
            dopo = (te[k] > 0) & (tv >= te[k])
            prima_ = np.where(te[k] > 0, ub[k], ua[k]) * (pv - cp[k])
            poi = ua[k] * (pv - f[k]) + ub[k] * (f[k] - cp[k])
            costo = (x["parti"]["differenza"][:, j] + x["parti"]["scarto"][:, j]) * x["E"]
            acc[n][valido] += np.where(dopo, poi * cv[k] + costo[k], prima_ * cv[k])
    out = []
    for n, x in enumerate(conti):
        s = pd.Series(acc[n][valido & aperto] / x["E"][di[valido & aperto]], index=di[valido & aperto]).groupby(level=0).min()
        out.append(pd.Series(s.to_numpy(), CAL[s.index]))
    return out
