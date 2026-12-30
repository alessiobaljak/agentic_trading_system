"""Prova 327 (regole TRECENTOVENTISETTESIMA.md, con «Chiuso prima del calcolo», commit 6684a6e): il letargo che si rompe.
Motore di ordini e stop copiato dalla 325 (stesse scelte); cambiano universo, segnale, livello, tenuta (14 giorni) e priorità (volume).

Uso: python3 -W ignore -m research.programma7.trecentoventisettesima --cancello   (solo il conto delle entrate, nessun rendimento)
     python3 -W ignore -m research.programma7.trecentoventisettesima              (cancello, tre varianti, controlli, esami)
Solo il periodo di sviluppo (2021-2024)."""
from __future__ import annotations

import json
import sys
from collections import Counter

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

QUI = d305.QUI
RIS = QUI / "risultati_trecentoventisettesima"
ID = "trecentoventisettesima"
SCALA = "giornaliera (decisione alle 00:00), esecuzione su candele a 1 ora"
BASI = {"F5": QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz",
        "F5T": QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz",
        "G1": QUI / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz"}
G0, GF = sc.giorno(2021, 1, 1), vault.GIORNO_FINE
H0, NH = G0 * 24, (GF - G0 + 1) * 24
LUNEDI = d295.LUNEDI
ANNI = (2021, 2022, 2023, 2024)
TAKER, CAPITALE, QUOTA, POSTI, SALTO = 0.0005, 1000.0, 0.10, 10, 0.02
VARIANTI = {"A": (7, False), "B": (20, False), "C": (7, True)}
CANCELLO = {"A": (208, 243, 222, 204), "B": (140, 145, 162, 132), "C": (208, 243, 222, 204), "rif": (229, 168, 283, 289)}
TENUTA = 14
anno = lambda g: int(sc.data(int(g))[:4])


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.pan, self.sim, self.t0 = pan, pan["simboli"], int(pan["t0"])
        t0 = self.t0
        H, L, C, V = (pan[k] for k in ("high", "low", "close", "quote_volume"))
        self.H, self.L, self.C = H, L, C
        fuori = set(pan["non_monete"]) | {"BTCUSDT"}
        amm = np.array([s not in fuori for s in self.sim])
        ncl = np.cumsum(np.isfinite(C), axis=0)
        W = np.full(C.shape, np.nan)                       # ampiezza della finestra di 7 giorni che finisce nel giorno e
        for e in range(6, len(C)):
            W[e] = H[e - 6:e + 1].max(0) / L[e - 6:e + 1].min(0) - 1        # un giorno mancante = finestra non valida
        self.aff, self.basse = {}, {}                      # aff = in letargo, basse = non ferme (riferimento)
        for d in range(G0, GF + 1):
            i = d - t0
            med = np.nanmean(V[i - 30:i], axis=0)
            c = np.flatnonzero(amm & (ncl[i - 1] >= 188) & np.isfinite(med))     # in ordine di nome (parità)
            u = c[np.argsort(-med[c], kind="stable")][:100]
            cur, past = W[i - 1, u], W[i - 181:i - 1][:, u]
            nv = np.isfinite(past).sum(0)
            ok = np.isfinite(cur) & (nv >= 90)
            for dove, conta in ((self.aff, (past > cur).sum(0)), (self.basse, (past < cur).sum(0))):
                dove[d] = [(int(j), float(med[j])) for j, x in zip(u, ok & (conta >= 0.8 * nv - 1e-9)) if x]   # (moneta, volume medio)
        pc = np.vstack([np.full((1, C.shape[1]), np.nan), C[:-1]])
        self.TR = np.fmax(H - L, np.fmax(np.abs(H - pc), np.abs(L - pc)))
        usate = sorted({j for l in (self.aff, self.basse) for v in l.values() for j, _ in v} | {self.sim.index("BTCUSDT")})
        self.ore, self.fund, self.fine, self.scarto = {}, {}, {}, {}
        idx = np.arange(H0, H0 + NH)
        for j in usate:
            self._carica(j, idx)
        self.btc = self.sim.index("BTCUSDT")

    def _carica(self, j: int, idx):
        s, t0 = self.sim[j], self.t0
        base, dal, al = sc.simbolo_base(s, self.pan.get("rilanci"))
        o = vault.ore_sviluppo(s)
        a = o[["open", "high", "low", "close"]].reindex(idx).to_numpy(float) if len(o) else np.full((NH, 4), np.nan)
        if dal is not None:
            a[idx < dal * 24] = np.nan
        cf = pd.Series(a[:, 3]).ffill().to_numpy()
        self.ore[j] = (a[:, 0], a[:, 1], a[:, 2], a[:, 3], cf)
        ok = np.flatnonzero(np.isfinite(a[:, 0]))
        vol = np.flatnonzero(np.nan_to_num(self.pan["quote_volume"][:, j]) > 0)
        ultima = int(ok[-1]) if len(ok) else -1
        if len(vol):
            ultima = min(ultima, (int(vol[-1]) + t0 - G0) * 24 + 23)
        self.fine[j] = ultima
        self.scarto[j] = float(sc.m5.scarto(s))
        arch, nuovi = sc._regolamenti(base, True)[:2]
        f = pd.concat([arch, nuovi], ignore_index=True) if len(nuovi) else arch
        m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
        tasso = f["tasso"].to_numpy(float)
        ok = (m > G0 * 1440) & (m < (GF + 1) * 1440)
        if dal is not None:
            ok &= m >= dal * 1440
        if al is not None:
            ok &= m < al * 1440
        m, tasso = m[ok], tasso[ok]
        # giorni stimati: al posto dei regolamenti, la stima del pannello a fine giorno
        st = np.flatnonzero(self.pan["funding_stimato"][:, j]) + t0
        st = st[(st >= G0) & (st < GF)]
        tengo = ~np.isin((m - 1) // 1440, st)
        m = np.concatenate([m[tengo], (st + 1) * 1440])
        tasso = np.concatenate([tasso[tengo], self.pan["funding"][st - t0, j]])
        stim = np.concatenate([np.zeros(tengo.sum(), bool), np.ones(len(st), bool)])
        k = np.argsort(m, kind="stable")
        m, tasso, stim = m[k], tasso[k], stim[k]
        h = np.clip(m // 60 - H0, 0, NH - 1)
        p = np.where(np.isfinite(a[h, 0]), a[h, 0], cf[np.maximum(h - 1, 0)])
        val = np.nan_to_num(tasso * p)
        self.fund[j] = (m, np.concatenate([[0.0], np.cumsum(val)]), np.concatenate([[0.0], np.cumsum(np.where(stim, val, 0.0))]))

    def paga(self, j: int, da_min: int, a_min: int) -> tuple:
        """Somma di tasso*prezzo dei regolamenti con da_min < minuto <= a_min, e la parte stimata."""
        m, c, cs = self.fund[j]
        a, b = np.searchsorted(m, da_min, "right"), np.searchsorted(m, a_min, "right")
        return (float(c[b] - c[a]), float(cs[b] - cs[a])) if b > a else (0.0, 0.0)


def simula(d: Dati, lista: dict, n: int, copertura: bool = False, ritardo: bool = False, salto: float = 0.0) -> dict:
    t0, btc = d.t0, d.btc
    bO, bH, _, bC, bCF = d.ore[btc]
    sb = d.scarto[btc]
    pos, uscita, attese, ops, ordini = {}, {}, {}, [], {}
    realizzato, E = 0.0, CAPITALE
    V = np.full(GF - G0 + 2, np.nan)
    picco, dd_peggio = CAPITALE, 0.0
    contati = Counter()
    peggio_anno = {}
    rovina = None
    dd_anno, esposizione = {}, 0.0

    def valore(j, p, prezzo, ora, pb):
        """Guadagno non realizzato di una posizione, al netto della spesa d'entrata e del funding già pagato."""
        f = d.paga(j, p["h"] * 60, ora * 60)[0]
        v = p["N"] * (prezzo / p["p"] - 1) - p["N"] * (TAKER + d.scarto[j]) - p["N"] * f / p["p"]
        if copertura:
            fb = d.paga(btc, p["tb"], ora * 60)[0]
            v += p["B"] * (-(pb / p["pb"] - 1) - (TAKER + sb) + fb / p["pb"])
        return v

    def chiudi(j, k, prezzo, tipo, pb, tb):
        nonlocal realizzato
        p = pos.pop(j)
        ora = H0 + k
        giorno = ora // 24
        ratio = prezzo / p["p"]
        extra = salto if tipo.startswith("stop") else 0.0
        lordo = p["N"] * (ratio - 1)
        spese = p["N"] * (TAKER + d.scarto[j]) + p["N"] * ratio * (TAKER + d.scarto[j] + extra)
        f, fs = d.paga(j, p["h"] * 60, ora * 60)
        f, fs = p["N"] * f / p["p"], p["N"] * fs / p["p"]
        lb = sbb = fb = 0.0
        if copertura:
            rb = pb / p["pb"]
            lb = -p["B"] * (rb - 1)
            sbb = p["B"] * (TAKER + sb) * (1 + rb)
            x, xs = d.paga(btc, p["tb"], tb)
            fb = -p["B"] * x / p["pb"]                     # venduto: il funding positivo si incassa (spesa negativa)
            fs -= p["B"] * xs / p["pb"]
        netto = lordo + lb - spese - sbb - f - fb
        realizzato += netto
        ops.append({"giorno_uscita": giorno, "giorno_entrata": p["h"] // 24, "giorno_ordine": p["d0"], "moneta": d.sim[j],
                    "ora_entrata": str(pd.Timestamp(p["h"] * 3600, unit="s")), "ora_uscita": str(pd.Timestamp(ora * 3600, unit="s")),
                    "prezzo_entrata": p["p"], "prezzo_uscita": prezzo, "valore": p["N"], "lordo_moneta": lordo, "lordo_btc": lb,
                    "spese": spese + sbb, "funding": f + fb, "funding_stimato": fs, "netto": netto, "tipo": tipo,
                    "durata_ore": ora - p["h"]})
        uscita[j] = giorno

    def apri(j, k, prezzo, N, d0, a):
        ora = H0 + k
        p = {"h": ora, "p": prezzo, "N": N, "d0": d0, "a": a, "m": prezzo, "s": prezzo - 2 * a, "dovuta": False}
        if copertura:
            p["B"] = max(N, 100.0)
            contati["btc_arrotondato"] += N < 100.0
            p["pb"], p["tb"] = float(bC[k] if np.isfinite(bC[k]) else bCF[k]), (ora + 1) * 60
        pos[j] = p
        contati["entrate_" + str(anno(d0))] += 1

    for k in range(NH):
        dd, hh = (H0 + k) // 24, k % 24
        pbo = float(bO[k] if np.isfinite(bO[k]) else bCF[max(k - 1, 0)])
        # 1) uscite a tempo (e quelle dovute rimaste in un buco)
        for j in list(pos):
            p = pos[j]
            if hh == 0 and dd >= p["d0"] + TENUTA:
                p["dovuta"] = True
            o = d.ore[j][0][k]
            if p["dovuta"] and np.isfinite(o):
                chiudi(j, k, float(o), "tempo", pbo, (H0 + k) * 60)
        if hh == 0:
            # 2) stop aggiornati
            for j, p in pos.items():
                c = d.C[dd - 1 - t0, j]
                if dd > p["h"] // 24 and np.isfinite(c):
                    p["m"] = max(p["m"], float(c))
                    p["s"] = p["m"] - 2 * p["a"]
            # valore del conto alle 00:00
            E = CAPITALE + realizzato + sum(valore(j, p, float(d.ore[j][4][max(k - 1, 0)] if not np.isfinite(d.ore[j][0][k])
                                                                else d.ore[j][0][k]), H0 + k, pbo) for j, p in pos.items())
            V[dd - G0] = E
            if E > 0:
                esposizione = max(esposizione, sum(p["N"] for p in pos.values()) / E)
            # 3) ordini del giorno
            ordini = {}
            i = dd - t0
            if len(pos) + len(attese) < POSTI:
                for j, f in lista[dd]:
                    if j in pos or j in attese or (j in uscita and dd - uscita[j] < 7) or not np.isfinite(d.C[i, j]):
                        continue
                    w, a = d.H[i - n:i, j], d.TR[i - 14:i, j]
                    if not np.isfinite(w).any() or not np.isfinite(a).any():
                        continue
                    ordini[j] = (float(np.nanmax(w)), f, float(np.nanmean(a)))
                    contati["ordini"] += 1
                    contati["ordini_senza_24_ore"] += int(np.isfinite(d.ore[j][0][k:k + 24]).sum() < 24)
        occupati = len(pos) + len(attese)
        uscenti, entrate_ora = [], []
        # ritardo: le entrate scattate l'ora prima
        for j, (N, d0, a) in list(attese.items()):
            del attese[j]
            o = d.ore[j][0][k]
            if np.isfinite(o):
                apri(j, k, float(o), N, d0, a)
                entrate_ora.append(j)
            else:
                contati["ritardo_senza_ora"] += 1
                occupati -= 1
        for j, p in pos.items():
            if j in entrate_ora or p["dovuta"]:
                continue
            o, lo = d.ore[j][0][k], d.ore[j][2][k]
            if np.isfinite(lo) and (o <= p["s"] or lo <= p["s"]):
                uscenti.append((j, float(o) if o <= p["s"] else p["s"], "stop_salto" if o <= p["s"] else "stop"))
        scattati = sorted([j for j, (liv, _, _) in ordini.items() if d.ore[j][1][k] > liv], key=lambda j: (-ordini[j][1], d.sim[j]))
        for j in scattati:
            if occupati >= POSTI:
                break
            liv, _, a = ordini.pop(j)
            minimo = 20.0 if d.sim[j] == "ETHUSDT" else 5.0
            N = QUOTA * E
            if N < minimo:
                contati["sotto_minimo"] += 1
                continue
            occupati += 1
            if ritardo:
                if k + 1 < NH:
                    attese[j] = (N, dd, a)
                continue
            apri(j, k, max(liv, float(d.ore[j][0][k])), N, dd, a)
            entrate_ora.append(j)
        for j in entrate_ora:                                    # candela d'entrata: minimo sotto lo stop (stretto)
            if d.ore[j][2][k] < pos[j]["s"]:
                uscenti.append((j, pos[j]["s"], "stop_entrata"))
        pbc = float(bC[k] if np.isfinite(bC[k]) else bCF[k])
        for j, prezzo, tipo in uscenti:
            chiudi(j, k, prezzo, tipo, pbc, (H0 + k + 1) * 60)
        if occupati >= POSTI:
            ordini = {}
        # monete finite e fine del periodo: ultima chiusura
        for j in list(pos):
            if k >= d.fine[j] or k == NH - 1:
                tipo = "fine_periodo" if k == NH - 1 else "moneta_finita"
                chiudi(j, k, float(d.ore[j][4][k]), tipo, pbc, (H0 + k + 1) * 60)
        # conto alle chiusure e ai prezzi peggiori dell'ora
        chiuso, peggio = CAPITALE + realizzato, CAPITALE + realizzato
        for j, p in pos.items():
            cf, lo = d.ore[j][4][k], d.ore[j][2][k]
            c = float(cf) if np.isfinite(cf) else p["p"]
            chiuso += valore(j, p, c, H0 + k, pbc)
            peggio += valore(j, p, float(lo) if np.isfinite(lo) else c, H0 + k,
                             float(bH[k]) if np.isfinite(bH[k]) else pbc)
        dd_peggio = max(-1.0, min(dd_peggio, peggio / picco - 1))
        dd_anno[anno(dd)] = max(-1.0, min(dd_anno.get(anno(dd), 0.0), peggio / picco - 1))
        picco = max(picco, chiuso)
        y = anno(dd)
        peggio_anno[y] = max(-1.0, min(peggio_anno.get(y, 0.0), peggio / picco - 1 if peggio > 0 else -1.0))
        if chiuso <= 0:                                          # conto azzerato: si chiude tutto e il conto resta a zero
            for j in list(pos):
                chiudi(j, k, float(d.ore[j][4][k]), "rovina", pbc, (H0 + k + 1) * 60)
            rovina, dd_peggio = sc.data(dd), -1.0
            break
    assert not pos
    V[-1] = CAPITALE + realizzato
    if rovina:
        V[np.isnan(V)] = 0.0
        V[dd - G0 + 1:] = 0.0
    rend = lambda a, b: np.where(a > 0, b / np.where(a > 0, a, 1.0) - 1, 0.0)
    giorni = pd.Series(rend(V[:-1], V[1:]), index=np.arange(G0, GF + 1))
    w = pd.Series(rend(V[LUNEDI - G0], V[LUNEDI + 7 - G0]), index=LUNEDI, name="netto")
    assert not giorni.isna().any() and not w.isna().any()
    vault.controlla_serie(giorni)
    vault.controlla_serie(w, "settimane")
    return {"ops": pd.DataFrame(ops), "giorni": giorni, "w": w, "finale": V[-1] / CAPITALE - 1, "rovina": rovina, "dd_peggio": dd_peggio, "peggio_anno": peggio_anno,
            "contati": dict(contati),
            "dd_anno": dd_anno, "esposizione": float(esposizione)}


def entrate_anno(r: dict) -> tuple:
    return tuple(int(r["contati"].get(f"entrate_{a}", 0)) for a in ANNI)


def riassunto(df: pd.DataFrame) -> dict:
    if not len(df):
        return {"entrate": 0}
    r = df.netto / df.valore
    v, p = r[r > 0], r[r <= 0]
    peggiori = df.assign(r=r).nsmallest(5, "r")
    return {"entrate": int(len(df)), "lordo_usdt": float(df.lordo_moneta.sum() + df.lordo_btc.sum()),
            "lordo_moneta_usdt": float(df.lordo_moneta.sum()), "lordo_btc_usdt": float(df.lordo_btc.sum()),
            "spese_usdt": float(df.spese.sum()), "funding_usdt": float(df.funding.sum()),
            "funding_stimato_usdt": float(df.funding_stimato.sum()), "netto_usdt": float(df.netto.sum()),
            "netto_medio_sul_valore": float(r.mean()), "durata_media_giorni": float(df.durata_ore.mean() / 24),
            "quota_vinte": float((r > 0).mean()), "vincita_media": float(v.mean()) if len(v) else 0.0,
            "perdita_media": float(p.mean()) if len(p) else 0.0, "uscite": {k: int(n) for k, n in df.tipo.value_counts().items()},
            "peggiori": [{"moneta": x.moneta, "entrata": x.ora_entrata, "sul_valore": float(x.r), "usdt": float(x.netto)}
                         for x in peggiori.itertuples()]}


def misure_conto(r: dict) -> dict:
    g, w = r["giorni"], r["w"]
    anni = pd.Series([anno(x) for x in g.index], index=g.index)
    per_anno = {int(a): float(v) for a, v in ((1 + g).groupby(anni).prod() - 1).items()}
    return {"composto": r["finale"], "netto_per_anno": per_anno, "sharpe_52": d305.sharpe(w), "discesa_settimanale": d305.disc(w),
            "discesa_giornaliera": d305.disc(g), "discesa_prezzi_peggiori": r["dd_peggio"], "discesa_prezzi_peggiori_per_anno": r["dd_anno"],
            "esposizione_massima": r["esposizione"], "prezzi_peggiori_per_anno": r["peggio_anno"], "settimana_peggiore": float(w.min()),
            "lunedi_settimana_peggiore": sc.data(int(w.idxmin())), "conto_azzerato_il": r["rovina"]}


def main() -> int:
    d = Dati()
    liste = {"A": (d.aff, 7, False), "B": (d.aff, 20, False), "C": (d.aff, 7, True), "rif": (d.basse, 7, False)}
    base = {k: simula(d, l, n, c) for k, (l, n, c) in liste.items()}
    print("cancello:", {k: entrate_anno(r) for k, r in base.items()})
    diversi = {k: (entrate_anno(r), CANCELLO[k]) for k, r in base.items() if entrate_anno(r) != CANCELLO[k]}
    print("diversi dal cancello scritto:", diversi or "nessuno")
    if "--cancello" in sys.argv:
        return 0
    # il cancello riguarda i segnali: C ha quelli di A, e le entrate in meno vengono dal conto azzerato
    assert all(min(entrate_anno(base[k])) >= 30 for k in ("A", "B", "rif"))
    RIS.mkdir(exist_ok=True)
    q = quota(d.pan, pd.Index(LUNEDI), False)
    basi = {k: d295.base_settimane(f) for k, f in BASI.items()}
    serie = {f"327 {v}": base[v]["w"] for v in VARIANTI}
    ex = ast.esame(candidate=list(serie), base=(dict(serie), []))           # solo le tre serie: le altre prove non contano
    out = {"cancello": {k: entrate_anno(r) for k, r in base.items()}, "diversi_dal_cancello": diversi}

    rif = base["rif"]
    out["riferimento"] = misure_conto(rif) | {"tutto": riassunto(rif["ops"]), "contati": rif["contati"]}
    f5 = basi["F5"]
    gruppi = {"F5 sotto -5%": f5 < -0.05, "F5 fra -5% e 0": (f5 >= -0.05) & (f5 < 0), "F5 da 0 in su": f5 >= 0}
    for v, (n, cop) in VARIANTI.items():
        r = base[v]
        df, w = r["ops"], r["w"]
        anni_e = np.array([anno(x) for x in df.giorno_ordine])
        x = misure_conto(r) | {"tutto": riassunto(df), "per_anno_di_entrata": {a: riassunto(df[anni_e == a]) for a in ANNI},
                               "contati": r["contati"]}
        x["ritardo_un_ora"] = (lambda z: misure_conto(z) | {"tutto": riassunto(z["ops"]), "contati": z["contati"]})(
            simula(d, d.aff, n, cop, ritardo=True))
        z = simula(d, d.aff, n, cop, salto=SALTO)
        x["scarto_2_sugli_stop"] = misure_conto(z) | {"differenza_composto": z["finale"] - r["finale"]}
        x["gruppi_F5"] = {k: {"settimane": int(m.sum()), "media": float(w[m].mean()), "positive": float((w[m] > 0).mean()),
                              "attive": float((w[m] != 0).mean()), "media_F5": float(f5[m].mean()),
                              "per_anno": {a: [int((m & (np.array([anno(t) for t in w.index]) == a)).sum()),
                                               float(w[m & (np.array([anno(t) for t in w.index]) == a)].mean())
                                               if (m & (np.array([anno(t) for t in w.index]) == a)).any() else None] for a in ANNI}}
                          for k, m in gruppi.items()}
        x["correlazione_F5"] = float(np.corrcoef(w, f5)[0, 1])
        x["compagne"] = {nb: d305.compagna(w, b, q) | {"correlazione": float(np.corrcoef(w, b)[0, 1])} for nb, b in basi.items()}
        e = ex["candidate"][f"327 {v}"]
        x["esame"] = e["in_vigore"] | {"misure": e["misure"]}
        out[v] = x
        w.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        r["giorni"].rename("netto").to_frame().to_csv(RIS / f"giorni_{v}.csv.gz")
        df.sort_values(["giorno_uscita", "ora_uscita", "moneta"]).to_csv(RIS / f"operazioni_{v}.csv.gz", index=False, float_format="%.10g")

        passa = [nb for nb, c in x["compagne"].items() if c["passa"]]
        esito = ("compagna passa con " + ",".join(passa) if passa else "compagna no") + "; da sola: " + x["esame"]["esito"]
        motivo = "il motivo non regge" if rif["finale"] >= base["A"]["finale"] else "il motivo regge"
        media_brutte = x["gruppi_F5"]["F5 sotto -5%"]["media"]
        esito += "; " + motivo + ("" if media_brutte > 0 else "; no: nessun guadagno medio con F5 sotto -5%")
        x["motivo"], x["esito"] = motivo, esito
        mis = {"composto": x["composto"], "netto_per_anno": x["netto_per_anno"], "sharpe_52": x["sharpe_52"],
               "discesa_prezzi_peggiori": x["discesa_prezzi_peggiori"], "netto_medio_sul_valore": x["tutto"]["netto_medio_sul_valore"],
               "t_robusto": x["esame"]["t"], "probabilita": x["esame"]["probabilita"],
               "composto_ritardo": x["ritardo_un_ora"]["composto"], "composto_scarto2": x["scarto_2_sugli_stop"]["composto"],
               "composto_riferimento": out["riferimento"]["composto"],
               "media_F5_sotto_5": x["gruppi_F5"]["F5 sotto -5%"]["media"],
               "criteri": {nb: "".join(k[0] if c[k] else "-" for k in c if k[:2] in ("a_", "b_", "c_", "d_", "e_"))
                           for nb, c in x["compagne"].items()}}
        if "--senza-registro" not in sys.argv:                  # per rifare i file senza righe doppie
            prove.registra(ID, v, {"giorni_livello": n, "copertura_btc": cop, "stop_escursioni": 2, "tenuta_giorni": TENUTA, "quota": QUOTA,
                               "posti": POSTI, "finestra": 7, "finestre_passate": 180, "soglia_letargo": 0.8, "universo": 100},
                      SCALA, len(df), mis, esito, seme=d305.SEME)
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    for v in VARIANTI:
        x = out[v]
        print(v, "composto", round(x["composto"], 3), {a: round(y, 3) for a, y in x["netto_per_anno"].items()}, "sharpe", round(x["sharpe_52"], 2))
    print("rif composto", round(out["riferimento"]["composto"], 3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
