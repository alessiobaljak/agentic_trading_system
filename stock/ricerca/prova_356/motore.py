"""Prova 356: il conto giorno per giorno. Vendite allo scoperto dei casi, IWM per lo stesso importo, (versione C) SPY al 100%. Le letture sono in AMBIGUITA.md."""
import contextlib, io, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.rettifiche import correggi

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
CAPITALE, POSTI = 10_000.0, 19
SCARTO_T, SCARTO_F, ASTA = 0.0005, 0.0002, 0.0043          # per lato: titolo, fondi; dollari per azione nelle aste
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
DEBITO = 0.0675


def fondo(nome, giorni):
    d = pd.read_csv(D / nome, parse_dates=["Date"]).set_index("Date")
    d = d.rename(columns={"Adj Close": "adj", "AdjClose": "adj"})[["Close", "adj"]].reindex(giorni)
    assert d.notna().all().all(), nome + ": buchi"
    return d.Close.to_numpy(float), d.adj.to_numpy(float)


class Mercato:
    """Tavole giorni x serie: c_a corretta (con le rettifiche), c_r grezza; None dove non c'e' la barra."""

    def __init__(self, cols=None):
        s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"])
        self.giorni = pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-04") & (s.Date <= "2024-12-31")])
        b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
        b = b[(b.dollari > 0) & (b.data <= "2024-12-31") & (b.c_a > 0)]
        if cols is not None:
            b = b[b.col.isin(set(cols))]
        nome = b.drop_duplicates("col").set_index("col").simbolo
        tav = {k: b.pivot(index="data", columns="col", values=k).reindex(self.giorni) for k in ("c_a", "o_a", "c_r")}
        nomi = nome.reindex(tav["c_a"].columns)
        giro = nomi.groupby(nomi).cumcount()
        for g in range(int(giro.max()) + 1):                     # un simbolo per volta: correggi() cerca per simbolo
            q = giro.index[giro == g]
            C, O = (tav[k][q].rename(columns=nomi[q].to_dict()) for k in ("c_a", "o_a"))
            with contextlib.redirect_stdout(io.StringIO()):
                C2, O2 = correggi(C, O)
            tav["c_a"].loc[:, q] = C2.to_numpy()
        self.col = {c: i for i, c in enumerate(tav["c_a"].columns)}
        self.barra = tav["c_a"].notna().to_numpy()
        self.adj = tav["c_a"].ffill().to_numpy(float)
        self.grezzo = tav["c_r"].ffill().to_numpy(float)
        n = len(self.giorni)
        self.ultima = n - 1 - np.argmax(self.barra[::-1], axis=0)
        self.iwm = fondo("yahoo_IWM.csv", self.giorni)
        self.spy = fondo("SPY.csv", self.giorni)
        self.contanti = contanti_giornalieri(self.giorni).to_numpy()


def entrate(M, casi):
    """Per ogni caso: indice della seconda seduta dopo il deposito, oppure il motivo per cui si salta."""
    out, salti = {}, {"senza seconda seduta": 0, "senza barra": 0, "calo 10% (201)": 0}
    for r in casi.sort_values("dv", ascending=False).itertuples():
        t = int(M.giorni.searchsorted(r.data, side="right")) + 1
        j = M.col.get(r.col)
        if t >= len(M.giorni):
            salti["senza seconda seduta"] += 1
        elif j is None or not M.barra[t, j]:
            salti["senza barra"] += 1
        elif calo(M, t, j) or calo(M, t - 1, j):
            salti["calo 10% (201)"] += 1
        else:
            out.setdefault(t, []).append((j, r.Index))
    return out, salti


def calo(M, t, j):
    return t >= 1 and M.adj[t, j] / M.adj[t - 1, j] - 1 <= -0.10


