"""Prova 159: le 5 versioni, i controlli C1-C4 e le misure accanto. Regole: REGOLE.md (con la modifica del 23 dicembre); letture: AMBIGUITA.md.

    python3 -m stock.ricerca.prova_159.prova            # versioni, C1, C3, misure; scrive risultati/ e aggiunge righe a varianti.csv
    python3 -m stock.ricerca.prova_159.prova c2         # ripetere finché scrive «C2 finito»
    python3 -m stock.ricerca.prova_159.prova c4         # ripetere finché scrive «C4 finito»

Si rifiuta di partire se il passo 0 (regola nuova) non è passato. Nessun dato dal 2025. Seme 159.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as ES
from stock.ricerca.prova_159 import eventi as E

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
CONTROLLO = RIS / "controllo_date.csv"
REGISTRO = QUI / "varianti.csv"
SEME, N_CASO = 159, 1000
C_TIT, C_SPY, SEC = 0.0005, 0.0002, 0.0000206
DEBITO, PRESTITO = 0.0675, 0.02
VERSIONI = {
    "V1": dict(quota=5, gambe=[(-1, 0, 1)], peso=0.10, tetto=1.0),
    "V2": dict(quota=2, gambe=[(-1, 0, 1)], peso=0.10, tetto=1.0),
    "V3": dict(quota=5, gambe=[(-1, 1, 1)], peso=0.10, tetto=1.0),
    "V4": dict(quota=5, gambe=[(-1, 0, 1), (0, 5, -1)], peso=0.10, tetto=1.0),
    "V5": dict(quota=5, gambe=[(-1, 0, 1)], peso=0.20, tetto=2.0),
}


class NonMisurabile(Exception):
    pass


def controlla_passo0(percorso: Path = CONTROLLO) -> dict:
    """Regola nuova: limite inferiore al 95% (una coda, Clopper-Pearson) della quota di date giuste >= 0,90, con almeno 60 documenti."""
    if not percorso.exists():
        raise NonMisurabile("manca il controllo delle date")
    d = pd.read_csv(percorso)
    t = d[d["esito"] != "non trovato"]
    n, k = len(t), int((t["esito"] == "coincide").sum())
    basso = float(stats.beta.ppf(0.05, k, n - k + 1)) if k else 0.0
    if not (n >= 60 and basso >= 0.90):
        raise NonMisurabile(f"passo 0 non passato: {k} su {n}, limite inferiore {basso:.3f}")
    return {"estratti": len(d), "documenti": n, "giuste": k, "limite_inferiore": basso}


class Mercato:
    def __init__(self):
        s, cal, div, u, rend, C, ev, tolti = E.prepara_puliti()
        vault.controlla_serie(C)
        vault.controlla_serie(s)
        self.cal, self.ev, self.tolti, self.div = cal, ev, tolti, div
        self.col = {x: j for j, x in enumerate(C.columns)}
        self.C = C.to_numpy(float)
        CF = C.ffill().to_numpy(float)
        self.CF = CF
        spy = s["Adj Close"].to_numpy(float)
        self.spy = spy
        self.R = np.zeros_like(CF)
        self.R[1:] = np.nan_to_num(CF[1:] / CF[:-1] - 1.0)
        self.rs = np.zeros(len(cal))
        self.rs[1:] = spy[1:] / spy[:-1] - 1.0
        self.a = int(cal.searchsorted(E.INIZIO))
        self.n = len(cal)
        self.giorni = np.ones(self.n)                        # giorni di calendario del giorno t (da t-1 a t)
        self.giorni[1:] = np.diff(cal.values).astype("timedelta64[D]").astype(float)
        self.regol = np.append(self.giorni[1:], 2.0)         # debito: dal regolamento (T+1)
        tit = pd.read_csv(E.DATI / "titoli_alpaca.csv", keep_default_na=False, dtype=str).set_index("simbolo")
        self.prestabile = {x for x, r in tit.iterrows() if r["vendibile_scoperto"] == "True" and r["facile_prestito"] == "True"}
        self.idx = cal[self.a:]
        self.spy_serie = pd.Series(self.rs[self.a:], index=self.idx)

    def posizioni(self, ev: pd.DataFrame, gambe, sposta=None) -> pd.DataFrame:
        """Una riga per posizione: j (titolo), e (chiusura di entrata), x (chiusura di uscita), s (segno). Uscite oltre la fine: tagliate
        (versioni) o scartate (finestre spostate dei controlli, con `sposta`)."""
        i = ev["i"].to_numpy()
        j = np.array([self.col[x] for x in ev["simbolo"]])
        parti = []
        for da, a_, segno in gambe:
            e, x = i + da, i + a_
            if sposta is not None:
                e, x = e + sposta, x + sposta
                ok = (e >= self.a - 1) & (x <= self.n - 1)
            else:
                ok = e <= self.n - 2
                x = np.minimum(x, self.n - 1)
            ok &= np.isfinite(self.C[np.clip(e, 0, self.n - 1), j])
            if segno < 0:
                ok &= np.array([s in self.prestabile for s in ev["simbolo"]])
            parti.append(pd.DataFrame({"j": j[ok], "e": e[ok], "x": x[ok], "s": segno, "ev": np.flatnonzero(ok)}))
        return pd.concat(parti, ignore_index=True)

    def conto(self, pos: pd.DataFrame, peso=0.10, tetto=1.0, c_tit=C_TIT, c_spy=C_SPY, prestito=PRESTITO, spy_netto=False) -> dict:
        n = self.n
        dur = (pos["x"] - pos["e"]).to_numpy()
        k = np.repeat(np.arange(len(pos)), dur)                              # posizione di ogni riga (posizione, giorno)
        passo = np.arange(dur.sum()) - np.repeat(np.cumsum(dur) - dur, dur)
        t = pos["e"].to_numpy()[k] + 1 + passo
        aperte = np.bincount(t, minlength=n)
        w = np.minimum(peso, tetto / np.maximum(aperte[t], 1))
        s = pos["s"].to_numpy()[k]
        j = pos["j"].to_numpy()[k]
        lunghi = np.bincount(t, weights=w * (s > 0), minlength=n)
        corti = np.bincount(t, weights=w * (s < 0), minlength=n)
        q_spy = np.maximum(0.0, 1.0 - lunghi + corti)
        lordo = np.bincount(t, weights=s * w * self.R[t, j], minlength=n) + q_spy * self.rs
        # scambi: differenza di peso fra il giorno prima e il giorno dopo ogni chiusura, per posizione
        primo, ultimo = passo == 0, passo == dur[k] - 1
        mezzo = ~primo
        giorno_scambio = np.concatenate([t[primo] - 1, t[ultimo], t[mezzo] - 1])
        prima = np.concatenate([[0], w[:-1]])
        delta = np.concatenate([s[primo] * w[primo], -s[ultimo] * w[ultimo], s[mezzo] * (w[mezzo] - prima[mezzo])])
        dove = np.maximum(giorno_scambio, self.a)
        giro = np.bincount(dove, weights=np.abs(delta), minlength=n)
        if spy_netto:
            costo = giro * (c_tit + SEC) + np.abs(np.bincount(dove, weights=delta, minlength=n)) * c_spy
        else:
            costo = giro * (c_tit + c_spy + SEC)
        interessi = np.maximum(0.0, lunghi - 1.0) * DEBITO / 360 * self.regol + corti * prestito / 360 * self.giorni
        x = pd.Series((lordo - costo - interessi)[self.a:], index=self.idx)
        return {"serie": x, "impegnato": pd.Series((lunghi + corti)[self.a:], index=self.idx), "giro": float(giro[self.a:].sum()),
                "costo_annuo": float(costo[self.a:].sum() / (n - self.a) * 252),
                "interessi_annui": float(interessi[self.a:].sum() / (n - self.a) * 252)}

    def versione(self, v: str, sposta=None, **kw) -> dict:
        d = VERSIONI[v]
        pos = self.posizioni(self.ev[d["quota"]], d["gambe"], sposta)
        out = self.conto(pos, d["peso"], d["tetto"], **kw)
        out["pos"] = pos
        return out


def composto(x: pd.Series) -> float:
    return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_evento(M: Mercato, pos: pd.DataFrame, costo_lato: float) -> dict:
    e, x, j, s = (pos[c].to_numpy() for c in ("e", "x", "j", "s"))
    lordo = s * ((M.CF[x, j] / M.CF[e, j] - 1) - (M.spy[x] / M.spy[e] - 1))
    return {"posizioni": len(pos), "lordo_medio": float(lordo.mean()), "netto_medio": float(lordo.mean() - 2 * costo_lato),
            "mediana_lorda": float(np.median(lordo)), "quota_positive": float((lordo > 0).mean())}


def registra(variante: str, parametri: dict, m: dict, esito: str, note: str, eventi: int, operazioni: int):
    p = json.dumps(parametri, ensure_ascii=False, sort_keys=True)
    with open(REGISTRO, "a", newline="") as f:
        csv.writer(f).writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 159, variante, p,
                                hashlib.sha256(p.encode()).hexdigest()[:10], "giorni di borsa; ordini alla chiusura", "274a529 + modifica del 23/12",
                                SEME, eventi, operazioni, m.get("sharpe", ""), m.get("annuo", ""), m.get("discesa", ""), esito, note])


def principale():
    p0 = controlla_passo0()
    M = Mercato()
    RIS.mkdir(exist_ok=True)
    cont = contanti_giornalieri(M.idx)
    spy = M.spy_serie
    base = {"annuo": composto(spy), "discesa": discesa(spy), "sharpe_oltre_contanti": ES.sharpe(spy - cont), "giorni": len(spy),
            "primo": str(M.idx[0].date()), "ultimo": str(M.idx[-1].date())}
    conti = {v: M.versione(v) for v in VERSIONI}
    sharpe5 = [ES.sharpe(c["serie"] - cont) for c in conti.values()]
    # versioni delle prove 15 e 87 (accanto)
    r15 = pd.read_csv(QUI.parent / "prova_015" / "varianti.csv")
    r87 = pd.read_csv(QUI.parent / "prova_087" / "varianti.csv")
    altri = list(r15.drop_duplicates("variante", keep="last")["sharpe"]) + list(
        r87[r87.variante.isin(["V1", "V2", "V3", "V4"])].drop_duplicates("variante", keep="last")["sharpe_oltre_contanti"])
    fuori = {"passo0": p0, "spy": base, "versioni": {}, "sharpe_altre_prove": altri}
    for v, c in conti.items():
        x, d = c["serie"], VERSIONI[v]
        es = ES.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sharpe5, n_versioni=5)
        es13 = ES.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sharpe5 + altri, n_versioni=13)
        anni = {int(a): [float((1 + g).prod() - 1), float((1 + spy[g.index]).prod() - 1)] for a, g in x.groupby(x.index.year)}
        imp = {int(a): {"medio": float(g.mean()), "p95": float(g.quantile(0.95)), "massimo": float(g.max())}
               for a, g in c["impegnato"].groupby(c["impegnato"].index.year)}
        pos = c["pos"]
        m = {"annuo": composto(x), "sopra_spy": composto(x) - base["annuo"], "discesa": discesa(x), "sharpe": ES.sharpe(x - cont),
             "costo_annuo": c["costo_annuo"], "interessi_annui": c["interessi_annui"], "giro_annuo": c["giro"] / len(x) * 252,
             "t_robusto": es["in_vigore"]["t_robusto"], "giorni_efficaci": es["in_vigore"]["giorni_efficaci"],
             "prob_senza_sconto": es["in_vigore"]["probabilita"], "prob_sconto5": es["esame"]["sconto"]["probabilita"],
             "prob_sconto13": es13["esame"]["sconto"]["probabilita"],
             "prob_battere_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"], "motivi_esame": es["esame"]["motivi"],
             "anni_conto_e_spy": anni, "capitale_impegnato": imp,
             "lungo": per_evento(M, pos[pos.s > 0], C_TIT + C_SPY + SEC)}
        if v == "V4":
            m["corto"] = per_evento(M, pos[pos.s < 0], C_TIT + C_SPY + SEC)
        m["eventi_per_anno"] = {int(a): int(n) for a, n in M.cal[pos[pos.s > 0].e.to_numpy() + 1].year.value_counts().sort_index().items()}
        fuori["versioni"][v] = m
    # controlli C1 e C3
    ctr = {}
    for nome, sp in (("C1 (P+9 -> P+10)", 10), ("C3 P-2 -> P-1", -1), ("C3 P -> P+1", 1), ("C3 P+1 -> P+2", 2)):
        c = M.versione("V1", sposta=sp)
        x = c["serie"]
        ctr[nome] = {"annuo": composto(x), "sopra_spy": composto(x) - base["annuo"], "discesa": discesa(x), **per_evento(M, c["pos"], C_TIT + C_SPY + SEC)}
    fuori["controlli"] = ctr
    v1 = fuori["versioni"]["V1"]
    c1 = ctr["C1 (P+9 -> P+10)"]
    lettura = {"1_rende_piu_dello_spy": bool(v1["annuo"] > base["annuo"]), "2_discesa_non_superiore": bool(v1["discesa"] >= base["discesa"] - 1e-9),
               "3_sopra_C1": bool(v1["sopra_spy"] > c1["sopra_spy"])}
    lettura["passa"] = all(lettura.values())
    fuori["lettura_V1"] = lettura
    # accanto: costi dei titoli, pareggio, SPY compensato, prestito al 3%
    acc = {}
    for nome, v, kw in (("titoli 0,07%", "V1", dict(c_tit=0.0007)), ("titoli 0,10%", "V1", dict(c_tit=0.0010)),
                        ("SPY compensato", "V1", dict(spy_netto=True)), ("V4 prestito 3%", "V4", dict(prestito=0.03))):
        x = M.versione(v, **kw)["serie"]
        acc[nome] = {"annuo": composto(x), "sopra_spy": composto(x) - base["annuo"], "discesa": discesa(x)}
    basso, alto = -0.01, 0.01
    for _ in range(40):
        mezzo = (basso + alto) / 2
        if composto(M.versione("V1", c_tit=mezzo)["serie"]) > base["annuo"]:
            basso = mezzo
        else:
            alto = mezzo
    acc["costo_per_lato_titoli_di_pareggio"] = (basso + alto) / 2
    fuori["accanto"] = acc
    # file
    (RIS / "misure.json").write_text(json.dumps(fuori, indent=1, ensure_ascii=False))
    pd.DataFrame({"spy": spy, "contanti": cont, **{v: c["serie"] for v, c in conti.items()}}).round(7).to_csv(RIS / "serie.csv", index_label="data")
    pos = conti["V1"]["pos"]
    base_ev = M.ev[5].iloc[pos.ev.to_numpy()]
    lordo = (M.CF[pos.x, pos.j] / M.CF[pos.e, pos.j] - 1) - (M.spy[pos.x] / M.spy[pos.e] - 1)
    tab = base_ev[["simbolo", "P", "process_date", "rate", "rapporto"]].assign(sopra_spy=lordo)
    tab.round(5).to_csv(RIS / "eventi_v1.csv", index=False)
    M.tolti[["versione", "simbolo", "P", "rate", "rapporto", "motivo"]].round(4).to_csv(RIS / "eventi_tolti.csv", index=False)
    pd.concat([tab.nlargest(8, "sopra_spy"), tab.nsmallest(8, "sopra_spy")]).round(4).to_csv(RIS / "eventi_estremi.csv", index=False)
    for v, m in fuori["versioni"].items():
        d = VERSIONI[v]
        esito = ("interessante" if lettura["passa"] else "non interessante") if v == "V1" else "accanto (non salva V1)"
        registra(v, d, m, esito, f"sopra SPY {m['sopra_spy']:+.4f}; prob. sconto 5 {m['prob_sconto5']:.3f}; passo 0 con la regola nuova",
                 m["lungo"]["posizioni"], 2 * len(conti[v]["pos"]))
    for nome, c in ctr.items():
        registra(nome, {"controllo": nome}, {"annuo": c["annuo"], "discesa": c["discesa"]}, "controllo", f"sopra SPY {c['sopra_spy']:+.4f}",
                 c["posizioni"], 2 * c["posizioni"])
    print("SPY", round(base["annuo"], 4), round(base["discesa"], 4), base["giorni"])
    for v, m in fuori["versioni"].items():
        print(v, f"{m['annuo']:.4f} {m['sopra_spy']:+.4f} dd {m['discesa']:.4f} sh {m['sharpe']:.3f} lordo {m['lungo']['lordo_medio']*1e4:.1f}pb t {m['t_robusto']:.2f} p5 {m['prob_sconto5']:.3f} vsSPY {m['prob_battere_spy']:.3f}")
    for nome, c in ctr.items():
        print(nome, f"{c['sopra_spy']:+.4f} dd {c['discesa']:.4f} lordo {c['lordo_medio']*1e4:.1f}pb")
    print(lettura, {k: (v if isinstance(v, float) else round(v["sopra_spy"], 4)) for k, v in acc.items()})


def c2():
    """1000 segnali rimescolati: ogni evento di V1 spostato di k in [-20,-3] o [3,20]; la sua lettura intera con il suo C1."""
    controlla_passo0()
    M = Mercato()
    f = RIS / "c2.csv"
    fatti = pd.read_csv(f) if f.exists() else pd.DataFrame()
    rng = np.random.default_rng(SEME)
    scelte = np.concatenate([np.arange(-20, -2), np.arange(3, 21)])
    ev = M.ev[5]
    mosse = rng.choice(scelte, size=(N_CASO, len(ev)))          # tutte estratte subito: stesso risultato anche a pezzi
    base_a, base_d = composto(M.spy_serie), discesa(M.spy_serie)
    reale = json.loads((RIS / "misure.json").read_text())
    c1_vero = reale["controlli"]["C1 (P+9 -> P+10)"]["sopra_spy"]
    righe, t0 = [], time.time()
    for n in range(len(fatti), N_CASO):
        if time.time() - t0 > 35:
            break
        k = mosse[n]
        x = M.conto(M.posizioni(ev, [(-1, 0, 1)], k))["serie"]
        y = M.conto(M.posizioni(ev, [(-1, 0, 1)], k + 10))["serie"]
        g, g1, dd = composto(x) - base_a, composto(y) - base_a, discesa(x)
        righe.append({"n": n, "sopra_spy": g, "discesa": dd, "c1_sopra_spy": g1, "passa": bool(g > 0 and dd >= base_d - 1e-9 and g > g1),
                      "passa_contro_c1_vero": bool(g > 0 and dd >= base_d - 1e-9 and g > c1_vero)})
    d = pd.concat([fatti, pd.DataFrame(righe)])
    d.round(6).to_csv(f, index=False)
    if len(d) < N_CASO:
        print("C2", len(d), "di", N_CASO)
        return
    v1 = reale["versioni"]["V1"]["sopra_spy"]
    out = {"estrazioni": len(d), "passano_la_lettura": int(d.passa.sum()), "passano_contro_c1_vero": int(d.passa_contro_c1_vero.sum()),
           "rendono_piu_dello_spy": int((d.sopra_spy > 0).sum()), "percentile_di_V1": float((d.sopra_spy < v1).mean()),
           "sopra_spy_mediana": float(d.sopra_spy.median()), "sopra_spy_p95": float(d.sopra_spy.quantile(0.95))}
    (RIS / "c2.json").write_text(json.dumps(out, indent=1))
    registra("C2", {"estrazioni": N_CASO, "spostamento": "3..20"}, {}, "controllo", json.dumps(out), len(ev), 0)
    print("C2 finito", out)


def c4():
    """Società con un prospetto di reinvestimento (S-3D, S-3DPOS) negli ultimi 4 anni contro le altre, eventi di V1."""
    controlla_passo0()
    from stock.ricerca.prova_159 import controllo_date as CD
    M = Mercato()
    ev = M.ev[5]
    cache = QUI / "dati" / "s3d.json"
    s3 = json.loads(cache.read_text()) if cache.exists() else {}
    cik = [CD.cik_di(s, p)[0] for s, p in zip(ev.simbolo, ev.P)]
    CD._fine[0] = time.time() + 40
    try:
        for c in sorted({x for x in cik if x}):
            if str(c) in s3:
                continue
            j = CD.prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
            if j is None:
                s3[str(c)] = None
                continue
            j = j.json()
            blocchi = [j["filings"]["recent"]]
            for f in j["filings"]["files"]:
                if f["filingTo"] >= "2016-01-01" and f["filingFrom"] <= "2024-12-31":
                    blocchi.append(CD.prendi("https://data.sec.gov/submissions/" + f["name"]).json())
            s3[str(c)] = sorted({g for b in blocchi for m, g in zip(b["form"], b["filingDate"]) if m in ("S-3D", "S-3DPOS") and g <= "2024-12-31"})
    except CD.Scaduto:
        cache.write_text(json.dumps(s3))
        print("C4 scaricati", len(s3))
        return
    cache.write_text(json.dumps(s3))
    gruppo = []
    for c, p in zip(cik, ev.P):
        d = s3.get(str(c)) if c else None
        if d is None:
            gruppo.append("")
            continue
        da = str((p - pd.DateOffset(years=4)).date())
        gruppo.append("con" if any(da < x <= str((p - pd.Timedelta(days=1)).date()) for x in d) else "senza")
    gruppo = np.array(gruppo)
    out = {"senza_codice": int((gruppo == "").sum())}
    for g in ("con", "senza"):
        sotto = ev[gruppo == g]
        out[g] = {"eventi": len(sotto)}
    if min(out["con"]["eventi"], out["senza"]["eventi"]) >= 100:
        base_a = composto(M.spy_serie)
        for g in ("con", "senza"):
            pos = M.posizioni(ev[gruppo == g].reset_index(drop=True), [(-1, 0, 1)])
            x = M.conto(pos)["serie"]
            out[g].update(per_evento(M, pos, C_TIT + C_SPY + SEC), annuo=composto(x), sopra_spy=composto(x) - base_a, discesa=discesa(x))
    (RIS / "c4.json").write_text(json.dumps(out, indent=1))
    registra("C4", {"moduli": "S-3D, S-3DPOS", "anni": 4}, {}, "controllo", json.dumps(out), len(ev), 0)
    print("C4 finito", out)


if __name__ == "__main__":
    {"c2": c2, "c4": c4}.get(sys.argv[1] if len(sys.argv) > 1 else "", principale)()
