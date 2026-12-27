"""Prove 200 e 201: la tavola sedute x titoli, il conto (SPY intero più una gamba a debito) e la lettura delle condizioni. Solo fino al 31/12/2024."""
import csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

R = Path(__file__).parent.parent; D = R / "dati" / "p200"
TASSO, INIZIO = 0.0675, "2017-01-01"


def _tutti(cart):
    return pd.concat([pd.read_parquet(f) for f in sorted((D / cart).glob("*.parquet"))])


def cedole():
    """Unione di Alpaca e Yahoo: date entro 5 giorni = stessa cedola (vale Alpaca)."""
    a = pd.read_parquet(D / "cedole_alpaca.parquet").assign(f="alpaca"); y = pd.read_parquet(D / "cedole_yahoo.parquet").assign(f="yahoo")
    x = pd.concat([a, y]); x["g"] = pd.to_datetime(x.g); x = x[(x.importo > 0) & (x.g <= vault.FINE_SVILUPPO)]
    out = []
    for s, g in x.sort_values(["sim", "g", "f"]).groupby("sim"):
        al = g[g.f == "alpaca"].drop_duplicates(["g", "importo"]); presi = [(r.g, r.importo, "alpaca") for r in al.itertuples()]
        for r in g[g.f == "yahoo"].itertuples():
            if all(abs((r.g - d).days) > 5 for d, _, _ in presi): presi.append((r.g, r.importo, "yahoo"))
        out += [(s, *p) for p in presi]
    return pd.DataFrame(out, columns=["sim", "g", "importo", "fonte"])


class Tavola:
    def __init__(self):
        rif = _tutti("rif").pivot(index="g", columns="sim", values="c"); self.cal = cal = rif.index[rif.SPY.notna()]
        self.spy = rif.SPY.reindex(cal).to_numpy(float); self.pff = rif.PFF.reindex(cal).ffill().to_numpy(float)
        b = _tutti("barre"); b = b[(b.c > 0) & b.g.isin(cal)]
        C_ = b.pivot(index="g", columns="sim", values="c").reindex(cal); self.sim = list(C_.columns); col = {s: j for j, s in enumerate(self.sim)}; self.col = col
        self.C = C_.to_numpy(float); V = b.pivot(index="g", columns="sim", values="v").reindex(cal)[self.sim].to_numpy(float)
        self.V = V; B = self.B = np.isfinite(self.C); n, m = B.shape
        a = _tutti("aste"); a = a[a.g.isin(cal) & a.sim.isin(col)]
        self.AP = np.full((n, m), np.nan); self.AQ = np.zeros((n, m))
        i, j = cal.get_indexer(a.g), a.sim.map(col).to_numpy(); self.AP[i, j] = a.p; self.AQ[i, j] = a.q
        self.DIV = np.zeros((n, m)); c = cedole(); c = c[c.sim.isin(col) & (c.g >= cal[0])]
        for r in c.itertuples():
            k = cal.searchsorted(r.g)
            if k < n: self.DIV[k, col[r.sim]] += r.importo
        # serie: un buco oltre 20 sedute ne apre una nuova. storia = barre della serie fino a t compreso; fine = ultima barra della serie di t
        self.storia = np.zeros((n, m), int); self.fine = np.full((n, m), -1)
        for j in range(m):
            idx = np.flatnonzero(B[:, j]); tagli = np.flatnonzero(np.diff(idx) - 1 > 20) + 1
            for pezzo in np.split(idx, tagli):
                a_, z = pezzo[0], pezzo[-1]; dopo = idx[idx > z]; lim = dopo[0] if len(dopo) else n
                self.storia[a_:lim, j] = np.cumsum(B[a_:lim, j]); self.fine[a_:lim, j] = z
        dv = np.where(B, self.C * np.nan_to_num(V), 0.0)
        self.med = pd.DataFrame(dv).rolling(60).median().shift(1).to_numpy()
        self.prima = np.full((n, m), np.nan); self.prima[1:] = self.C[:-1]
        self.storia_prima = np.zeros((n, m), int); self.storia_prima[1:] = self.storia[:-1]
        self.MARCA = pd.DataFrame(self.C).ffill().to_numpy()
        self.i0 = int(cal.searchsorted(pd.Timestamp(INIZIO)))
        assert cal.max() <= vault.FINE_SVILUPPO and a.g.max() <= vault.FINE_SVILUPPO and c.g.max() <= vault.FINE_SVILUPPO

    def uscita(self, e, j, H):
        """Seduta di vendita di una posizione comprata in e: (x, forzata, aperta)."""
        n = len(self.cal); f = self.fine[e, j]; x = e + H
        while x <= f:
            if self.B[x, j]: return x, False, False
            x += 1
        if f >= n - 1 or (n - 1 - f <= 20 and e + H > n - 1): return n - 1, False, True          # ancora in mano alla fine dei dati
        return max(f, e), True, False                                                              # serie finita: ultima chiusura nota


