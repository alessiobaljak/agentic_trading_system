"""Aggiunta alle prove 158 (G1) e 174 (F5): il capitale finale fino a oggi, al centesimo (AGGIUNTA_CAPITALE_FINALE.md, regole 86513191).

Stesso codice delle due prove, cambia solo la fine. F5 riusa le funzioni di centosettantaquattresima.py (importate, non modificate).
G1: la prova 158 ha tutto dentro main(), quindi qui sotto c'e' la copia fedele dei passi 1-3 (conti, candele a 1 ora, simulazione dello stop),
senza il controllo contro prima.py (che ha 2100 righe) e senza le sensibilita'. Prima la parita' con i file gia' committati; se non
coincide ci si ferma.

Uso (dalla radice del repo):
  python3 -m research.programma7.capitale_finale calcola     (serie + parita', lungo)
  python3 -m research.programma7.capitale_finale tabelle     (tabelle e PER_IL_PROPRIETARIO.md dalle serie salvate)
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

import numpy as np
import pandas as pd

getcontext().prec = 60
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_capitale_finale"
RIS_G1 = QUI / "risultati_novantaseiesima"
RIS_F5 = QUI / "risultati_centosettantaquattresima"
ID = "aggiunta_capitale_finale"
SEME = 158
M = {"G1": 1.0, "A": 1.5, "B": 2.0}
LEVA = {"G1": "200%", "A": "300%", "B": "400%"}
MARGINE = 0.01
SOGLIA_STOP = 0.65
SC_ANNO = 365.25


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# ------------------------------------------------------------------ G1 (copia fedele dei passi 1-3 di novantaseiesima.py)
def g1_serie(sc, te, se, ot, vq, cs, es, pr, pan, ps, fine: int) -> dict:
    giorni = np.arange(se.INIZIO, fine, dtype=np.int64)
    nd = len(giorni)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    R0 = np.nan_to_num(R)
    F = np.nan_to_num(pan["funding"][idx])
    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = es.ore_di(s)
        return cache[s]

    def conta(m):
        Wv = W * m
        d = te.conto(Wv, R, F, costo)
        spese, n_tot, n_lim, n_senza = cs.spese_a_limite(Wv, R, giorni, simboli, costo, ore_di=ore)
        d["spese"] = spese
        d["netto"] = d["lordo"] - d["spese"] - d["funding"]
        return d

    senza = {k: conta(m) for k, m in M.items()}
    usate = np.flatnonzero((W != 0).any(axis=0))
    g0 = int(giorni[0])
    oraidx = np.arange(g0 * 24, (g0 + nd) * 24, dtype=np.int64)
    OHLC = {}
    for j in usate:
        b = ore(simboli[j])
        OHLC[j] = None if b.empty else b[["open", "high", "low", "close"]].reindex(oraidx).to_numpy(float).reshape(nd, 24, 4)
    G = []
    for k in range(nd):
        nz = np.flatnonzero(W[k])
        C = np.ones((24, len(nz)))
        Lo = np.ones((24, len(nz)))
        Hi = np.ones((24, len(nz)))
        for q, j in enumerate(nz):
            a = OHLC.get(j)
            o0 = np.nan if a is None else a[k, 0, 0]
            if a is None or not np.isfinite(o0) or not np.isfinite(a[k, :, 3]).any():
                C[23, q] = Lo[23, q] = Hi[23, q] = 1 + R0[k, j]
                continue
            c = pd.Series(a[k, :, 3]).ffill().fillna(o0).to_numpy()
            h = np.where(np.isfinite(a[k, :, 1]), a[k, :, 1], c)
            l = np.where(np.isfinite(a[k, :, 2]), a[k, :, 2], c)
            C[:, q], Hi[:, q], Lo[:, q] = c / o0, h / o0, l / o0
        G.append((nz, C, Lo, Hi))
    lun_ok = lambda x: x + ((-(x + 3)) % 7)
    ap_cache = {}

    def spese_apertura(m, k):
        if (m, k) not in ap_cache:
            W2 = np.vstack([np.zeros(W.shape[1]), W[k] * m])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni[k], giorni[k]]), simboli, costo, ore_di=ore)
            ap_cache[(m, k)] = float(s[1])
        return ap_cache[(m, k)]

    def simula(nome, m, stop):
        d = senza[nome]
        lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
        cap, massimo, capitale_fase, fuori_fino = 1.0, 1.0, 1.0, -1
        capS = np.zeros(nd + 1)
        eventi, liq1, fuori = [], 0, 0
        nuova_fase = True
        for k in range(nd):
            capS[k] = cap
            if k < fuori_fino:
                fuori += 1
                continue
            if k == fuori_fino:
                capitale_fase = cap
                massimo = cap
                nuova_fase = True
            nz, C, Lo, Hi = G[k]
            w = W[k, nz] * m
            sp = spese_apertura(m, k) if (nuova_fase and k > 0 and fuori_fino == k) else sp_n[k]
            nuova_fase = False
            Vc = 1 + (C - 1) @ w - sp
            peg = np.where(w > 0, Lo, Hi)
            Vw = 1 + (peg - 1) @ w - sp
            Pw = peg @ np.abs(w)
            l1 = np.flatnonzero(Vw <= MARGINE * Pw)
            h_stop = None
            run_max = massimo
            if stop:
                for h in range(24):
                    v = cap * Vc[h]
                    run_max = max(run_max, v)
                    if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * capitale_fase):
                        h_stop = h
                        break
            last = 23 if h_stop is None else h_stop
            if len(l1) and l1[0] <= last:
                liq1 += 1
            fk = float(F[k, nz] @ w)
            if h_stop is None:
                cap *= 1 + (lordo[k] - sp - fund[k])
                massimo = max(run_max, cap)
            else:
                chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
                f = fk * (h_stop + 1) / 24
                r = (Vc[h_stop] - 1) - f - chius
                livello = max(SOGLIA_STOP * run_max, SOGLIA_STOP * capitale_fase)
                prima = cap
                cap *= 1 + r
                fuori_fino = lun_ok(k + 3)
                eventi.append({"giorno": sc.data(int(giorni[k])), "ora": h_stop, "conto_inizio_giorno": float(prima),
                               "valore_ora_su_capitale_00": float(Vc[h_stop]), "livello": float(livello), "valore_conto_dopo": float(cap),
                               "riparte": sc.data(int(giorni[fuori_fino])) if fuori_fino < nd else "dopo la fine",
                               "giorni_fuori": int(min(fuori_fino, nd) - k - 1)})
        capS[nd] = cap
        return {"capitale": capS, "eventi": eventi, "liq1": liq1, "giorni_fuori": fuori}

    out = {"giorni": giorni}
    for nome, m in M.items():
        out[nome] = {"con": simula(nome, m, True), "senza": simula(nome, m, False)}
    return out


def settimanale_da_giornaliero(cp: np.ndarray, giorni: np.ndarray) -> pd.Series:
    nd = len(giorni)
    wk = cp[7::7][: nd // 7] / cp[0:nd:7][: nd // 7] - 1
    return pd.Series(wk, index=giorni[0::7][: nd // 7])


# ------------------------------------------------------------------ calcolo
def calcola() -> int:
    from research.programma6 import cinquantaseiesima as cs, esecuzione as es, ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import prima as pr
    from research.programma7 import centosettantaquattresima as f5
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda s: print(s, flush=True)
    ctx = f5.contesto()                       # un solo pannello per tutte e due
    pan, ps = ctx["pan"], ctx["ps"]
    lun_all = ps["lunedi"]
    ultima_riga = len(lun_all) - 1
    fine = int(lun_all[-1]) + 7               # primo giorno dopo l'ultima settimana completa (domenica compresa)
    log(f"[pronto] {time.time() - t0:.0f}s ultimo lunedi {sc.data(int(lun_all[-1]))}, fine (escluso) {sc.data(fine)}, ultimo giorno pannello {sc.data(int(pan['t0'] + len(pan['funding']) - 1))}")
    info = {"commit": cm, "ultimo_lunedi_settimane_complete": sc.data(int(lun_all[-1])), "ultimo_giorno_incluso": sc.data(fine - 1),
            "ultimo_giorno_del_pannello": sc.data(int(pan["t0"] + len(pan["funding"]) - 1)), "inizio": sc.data(se.INIZIO)}
    # funding stimato dentro il periodo (descrittivo)
    fs = pan.get("funding_stimato")
    if fs is not None:
        fsa = np.asarray(fs)
        pesi_giorni = np.flatnonzero(fsa.any(axis=1)) if fsa.ndim == 2 else np.flatnonzero(fsa)
        info["giorni_con_funding_stimato_nel_pannello"] = [sc.data(int(pan["t0"] + i)) for i in (pesi_giorni[:1].tolist() + pesi_giorni[-1:].tolist())] if len(pesi_giorni) else []
        info["numero_giorni_con_funding_stimato"] = int(len(pesi_giorni))

    # ---- G1
    g = g1_serie(sc, te, se, ot, vq, cs, es, pr, pan, ps, fine)
    giorni = g["giorni"]
    log(f"[G1] {time.time() - t0:.0f}s giorni {len(giorni)}")
    serie, eventi = {}, {}
    for nome in M:
        serie[("G1", nome, "con")] = settimanale_da_giornaliero(g[nome]["con"]["capitale"], giorni)
        serie[("G1", nome, "senza")] = settimanale_da_giornaliero(g[nome]["senza"]["capitale"], giorni)
        eventi[f"G1_{nome}"] = g[nome]["con"]["eventi"]
        info[f"G1_{nome}_liquidazioni_1pc_con_stop"] = g[nome]["con"]["liq1"]
        info[f"G1_{nome}_giorni_fuori"] = g[nome]["con"]["giorni_fuori"]
        pd.DataFrame({"giorno": giorni, "capitale_inizio_giorno_con_stop": g[nome]["con"]["capitale"][:-1],
                      "capitale_inizio_giorno_senza_stop": g[nome]["senza"]["capitale"][:-1]}).to_csv(RIS / f"giorni_G1_{nome}.csv.gz", index=False)
    # ---- F5
    W5, simboli, costo = ctx["W5"], ctx["simboli"], ctx["costo"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    nrow = int(righe[-1]) + 1
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    sen = {}
    for k, m in {"F5": 1.0, "A": 1.5, "B": 2.0}.items():
        t = f5.conta(ctx, m, nrow)
        sen[k] = t.iloc[righe[0]:nrow].copy()
    G, stc = f5.rapporti_orari(ctx, righe, lg, anno)
    log(f"[F5 ore] {time.time() - t0:.0f}s")
    ap_cache = {}

    def apertura_di(m):
        def f(k):
            if (m, k) not in ap_cache:
                W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * m])
                s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ctx["ore"])
                ap_cache[(m, k)] = float(s[1])
            return ap_cache[(m, k)]
        return f

    mf = {"F5": 1.0, "A": 1.5, "B": 2.0}
    for nome, m in mf.items():
        ap = apertura_di(m)
        s = f5.simula(ctx, righe, lg, G, sen[nome], m, True, "lunedi", ap)
        s0 = f5.simula(ctx, righe, lg, G, sen[nome], m, False, "lunedi", ap)
        serie[("F5", nome, "con")] = pd.Series(s["rit"], index=lg)
        serie[("F5", nome, "senza")] = pd.Series(s0["rit"], index=lg)
        ev = []
        for e in s["eventi"]:
            kk = int(np.flatnonzero(np.array([sc.data(int(x)) for x in lg]) == e["data"])[0])
            e = dict(e)
            e["conto_inizio_settimana"] = float(s["capitale"][kk])
            ev.append(e)
        eventi[f"F5_{nome}"] = ev
        info[f"F5_{nome}_liquidazioni_1pc_con_stop"] = len(s["liq1"])
        info[f"F5_{nome}_settimane_fuori"] = int(len(s["fuori"]))
        log(f"[F5 {nome}] {time.time() - t0:.0f}s stop {len(ev)}")
    # ---- salva serie
    for (fam, nome, tipo), sr in serie.items():
        sr.rename("netto").to_csv(RIS / f"settimane_{fam}_{nome}_{tipo}_stop.csv.gz")
    (RIS / "stop_eventi.json").write_text(json.dumps(eventi, indent=1, default=conv))
    # ---- parita' (rule 2): per settimana, fino al 4 ottobre 2026 (committate: lunedi' fino al 28 settembre)
    par = {"soglia": 1e-12, "confronti": {}}
    ok = True
    for fam, rdir, nomi_file in (("G1", RIS_G1, {"G1": "settimane_G1.csv.gz", "A": "settimane_A.csv.gz", "B": "settimane_B.csv.gz"}),
                                 ("F5", RIS_F5, {"F5": "settimane_F5.csv.gz", "A": "settimane_A.csv.gz", "B": "settimane_B.csv.gz"})):
        for nome, fn in nomi_file.items():
            variante = [("con", fn)] + ([("senza", fn.replace(".csv.gz", "_senza_stop.csv.gz"))] if fam == "F5" else [])
            for tipo, fz in variante:
                rif = pd.read_csv(rdir / fz, index_col=0)["netto"]
                mio = serie[(fam, nome, tipo)]
                comuni = rif.index.intersection(mio.index)
                dif = (rif.loc[comuni] - mio.loc[comuni]).abs()
                chiave = f"{fam}_{nome}_{tipo}_stop"
                par["confronti"][chiave] = {"settimane_committate": int(len(rif)), "settimane_confrontate": int(len(comuni)),
                                           "ultimo_lunedi_confrontato": sc.data(int(comuni.max())), "differenza_massima": float(dif.max()),
                                           "settimane_oltre_soglia": int((dif > 1e-12).sum()),
                                           "prime_diverse": [(sc.data(int(i)), float(v)) for i, v in dif[dif > 1e-12].head(3).items()]}
                if not (len(comuni) == len(rif) and dif.max() < 1e-12):
                    ok = False
    par["coincide"] = ok
    info["parita"] = par
    (RIS / "info_e_parita.json").write_text(json.dumps(info, indent=1, default=conv))
    prove.registra(ID, "parita", {"controllo": "settimane fino al 28 settembre 2026 entro 1e-12 con i file committati di 158 e 174"}, "settimanale",
                   len(lg), {"coincide": ok, "ultimo_giorno": info["ultimo_giorno_incluso"]}, "parita ok" if ok else "parita NON ok",
                   note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[parita] {'OK' if ok else 'NON COINCIDE'} max " + ", ".join(f"{k}:{v['differenza_massima']:.1e}" for k, v in par["confronti"].items())[:600])
    if not ok:
        log("PARITA NON COINCIDE: mi fermo")
        return 1
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


# ------------------------------------------------------------------ tabelle
def capitale(sr: pd.Series, da_giorno: int, cap0: str) -> Decimal:
    x = Decimal(cap0)
    for r in sr[sr.index >= da_giorno].to_numpy():
        x *= Decimal(1) + Decimal(float(r))
    return x


def euro(x: Decimal) -> str:
    q = x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    s = f"{q:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def tabelle() -> int:
    from research.programma6 import seconda as sc
    info = json.loads((RIS / "info_e_parita.json").read_text())
    # regole 3cb55367: la parita' vale per F5; per G1 il riferimento e' la serie nuova, con le differenze dalla 158 scritte accanto
    cf = info["parita"]["confronti"]
    if not all(v["differenza_massima"] < 1e-12 for k, v in cf.items() if k.startswith("F5")):
        print("parita F5 non coincide: nessuna tabella")
        return 1
    eventi = json.loads((RIS / "stop_eventi.json").read_text())
    serie = {}
    for fam, nomi in (("G1", ["G1", "A", "B"]), ("F5", ["F5", "A", "B"])):
        for nome in nomi:
            for tipo in ("con", "senza"):
                serie[(fam, nome, tipo)] = pd.read_csv(RIS / f"settimane_{fam}_{nome}_{tipo}_stop.csv.gz", index_col=0)["netto"]
    mp = {"G1": ["G1", "A", "B"], "F5": ["F5", "A", "B"]}
    leva = {"G1": "200%", "F5": "200%", "A": "300%", "B": "400%"}
    partenze = [("4 gennaio 2021", sc.giorno(2021, 1, 4)), ("3 gennaio 2022", sc.giorno(2022, 1, 3))]
    righe_csv = []
    tab = {}
    for cap0 in ("1000", "10000"):
        for fam in ("G1", "F5"):
            for nome in mp[fam]:
                for tipo in ("con", "senza"):
                    for lab, g0 in partenze:
                        v = capitale(serie[(fam, nome, tipo)], g0, cap0)
                        tab[(cap0, fam, nome, tipo, lab)] = v
                        righe_csv.append({"strategia": fam, "esposizione": leva[nome], "stop": tipo, "capitale_iniziale": cap0, "partenza": lab,
                                          "capitale_finale": str(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))})
    pd.DataFrame(righe_csv).to_csv(RIS / "capitale_finale.csv", index=False)
    fine = info["ultimo_giorno_incluso"]
    # anno per anno, partendo da 1.000
    ann_righe = []
    for fam in ("G1", "F5"):
        for nome in mp[fam]:
            for tipo in ("con", "senza"):
                for lab, g0 in partenze:
                    sr = serie[(fam, nome, tipo)]
                    sr = sr[sr.index >= g0]
                    anni = pd.to_datetime(sr.index.to_numpy() * 86400, unit="s").year
                    x = Decimal("1000")
                    for a in sorted(set(anni)):
                        prima = x
                        for r in sr[anni == a].to_numpy():
                            x *= Decimal(1) + Decimal(float(r))
                        ann_righe.append({"strategia": fam, "esposizione": leva[nome], "stop": tipo, "partenza": lab, "anno": int(a),
                                          "capitale_fine_anno": str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
                                          "guadagno_nell_anno": str((x - prima).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))})
    pd.DataFrame(ann_righe).to_csv(RIS / "anno_per_anno_da_1000.csv", index=False)
    # confronto con paper e demo (ricerca a 200%, con stop, stesso intervallo piu' vicino)
    fin = sc.giorno(*[int(p) for p in fine.split("-")]) + 1          # primo giorno dopo la fine
    def rend(fam, d0):
        sr = serie[(fam, fam, "con")]
        sr = sr[(sr.index >= d0)]
        return float(np.prod(1 + sr.to_numpy()) - 1)
    # G1 e' giornaliero: il rendimento dal 24 ottobre e dal 9 novembre si legge dai capitali giornalieri
    gg = pd.read_csv(RIS / "giorni_G1_G1.csv.gz")
    cg = pd.Series(gg["capitale_inizio_giorno_con_stop"].to_numpy(), index=gg["giorno"].to_numpy())
    # capitale a fine = capitale inizio giorno dopo l'ultimo: lo ricostruiamo dalle settimanali con stop (fine = domenica sera)
    cap_tot = float(np.prod(1 + serie[("G1", "G1", "con")].to_numpy()))
    cg_fine = pd.concat([cg, pd.Series([cap_tot], index=[fin])])
    conf = []
    for etichetta, fam, d0, reale, inizio_reale, fine_reale in (
            ("paper G1 del bot", "G1", sc.giorno(2026, 10, 24), (10000.0, 11252.44), "24 ottobre 2026", "5 dicembre 2026"),
            ("G1 sul demo (conto ridotto a 1.000)", "G1", sc.giorno(2026, 11, 9), (1000.0, 1074.80), "9 novembre 2026", "5 dicembre 2026"),
            ("paper F5 del bot", "F5", sc.giorno(2026, 10, 26), (10000.0, 11940.93), "26 ottobre 2026", "5 dicembre 2026")):
        if fam == "G1":
            rr = float(cg_fine.loc[fin] / cg_fine.loc[d0] - 1)
        else:
            rr = rend("F5", d0)
        vero = reale[1] / reale[0] - 1
        conf.append({"nome": etichetta, "reale": vero, "ricerca": rr, "diff": vero - rr, "inizio": inizio_reale, "fine_reale": fine_reale,
                     "inizio_ricerca": sc.data(d0), "fine_ricerca": fine})
    (RIS / "confronto_paper_demo.json").write_text(json.dumps(conf, indent=1))
    # ---- testo
    L = []
    pa = info["parita"]
    L += ["# Il capitale finale di G1 e di F5, al centesimo, dal passato fino a oggi", "",
          f"Dati della ricerca fino al **{fine}** (domenica sera, ora 24 UTC). I dati pubblicati arrivano al {info['ultimo_giorno_del_pannello']}, ma i giorni dopo "
          f"l'ultima settimana intera non hanno ancora la lista delle 100 monete del lunedì, quindi G1 e F5 finiscono tutte e due il {fine}. "
          f"L'ultimo lunedì conteggiato è il {info['ultimo_lunedi_settimane_complete']}.", "",
          "Come leggere: «con lo stop» è il conto vero con la protezione (si chiude tutto a -35% dal massimo e si riparte dal primo lunedì almeno 3 giorni dopo); "
          "«senza stop» è la stessa strategia lasciata correre. Commissioni, scarto di prezzo e funding sono quelli in vigore. 200% = esposizione "
          "lorda doppia del conto, 300% e 400% = una volta e mezzo e due volte quella.", ""]
    nomi_l = {"G1": "G1 (decisa ogni giorno)", "F5": "F5 (decisa ogni settimana)"}
    for cap0 in ("1000", "10000"):
        L += [f"## Partendo da {euro(Decimal(cap0))} (in USDT)", ""]
        for fam in ("G1", "F5"):
            L += [f"### {nomi_l[fam]}", "", "| Esposizione | Partenza | Con lo stop | Senza stop |", "|---|---|---:|---:|"]
            for nome in mp[fam]:
                for lab, g0 in partenze:
                    L.append(f"| {leva[nome]} | {lab} | {euro(tab[(cap0, fam, nome, 'con', lab)])} | {euro(tab[(cap0, fam, nome, 'senza', lab)])} |")
            L.append("")
    L += ["## Anno per anno, partendo da 1.000,00 (con lo stop; accanto senza)", "",
          "Il guadagno di ogni anno e il conto a fine anno (gli anni contano per il lunedì di inizio settimana; il 2026 arriva al " + fine + "). Tutte le righe, anche senza stop, sono in `anno_per_anno_da_1000.csv`.", ""]
    ar = pd.DataFrame(ann_righe)
    for fam in ("G1", "F5"):
        for nome in mp[fam]:
            for lab, _ in partenze:
                c = ar[(ar.strategia == fam) & (ar.esposizione == leva[nome]) & (ar.partenza == lab)]
                parti = []
                for a in sorted(c.anno.unique()):
                    cc = c[(c.anno == a) & (c.stop == "con")].iloc[0]
                    ss = c[(c.anno == a) & (c.stop == "senza")].iloc[0]
                    parti.append(f"{a}: {euro(Decimal(cc.guadagno_nell_anno))} (senza stop {euro(Decimal(ss.guadagno_nell_anno))})")
                L.append(f"- {fam} {leva[nome]}, da {lab}: " + "; ".join(parti))
    L.append("")
    L += ["## Gli stop scattati (conto con lo stop)", "",
          "Valori in multipli del capitale di partenza del 4 gennaio 2021 (1,0 = 1.000,00 USDT messi il 4 gennaio 2021); prima = conto a inizio giorno (G1) o a inizio settimana (F5), dopo = conto dopo la chiusura.", ""]
    for chiave, ev in eventi.items():
        fam, nome = chiave.split("_")
        l = leva["G1" if nome == "G1" else ("F5" if nome == "F5" else nome)]
        if not ev:
            L.append(f"- {fam} {l}: nessuno stop.")
            continue
        for e in ev:
            d = e.get("giorno", e.get("data"))
            pr_ = e.get("conto_inizio_giorno", e.get("conto_inizio_settimana"))
            dopo = e.get("valore_conto_dopo", e.get("conto_dopo"))
            L.append(f"- {fam} {l}: {d} ora {e['ora']}, prima {pr_:.4f}, dopo {dopo:.4f}, ripartenza {e['riparte']}")
    L.append("")
    L += ["## Il confronto con il paper e con il demo", "",
          "Il paper e il demo sono accanto, non dentro il conto della ricerca. Lettura della macchina del 5 dicembre 2026 (03:50-04:22 UTC); la ricerca arriva al "
          f"{fine}, quindi gli intervalli non sono identici: la macchina ha 6 giorni in più. Ricerca a 200%, con lo stop, dallo stesso giorno di partenza (inizio giornata).", "",
          "| Che cosa | Misurato | Ricerca a 200% | Differenza | Intervallo misurato | Intervallo ricerca |", "|---|---:|---:|---:|---|---|"]
    for c in conf:
        L.append(f"| {c['nome']} | {c['reale']*100:+.2f}% | {c['ricerca']*100:+.2f}% | {c['diff']*100:+.2f} punti | dal {c['inizio']} al {c['fine_reale']} | dal {c['inizio_ricerca']} al {c['fine_ricerca']} |")
    L += ["", "Per 300% e 400% sul paper e sul demo: non misurato (non esistono serie vere).", "",
          "## La parità con le prove già fatte", ""]
    for k, v in pa["confronti"].items():
        L.append(f"- {k}: {v['settimane_confrontate']}/{v['settimane_committate']} settimane (fino al lunedì {v['ultimo_lunedi_confrontato']}), differenza massima {v['differenza_massima']:.2e}.")
    L += ["", "Esito: F5 coincide con i file già committati (entro 1e-12 per settimana). G1 no: la serie della prova 158 (15 novembre) è anteriore alle correzioni "
          "del 27 novembre; per decisione della sessione principale (3cb55367) vale la serie nuova, rifatta con lo stesso codice sui dati di oggi.", "",
          "### G1: serie nuova contro la prova 158 (fino al 4 ottobre 2026, 1.000,00 dal 4 gennaio 2021, con lo stop)", "",
          "| Esposizione | Settimane diverse (su 300) | La prima | Differenza più grande (settimana) | Capitale al 4 ottobre, serie nuova | Capitale al 4 ottobre, prova 158 |", "|---|---:|---|---:|---:|---:|"]
    for nome in ("G1", "A", "B"):
        rif = pd.read_csv(RIS_G1 / {"G1": "settimane_G1.csv.gz", "A": "settimane_A.csv.gz", "B": "settimane_B.csv.gz"}[nome], index_col=0)["netto"]
        mio = serie[("G1", nome, "con")]
        mio = mio[mio.index.isin(rif.index)]
        dif = (rif - mio).abs()
        dd = dif[dif > 1e-12]
        imax = int(dif.idxmax())
        g0 = sc.giorno(2021, 1, 4)
        L.append(f"| {leva[nome]} | {len(dd)} | {sc.data(int(dd.index[0])) if len(dd) else '-'} | {dif.max():.4f} ({sc.data(imax)}) | "
                 f"{euro(capitale(mio, g0, '1000'))} | {euro(capitale(rif, g0, '1000'))} |")
    L += ["", "Per F5, con lo stesso confronto, le differenze sono zero (9,8e-17 al massimo).", "",
          "## Avvertenze", "",
          "- La ricerca non conta l'effetto dei nostri ordini sul prezzo con conti molto grandi: a 10.000 e soprattutto più in alto le monete piccole si muoverebbero con i nostri ordini e il risultato vero sarebbe più basso.",
          "- È il passato: non dice che il futuro andrà così. Non è un giudizio sulla strategia.",
          f"- Giorni con funding stimato (non vero) nel pannello: {info.get('numero_giorni_con_funding_stimato', 'n.d.')} (dettagli in `info_e_parita.json`)."]
    (RIS / "PER_IL_PROPRIETARIO.md").write_text("\n".join(L) + "\n")
    print("scritto PER_IL_PROPRIETARIO.md")
    return 0


if __name__ == "__main__":
    sys.exit({"calcola": calcola, "tabelle": tabelle}[sys.argv[1]]())