def conto(M, casi, tenuta=126, peso=0.05, con_spy=False, prestito=0.03, compensa=False):
    ent, salti = entrate(M, casi)
    salti.update({"conto pieno o tetto": 0, "zero azioni": 0})
    ip, ia = M.iwm
    sp, sa = M.spy
    E, H, S, pos = CAPITALE, 0, 0, []
    spese = {k: 0.0 for k in ("scarto", "aste", "tasse", "prestito", "debito", "interessi")}
    oper, chiusure_forzate, mass, venduto, comprato = 0, 0, 0.0, [], []
    serie = np.zeros(len(M.giorni))

    def paga(valore, azioni, scarto, vende):
        a, b = valore * scarto, azioni * ASTA
        c = valore * SEC + min(azioni * FINRA, FINRA_MAX) if vende and azioni > 0 else 0.0
        spese["scarto"] += a; spese["aste"] += b; spese["tasse"] += c
        return a + b + c

    def chiudi(p, t):
        return paga(p["v"], p["v"] / M.grezzo[t, p["j"]], SCARTO_T, False)

    for t in range(len(M.giorni)):
        E0 = E
        if t:
            gg = (M.giorni[t] - M.giorni[t - 1]).days
            lunghi = H * ip[t - 1] + S * sp[t - 1]
            corti = sum(p["v"] for p in pos)
            pr = corti * prestito * gg / 360
            deb = max(0.0, lunghi - E - (corti if compensa else 0.0)) * DEBITO * gg / 360
            inte = max(0.0, E - lunghi) * M.contanti[t]
            E += H * ip[t - 1] * (ia[t] / ia[t - 1] - 1) + S * sp[t - 1] * (sa[t] / sa[t - 1] - 1) + inte - pr - deb
            spese["prestito"] += pr; spese["debito"] += deb; spese["interessi"] += inte
            for p in pos:
                r = M.adj[t, p["j"]] / M.adj[t - 1, p["j"]] - 1
                E -= p["v"] * r
                p["v"] *= 1 + r
        # margine
        while pos:
            req = 0.30 * (H * ip[t] + S * sp[t])
            for p in pos:
                px = M.grezzo[t, p["j"]]
                az = p["v"] / px
                req += max(2.5 * az, p["v"]) if px < 5 else max(5 * az, 0.30 * p["v"])
            if E >= req:
                break
            p = max(pos, key=lambda z: z["v"])
            E -= chiudi(p, t); pos.remove(p); chiusure_forzate += 1
            nh = int(sum(z["q"] for z in pos))
            if nh < H:
                E -= paga((H - nh) * ip[t], H - nh, SCARTO_F, True); H = nh
        # uscite
        for p in list(pos):
            j = p["j"]
            finita = t == M.ultima[j] and t < len(M.giorni) - 1
            if finita or (t >= p["t0"] + tenuta and M.barra[t, j]):
                E -= chiudi(p, t); pos.remove(p)
        nuovo_mese = t == 0 or M.giorni[t].month != M.giorni[t - 1].month
        if nuovo_mese:
            for p in pos:                                        # riporto delle due gambe
                j, px = p["j"], M.grezzo[t, p["j"]]
                if M.barra[t, j]:
                    nv = np.floor(peso * E / px) * px
                    if nv < p["v"]:
                        E -= paga(p["v"] - nv, (p["v"] - nv) / px, SCARTO_T, False); p["v"] = nv
                    elif nv > p["v"] and not (calo(M, t, j) or calo(M, t - 1, j)):
                        E -= paga(nv - p["v"], (nv - p["v"]) / px, SCARTO_T, True); p["v"] = nv
                p["q"] = p["v"] / ip[t]
            if con_spy:
                ns = int(E // sp[t])
                E -= paga(abs(ns - S) * sp[t], abs(ns - S), SCARTO_F, ns < S); S = ns
        for j, k in ent.get(t, []):
            if M.ultima[j] == t and t < len(M.giorni) - 1:
                salti["senza barra"] += 1
                continue
            px = M.grezzo[t, j]
            az = np.floor(peso * E / px)
            v = az * px
            lordo = sum(p["v"] for p in pos) + sum(p["q"] for p in pos) * ip[t] + S * sp[t]
            if len(pos) >= POSTI or lordo + 2 * v > 2 * E:
                salti["conto pieno o tetto"] += 1
            elif az < 1:
                salti["zero azioni"] += 1
            else:
                E -= paga(v, az, SCARTO_T, True)
                pos.append(dict(j=j, k=k, v=v, q=v / ip[t], t0=t)); oper += 1
        nh = int(sum(p["q"] for p in pos) + 1e-9)
        if nh != H:
            E -= paga(abs(nh - H) * ip[t], abs(nh - H), SCARTO_F, nh < H); H = nh
        corti = sum(p["v"] for p in pos)
        venduto.append(corti / E); comprato.append((H * ip[t] + S * sp[t]) / E)
        mass = max(mass, venduto[-1] + comprato[-1])
        assert E > 0, "conto sotto zero"
        serie[t] = E / (E0 if t else CAPITALE) - 1
    return dict(x=pd.Series(serie, index=M.giorni), operazioni=oper, salti=salti, spese=spese, forzate=chiusure_forzate, lordo_massimo=mass,
                venduto_medio=float(np.mean(venduto)), comprato_medio=float(np.mean(comprato)), finale=E)
