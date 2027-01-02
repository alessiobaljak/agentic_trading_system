"""Prova 365: l'esame 2016-2024, programma separato dalla ricerca. Parte solo se l'elenco delle formule del giro e' su file con la sua impronta.
`python3 esame_365.py versioni <giro>` | `sconto` | `lettura`."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys
import json
import math
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motore as m
import dati
import ricerca as C
from stock.ricerca.contanti import contanti_giornalieri

SERIE = dati.DP / "serie"
VERSIONI = ("A", "B", "C")


def elenco(giro):
    f = C.percorso_elenco(giro)
    assert hashlib.sha256(f.read_bytes()).hexdigest() == f.with_suffix(".sha256").read_text().strip(), "impronta dell'elenco diversa"
    return json.loads(f.read_text())


class Fondi:
    """la parte comune del conto sui fondi, dati interi fino al 31/12/2024."""

    def __init__(self, giro=0):
        d = self.d = dati.fondi()
        cal = d["cal"]
        T = len(cal)
        y = cal.year.to_numpy()
        self.t0, self.t1 = int(np.flatnonzero(y >= 2016)[0]), T - 2
        R = d["R"]
        if giro:
            R = C.sposta(R, np.flatnonzero(y >= 2016), C.scarti(giro, cal)["fondi_esame"])
        self.R = R
        self.cont = contanti_giornalieri(cal).to_numpy()
        self.cassa = self.cont - 0.0014 / 252
        giorni = np.ones(T)
        giorni[:-2] = (cal[2:] - cal[1:-1]).days
        self.giorni = giorni
        self.spy = d["nomi"].index("SPY")

    def conto(self, W, R=None, trad=None, morto=None, spesa=None, prezzo=None, soglia=None, azione=None, ispy=-1, px=None, blocco=None, prestito=0.03):
        d = self.d
        R = self.R if R is None else R
        T, N = W.shape
        soglia = np.ones(N, bool) if soglia is None else soglia
        azione = np.zeros(N, bool) if azione is None else azione
        px = np.ones(T) if px is None else px
        blocco = np.zeros(T, bool) if blocco is None else blocco
        x, comp, vend, speso, girato, ordini, aperte = m.conto(
            W, R, d["trad"] if trad is None else trad, d["morto"] if morto is None else morto, d["spesa"] if spesa is None else spesa,
            d["prezzo"] if prezzo is None else prezzo, self.cassa, self.giorni, self.t0, self.t1, soglia, azione, ispy, px, blocco, prestito)
        s = slice(self.t0, self.t1)
        return pd.DataFrame(dict(x=x[s], comprato=comp[s], venduto=vend[s], spese=speso[s], scambio=girato[s], ordini=ordini[s], aperture=aperte[s]), index=d["cal"][s])

    def punteggio(self, formule, val=None):
        val = val or m.Valuta(self.d)
        s = np.zeros(self.d["M"].shape)
        for f in formule:
            s += m.posizione(val(m.da_json(f["albero"])), self.d)
        return s / max(30, len(formule))

    def pesi(self, s, per_E=1.0, tetto=0.15):
        return m.pesi_fondi(s, self.d["M"], self.d["sig"], per_E, tetto)


class Azioni:
    """i punteggi delle tre ricerche sulle azioni e la parte azioni della versione C."""

    def __init__(self, F, lista, giro=0, fine_serie=1.0):
        cal = F.d["cal"]
        a = self.a = dati.azioni(fine_serie=fine_serie)
        righe = cal.get_indexer(a["cal"])
        assert (righe >= 0).all()
        T, M = len(cal), len(a["nomi"])
        Ta = len(a["cal"])
        anni = a["cal"].year.to_numpy()
        R = a["R"]
        spy_R = F.d["R"][:, F.spy].copy()
        if giro:
            sc = C.scarti(giro, cal)
            for k, (fine, da, fin) in C.TRATTI_AZ.items():
                R = C.sposta(R, np.flatnonzero((anni >= da) & (anni <= fin)), sc[k + "_applica"])
                g = np.flatnonzero((cal.year >= da) & (cal.year <= fin))
                spy_R[g] = np.roll(spy_R[g], sc[k + "_applica"])
        val = m.Valuta(a, memoria=600_000_000)
        voluto = np.zeros((Ta, M))
        self.vuote = {}
        for k, (fine, da, fin) in C.TRATTI_AZ.items():
            formule = lista[k]["formule"]
            s = np.zeros((Ta, M))
            tardi = 0
            for f in formule:
                v = val(m.da_json(f["albero"]))
                s += m.posizione(v, a)
                presenti = a["M"].sum(1)
                pieni = np.flatnonzero((presenti > 0) & ((np.isfinite(v) & a["M"]).sum(1) >= 0.5 * np.maximum(presenti, 1)))
                tardi += int(len(pieni) == 0 or a["cal"][pieni[0]] > pd.Timestamp("2016-07-01"))
            self.vuote[k] = (tardi, len(formule))
            s = s / max(30, len(formule))
            quali = (anni >= da) & (anni <= fin)
            if k == "az1":
                quali = anni <= fin
            for t in np.flatnonzero(quali):
                ids = np.flatnonzero(a["M"][t])
                if len(ids) and formule:
                    primi = ids[np.argsort(-s[t, ids], kind="mergesort")[:30]]
                    voluto[t, primi] = 1.0 / 30
        tenuto = m.media5(voluto) * 0.25

        def largo(x, vuoto):
            out = np.full((T, M), vuoto, dtype=np.asarray(x).dtype)
            out[righe] = x
            return out

        self.W, self.R, self.spesa, self.prezzo = largo(tenuto, 0.0), largo(R, 0.0), largo(a["spesa"], 0.0005), largo(a["prezzo"], 0.0)
        self.trad, self.morto = largo(a["trad"], False), largo(a["morto"], False)
        self.spy_R = spy_R
        spy = dati.leggi("SPY.csv").reindex(cal)
        ap, basso, ch = spy.open.to_numpy(float), spy.low.to_numpy(float), spy.close.to_numpy(float)
        self.px = np.ones(T)
        self.blocco = np.zeros(T, bool)
        for t in range(2, T - 2):
            g = t + 1
            self.px[t] = ap[g]
            self.blocco[t] = basso[g - 1] <= 0.9 * ch[g - 2] or ap[g] <= 0.9 * ch[g - 1]

    def conto(self, F, WA, prestito=0.03):
        d = F.d
        dopo = (d["cal"].year.to_numpy() >= 2018)[:, None]
        W = np.column_stack([np.where(dopo, 0.5 * WA, WA), np.where(dopo, self.W, 0.0), np.zeros(len(d["cal"]))])
        T, N1 = WA.shape
        M = self.W.shape[1]
        col = lambda a, b, c: np.column_stack([a, b, c])
        soglia = np.r_[np.ones(N1, bool), np.zeros(M + 1, bool)]
        azione = np.r_[np.zeros(N1, bool), np.ones(M, bool), False]
        prezzo_spy = np.nan_to_num(self.px)
        return F.conto(W, R=col(F.R, self.R, self.spy_R), trad=col(d["trad"], self.trad, np.ones(T, bool)), morto=col(d["morto"], self.morto, np.zeros(T, bool)),
                       spesa=col(d["spesa"], self.spesa, np.full(T, 0.0002)), prezzo=col(d["prezzo"], self.prezzo, prezzo_spy), soglia=soglia, azione=azione,
                       ispy=N1 + M, px=self.px, blocco=self.blocco & dopo[:, 0], prestito=prestito)


def versioni(giro):
    L = elenco(giro)
    F = Fondi(giro)
    s = F.punteggio(L["fondi"]["formule"])
    WA = F.pesi(s)
    out = {"A": F.conto(WA), "B": F.conto(F.pesi(s, 1.5, 0.225))}
    info = {}
    if "az1" in L:
        Z = Azioni(F, L, giro)
        out["C"] = Z.conto(F, WA)
        info["formule_vuote_prima_di_luglio_2016"] = Z.vuote
        if giro == 0:
            out["C_prestito_0"] = Z.conto(F, WA, prestito=0.0)
            out["C_prestito_15"] = Z.conto(F, WA, prestito=0.15)
            out["C_uscite_meno30"] = Azioni(F, L, 0, fine_serie=0.7).conto(F, WA)
    spy = pd.Series(F.d["R"][F.t0:F.t1, F.spy], index=F.d["cal"][F.t0:F.t1])
    SERIE.mkdir(parents=True, exist_ok=True)
    tab = pd.concat({k: v for k, v in out.items()}, axis=1)
    tab.columns = [f"{a}|{b}" for a, b in tab.columns]
    tab["SPY"] = spy
    tab["contanti"] = F.cont[F.t0:F.t1]
    tab.to_parquet(SERIE / f"serie_{giro}.parquet")
    (SERIE / f"info_{giro}.json").write_text(json.dumps(info))
    if giro == 0:
        tab[[c for c in tab.columns if c in ("SPY", "contanti") or c.split("|")[1] in ("x", "comprato", "venduto", "spese")]].to_parquet(dati.QUI / "serie_versioni.parquet")
    else:
        righe = []
        for v in VERSIONI:
            if v in out:
                x = out[v].x
                q = misura(x, spy, F.cont[F.t0:F.t1])
                righe.append(f"{v},giro {giro} contro il caso,{q['annuo']:.4f},{q['discesa']:.4f},{q['sharpe_oltre']:.3f},{spy_annuo(spy):.4f},{int(q['punto1'])},{L['fondi']['conti']['K']}")
        registra(righe)


def spy_annuo(spy):
    return float((1 + spy).prod() ** (252 / len(spy)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misura(x, spy, cont):
    y = np.asarray(x) - cont
    sd = y.std(ddof=1)
    annuo = float(np.prod(1 + np.asarray(x)) ** (252 / len(x)) - 1)
    d = discesa(x)
    return dict(annuo=annuo, discesa=d, sharpe_oltre=float(y.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0,
                punto1=bool(annuo > spy_annuo(spy) and d >= discesa(spy)))


def registra(righe):
    """registro delle varianti, in sola aggiunta."""
    f = dati.QUI / "varianti.csv"
    if not f.exists():
        f.write_text("versione,che cosa,annuo,discesa,sharpe_oltre_contanti,spy_annuo,punto1,formule_fondi\n")
    with open(f, "a") as h:
        h.write("".join(r + "\n" for r in righe))


# ---------------------------------------------------------------- lo sconto: ogni formula dei fondi da sola
_F = None


def _sharpe_soli(alberi):
    out = []
    val = _F.val
    for a in alberi:
        p = m.posizione(val(m.da_json(json.loads(a))), _F.d)
        r = _F.conto(_F.pesi(p))
        y = r.x.to_numpy() - _F.cont[_F.t0:_F.t1]
        sd = y.std(ddof=1)
        out.append(float(y.mean() / sd * math.sqrt(252)) if r.comprato.sum() > 0 and sd > 0 else 0.0)
    return out


def sconto():
    global _F
    elenco(0)                   # solo dopo l'elenco salvato
    t = pd.read_parquet(dati.DP / "formule_0.parquet", columns=["tratto", "testo", "albero"])
    t = t[t.tratto == "fondi"].drop_duplicates("testo").sort_values("testo").reset_index(drop=True)
    _F = Fondi(0)
    _F.val = m.Valuta(_F.d, memoria=500_000_000)
    cartella = dati.TMP / "sconto"
    cartella.mkdir(parents=True, exist_ok=True)
    pool = C.nuovo_pool()
    passo = 3000
    for k in range(0, len(t), passo):
        f = cartella / f"pezzo_{k:06d}.npy"
        if f.exists():
            continue
        a = t.albero.iloc[k:k + passo].tolist()
        out = [x for g in pool.map(_sharpe_soli, [a[i:i + 50] for i in range(0, len(a), 50)]) for x in g]
        np.save(f, np.array(out))
        C.diario_file(f"sconto: {k + len(a)}/{len(t)} formule")
    pool.shutdown()
    t["sharpe"] = np.concatenate([np.load(cartella / f"pezzo_{k:06d}.npy") for k in range(0, len(t), passo)])
    t[["testo", "sharpe"]].to_parquet(dati.DP / "sharpe_versioni.parquet", index=False)
    for f in cartella.iterdir():
        f.unlink()


# ---------------------------------------------------------------- la lettura
def mesi(x):
    g = x.groupby([x.index.year, x.index.month])
    v = [(1 + s).prod() - 1 for _, s in g if len(s) >= 10]
    return float(100 * np.mean(np.array(v) > 0))


def lettura():
    from stock.ricerca.prova_001.esame import esame, prob_non_fortuna
    from stock.ricerca.giudizio import giudizio
    L = elenco(0)
    tab = pd.read_parquet(SERIE / "serie_0.parquet")
    spy, cont = tab["SPY"], tab["contanti"]
    sh = pd.read_parquet(dati.DP / "sharpe_versioni.parquet").sharpe.tolist()
    f0 = pd.read_parquet(dati.DP / "formule_0.parquet", columns=["tratto", "testo"])
    n_fondi = f0[f0.tratto == "fondi"].testo.nunique()
    n_az = f0[f0.tratto != "fondi"].testo.nunique()
    N = n_fondi + n_az + 3
    caso = {}
    for g in range(1, 21):
        z = pd.read_parquet(SERIE / f"serie_{g}.parquet")
        for v in VERSIONI:
            if f"{v}|x" in z:
                caso.setdefault(v, []).append(misura(z[f"{v}|x"], z["SPY"], z["contanti"].to_numpy()))
    ris = dict(n_versioni=N, formule_fondi=n_fondi, formule_azioni=n_az, spy=dict(
        annuo=spy_annuo(spy), discesa=discesa(spy), mesi=mesi(spy), per_anno={int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)},
        sharpe_oltre=misura(spy, spy, cont.to_numpy())["sharpe_oltre"]), versioni={})
    nomi = [c.split("|")[0] for c in tab.columns if c.endswith("|x")]
    for v in nomi:
        x = tab[f"{v}|x"]
        anni_c = len(x) / 252
        q = misura(x, spy, cont.to_numpy())
        e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=N)
        diff = esame(x - spy, sharpe_versioni=sh, n_versioni=N)
        g = giudizio(e)
        iv = e["in_vigore"]
        n_cap = min(iv["giorni_efficaci"], len(x))
        mm = e["misure"]
        pa = {}
        for a, s in x.groupby(x.index.year):
            c, k = (1 + s).prod() - 1, (1 + cont[s.index]).prod() - 1
            pa[int(a)] = dict(strategia=float(c), contanti=float(k), spy=ris["spy"]["per_anno"][int(a)], oltre_somma=float(e["per_anno"][int(a)]))
        r = dict(annuo=q["annuo"], discesa=q["discesa"], sharpe_oltre=q["sharpe_oltre"], sharpe_totale=float(x.mean() / x.std() * math.sqrt(252)), mesi=mesi(x), per_anno=pa,
                 punto1=q["punto1"], p_batte_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 p_batte_spy_giorni_veri=prob_non_fortuna(mm["sharpe"], n_cap, mm["asimmetria"], mm["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
                 p_differenza=diff["esame"]["sconto"]["probabilita"], t_robusto=iv["t_robusto"], t_giorni_veri=mm["sharpe"] * math.sqrt(n_cap / 252),
                 giorni_efficaci=iv["giorni_efficaci"], giorni=len(x), p_sconto=e["esame"]["sconto"]["probabilita"], p_senza_sconto=e["esame"]["sconto"]["probabilita_senza"],
                 esame=g["scritta"], esame_passa=g["passa"], anni_in_perdita=g["anni_in_perdita"],
                 anni_in_perdita_composto=[a for a, y in pa.items() if y["strategia"] - y["contanti"] < 0],
                 investito=float(tab[f"{v}|comprato"].mean()), venduto=float(tab[f"{v}|venduto"].mean()),
                 esposizione_massima=float((tab[f"{v}|comprato"] + tab[f"{v}|venduto"]).max()), spese_annue=float(tab[f"{v}|spese"].sum() / anni_c),
                 scambio_annuo=float(tab[f"{v}|scambio"].sum() / anni_c), ordini=int(tab[f"{v}|ordini"].sum()), aperture=int(tab[f"{v}|aperture"].sum()))
        prestito = 0.03 * float((tab[f"{v}|venduto"]).mean())
        r["lordo_sopra_spy_annuo"] = float((x.mean() - spy.mean()) * 252 + r["spese_annue"] + prestito)
        if v in caso:
            passati = sum(c["punto1"] for c in caso[v])
            sotto = sum(c["sharpe_oltre"] < q["sharpe_oltre"] for c in caso[v])
            n = len(caso[v])
            ok = (passati <= 1 and sotto >= 19) if n == 20 else (passati == 0 and sotto == n)
            r["caso"] = dict(giri=n, passano_punto1=passati, sharpe_sotto_il_vero=sotto, sharpe_dei_giri=[round(c["sharpe_oltre"], 3) for c in caso[v]],
                             annuo_dei_giri=[round(c["annuo"], 4) for c in caso[v]], passa=bool(ok))
            K = L["fondi"]["conti"]["K"]
            c1, c2, c3, c4 = q["punto1"], r["p_batte_spy"] >= 0.8 and r["p_differenza"] >= 0.8, g["passa"], ok
            r["lettura"] = dict(punto1=c1, punto2=bool(c2), punto3=bool(c3), punto4=bool(c4), almeno_10_formule=bool(K >= 10), passa=bool(c1 and c2 and c3 and c4 and K >= 10))
        ris["versioni"][v] = r
    ris["conti_ricerca"] = {k: v["conti"] for k, v in L.items()}
    ris["prime_10"] = L["fondi"]["formule"][:10]
    ris["info"] = json.loads((SERIE / "info_0.json").read_text())
    (dati.QUI / "risultati_numeri.json").write_text(json.dumps(ris, indent=1))
    registra([f"{v},versione,{r['annuo']:.4f},{r['discesa']:.4f},{r['sharpe_oltre']:.3f},{ris['spy']['annuo']:.4f},{int(r['punto1'])},{L['fondi']['conti']['K']}"
              for v, r in ris["versioni"].items() if v in VERSIONI])


if __name__ == "__main__":
    C.scalda()
    if sys.argv[1] == "versioni":
        versioni(int(sys.argv[2]))
    else:
        {"sconto": sconto, "lettura": lettura}[sys.argv[1]]()