def simula(T, ordini, H, quanto, compra, vendi, posti=None, tetto=None):
    """ordini: dict e -> lista di (col, prezzo di riferimento, chiave società, priorità, dati) già nell'ordine di precedenza.
    quanto(E_prima, prezzo_pagato, prezzo, dati) -> quote; compra(prezzo, asta) e vendi(prezzo, asta) -> prezzo netto.
    Restituisce (serie dei rendimenti del conto da i0, valore della gamba, posizioni aperte, operazioni)."""
    n, i0 = len(T.cal), T.i0; val = 1e4; pos = []; rend = np.zeros(n - i0); gamba = np.zeros(n - i0); ap = np.zeros(n - i0); oper = []
    giorni = np.diff(T.cal.values).astype("timedelta64[D]").astype(int)
    for t in range(i0, n):
        pnl = 0.0; interesse = TASSO * giorni[t - 1] / 360 * sum(p["valore"] for p in pos)
        for p in pos:                                     # cedole e rivalutazione di ciò che era in mano ieri
            j = p["col"]; p["interesse"] += TASSO * giorni[t - 1] / 360 * p["valore"]
            d = p["q"] * T.DIV[t, j]; p["cedole"] += d; marca = T.MARCA[t, j] if t <= T.fine[p["e"], j] else p["marca"]
            pnl += d + p["q"] * (marca - p["marca"]); p["marca"] = marca; p["valore"] = p["q"] * marca
        for p in [p for p in pos if p["x"] == t and not p["aperta"]]:
            j = p["col"]; asta = not p["forzata"] and T.AP[t, j] > 0
            base = T.AP[t, j] if asta else (p["marca"] if p["forzata"] else T.C[t, j])
            netto = vendi(base, asta); pnl += p["q"] * (netto - p["marca"]); p["netto"] = netto; p["asta_uscita"] = bool(asta); pos.remove(p)
        for col, prezzo, chiave, pri, dati in ordini.get(t, []):
            if any(p["col"] == col or p["chiave"] == chiave for p in pos) or (posti and len(pos) >= posti): continue
            asta = T.AP[t, col] > 0; pagato = compra(prezzo, asta); q = quanto(val, pagato, prezzo, dati)
            if q <= 0 or (tetto and sum(p["q"] * p["pagato"] for p in pos) + q * pagato > tetto): continue
            x, forzata, aperta = T.uscita(t, col, H); marca = T.C[t, col] if T.B[t, col] else prezzo
            if x <= t and not aperta:                     # nessuna seduta dopo: venduto subito all'ultima chiusura
                x, forzata = t + 1, True
                aperta = x > n - 1
            p = dict(dati, col=col, chiave=chiave, e=t, x=min(x, n - 1), forzata=forzata, aperta=aperta, q=q, pagato=pagato, prezzo=prezzo, asta_entrata=bool(asta), marca=marca, valore=q * marca, cedole=0.0, interesse=0.0, netto=np.nan)
            pnl += q * (marca - pagato); pos.append(p); oper.append(p)
        r_spy = T.spy[t] / T.spy[t - 1] - 1
        rend[t - i0] = r_spy + (pnl - interesse) / val; val *= 1 + rend[t - i0]
        gamba[t - i0] = sum(p["valore"] for p in pos); ap[t - i0] = len(pos)
    idx = T.cal[i0:]
    return pd.Series(rend, index=idx), pd.Series(gamba, index=idx), pd.Series(ap, index=idx), oper


def tabella_operazioni(T, oper):
    """Rendimento netto di ogni operazione chiusa (spese e cedole, senza debito), PFF sugli stessi giorni, guadagno in dollari con il suo debito."""
    R_ = []
    for p in oper:
        if p["aperta"]: continue
        e, x, j = p["e"], p["x"], p["col"]; netto = (p["netto"] * p["q"] + p["cedole"]) / (p["pagato"] * p["q"]) - 1
        pff = T.pff[x] / T.pff[e] - 1
        R_.append(dict(simbolo=T.sim[j], entrata=str(T.cal[e].date()), uscita=str(T.cal[x].date()), quote=p["q"], prezzo=p["prezzo"], pagato=p["pagato"], venduto_netto=p["netto"], cedole=p["cedole"],
                       asta_entrata=p["asta_entrata"], asta_uscita=p["asta_uscita"], forzata=p["forzata"], netto=netto, pff=pff, sopra_pff=netto - pff,
                       dollari=p["q"] * (p["netto"] - p["pagato"]) + p["cedole"] - p["interesse"], interesse=p["interesse"], spesa_dollari=p["q"] * p["pagato"]))
    return pd.DataFrame(R_)


def con_errore(t, colonna):
    """Media ed errore standard raggruppando per mese di entrata."""
    if len(t) < 2: return dict(n=len(t), media=float("nan"), errore=float("nan"), t=float("nan"), mesi=0)
    x = t[colonna] - t[colonna].mean(); g = x.groupby(t.entrata.str[:7]).sum(); G, n = len(g), len(t)
    es = float(np.sqrt(G / (G - 1) * (g ** 2).sum()) / n)
    return dict(n=n, media=float(t[colonna].mean()), errore=es, t=float(t[colonna].mean() / es), mesi=G)


def comp(x): return float((1 + x).prod() - 1)


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def sharpe_oc(x, cont): return E.sharpe(x - cont)


def valuta(sims, alte, spy_r, cont, n_versioni, altre_sh=(), altre_sh_d=()):
    """sims, alte: dict versione -> (serie, gamba, aperti, operazioni). Condizioni 1-5 come prova_190."""
    sh = [sharpe_oc(v[0], cont) for v in sims.values()] + list(altre_sh)
    diff = {v: s[0] - spy_r for v, s in sims.items()}
    sh_d = [E.sharpe(d) for d in diff.values()] + list(altre_sh_d)
    out = {}
    for v, (x, gamba, aperti, oper) in sims.items():
        ex = E.esame(x, spy_r, contanti=cont, sharpe_versioni=sh, n_versioni=n_versioni)
        ed = E.esame(diff[v], sharpe_versioni=sh_d, n_versioni=n_versioni)
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
        sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
        p_a = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C.soglia_sharpe(dentro, max(n_versioni, len(sh))))
        anni = x.groupby(x.index.year).apply(comp) - spy_r.groupby(spy_r.index.year).apply(comp)
        no20 = x.index.year != 2020
        tutto, senza = annuo(x) - annuo(spy_r), annuo(x[no20]) - annuo(spy_r[no20])
        xa = alte[v][0]
        r = dict(annuo=annuo(x), annuo_spy=annuo(spy_r), discesa=discesa(x), discesa_spy=discesa(spy_r), annuo_in_piu=tutto, anni_sopra=int((anni > 0).sum()),
                 prob_sharpe_con_sconto=p_a, prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
                 prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], annuo_alte=annuo(xa), discesa_alte=discesa(xa), in_piu_senza_2020=senza,
                 sharpe_oltre_contanti=m["sharpe"], sharpe_spy=sh_spy, t_robusto=iv["t_robusto"], t_differenza=ed["in_vigore"]["t_robusto"],
                 capitale_medio=float(gamba.mean()), capitale_max=float(gamba.max()), capitale_medio_quando_aperto=float(gamba[gamba > 0].mean()) if (gamba > 0).any() else 0.0,
                 quota_giorni_con_posizioni=float((aperti > 0).mean()), aperti_max=int(aperti.max()), operazioni=len(oper), giorni=len(x),
                 esame_intero_passa=ex["esame"]["passa_esame_e_confronto"], motivi_esame="; ".join(ex["esame"]["motivi"]))
        r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]) + 1e-9)
        r["c2"] = bool(r["anni_sopra"] >= 6)
        r["c3"] = bool(min(r["prob_sharpe_con_sconto"], r["prob_differenza_con_sconto"]) >= 0.80)
        r["c4"] = bool(r["annuo_alte"] > r["annuo_spy"] and abs(r["discesa_alte"]) <= abs(r["discesa_spy"]) + 1e-9)
        r["c5"] = bool(tutto > 0 and senza >= tutto / 2)
        out[v] = r
    return out, sh, sh_d


def registra(cartella, prova, v, parametri, mis, esito, note, seme="nessuno"):
    f = cartella / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join(p.read_bytes() for p in sorted(cartella.glob("*.py")) + ([Path(__file__)] if cartella.name != "prova_200" else []))).hexdigest()[:10]
    regole = hashlib.sha1((cartella / "REGOLE.md").read_bytes()).hexdigest()[:10]
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), prova, v, json.dumps(parametri), hashlib.sha1(json.dumps(parametri, sort_keys=True).encode()).hexdigest()[:10], "1 giorno (eventi)",
                    regole, codice, seme, mis.get("giorni", ""), mis.get("operazioni", ""),
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}), esito, note])


def mezzo_scarto(T, casi, seme):
    """casi: lista di (col, seduta). Quotazione in vigore alle 15:58 di 300 casi a caso."""
    from concurrent.futures import ThreadPoolExecutor
    from stock.ricerca.scarica_opzioni import chiedi
    casi = sorted(set(casi)); rng = np.random.default_rng(seme)
    scelti = [casi[i] for i in rng.choice(len(casi), min(300, len(casi)), replace=False)]

    def uno(c):
        j, t = c; g = T.cal[t]; fine = pd.Timestamp(f"{g:%Y-%m-%d} 15:58", tz="America/New_York"); inizio = fine.replace(hour=9, minute=30)
        q = chiedi(f"v2/stocks/{T.sim[j]}/quotes", dict(start=inizio.isoformat(), end=fine.isoformat(), limit=50, feed="sip", sort="desc")).get("quotes") or []
        for x in q:
            if x["bp"] > 0 and x["ap"] > x["bp"] and x["ap"] / x["bp"] - 1 < .2: return (T.sim[j], str(g.date()), x["bp"], x["ap"], x["t"], (x["ap"] - x["bp"]) / (x["ap"] + x["bp"]))
        return (T.sim[j], str(g.date()), np.nan, np.nan, "", np.nan)
    with ThreadPoolExecutor(4) as ex: d = pd.DataFrame(list(ex.map(uno, scelti)), columns=["sim", "g", "denaro", "lettera", "ora", "mezzo"])
    return d
