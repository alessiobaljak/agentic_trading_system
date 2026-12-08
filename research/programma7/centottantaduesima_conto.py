"""Prova 182, seconda parte: scelta mese per mese, conto di A, B e del controllo C, esame, rapporto. Vedi centottantaduesima.py."""
from __future__ import annotations

import json
import time
from collections import Counter

import numpy as np
import pandas as pd

from research.programma7 import centottantaduesima as p

RIS, DATA, ID, SEME = p.RIS, p.DATA, p.ID, p.SEME
NC, ND, G0 = p.NC, p.ND, p.G0


def carica() -> dict:
    z = np.load(DATA / "cache.npz")
    d = {k: z[k] for k in z.files}
    d["simboli"] = json.loads((DATA / "simboli.json").read_text())["simboli"]
    return d


def idonee(D: dict, w_mesi: int) -> np.ndarray:
    """[mesi, monete]: nell'universo del mese, con candele per tutta la finestra (dalla prima ora alla finestra) e ancora dopo l'inizio del mese."""
    mesi = p.mesi_operabili()
    E = np.zeros(D["U"].shape, bool)
    for i, (a, m) in enumerate(mesi):
        y, mm = a, m - w_mesi
        while mm < 1:
            mm += 12
            y -= 1
        w0 = p.sc.giorno(y, mm, 1) - G0
        m0 = p.sc.giorno(a, m, 1) - G0
        E[i] = D["U"][i] & D["ok"] & (D["f"] <= w0 * 24) & (D["l"] >= m0 * 24 + 1) & (w0 >= 0)
    return E


def scelte(D: dict, w: int, E: np.ndarray, i0: int):
    """choice [mesi, monete]: la combinazione col punteggio piu' alto (a pari punteggio la prima del catalogo), -1 se ferma."""
    nm = E.shape[0]
    ch = -np.ones((nm, E.shape[1]), np.int16)
    pt = np.full((nm, E.shape[1]), np.nan)
    for i in range(i0, nm):
        s = np.nan_to_num(D["punteggi"][:, w, i, :].astype(np.float64), nan=-1.0)       # [monete, combinazioni]
        b = s.argmax(axis=1)
        v = s[np.arange(len(b)), b]
        buoni = E[i] & (v > 0)
        ch[i, buoni] = b[buoni]
        pt[i, buoni] = v[buoni]
    return ch, pt


def a_caso(E: np.ndarray, i0: int, seme: int) -> np.ndarray:
    rng = np.random.default_rng(seme)
    ch = -np.ones(E.shape, np.int16)
    for i in range(i0, E.shape[0]):
        j = np.flatnonzero(E[i])                                   # in ordine di colonna
        ch[i, j] = rng.integers(0, NC, len(j))
    return ch


def opera(D: dict, ch: np.ndarray, i0: int) -> pd.DataFrame:
    """Conto giorno per giorno (letture 2-4): nominale 1/30 del capitale di inizio giorno, ribilanciamento alle 00:00 sui giorni."""
    mesi = p.mesi_operabili()
    net, gl, gs, fd, pf, pl, k = D["net"], D["gl"], D["gs"], D["fd"], D["pf"], D["pl"], D["k"]
    Nc = net.shape[0]
    day0 = p.sc.giorno(*mesi[i0], 1) - G0
    R = np.zeros(ND); LO = np.zeros(ND); SH = np.zeros(ND); FU = np.zeros(ND); SP = np.zeros(ND); NM = np.zeros(ND)
    prevc = -np.ones(Nc, int)
    rprev = 0.0
    for i in range(i0, len(mesi)):
        a, m = mesi[i]
        m0 = p.sc.giorno(a, m, 1) - G0
        m1 = (p.sc.giorno(a + (m == 12), 1 if m == 12 else m + 1, 1)) - G0
        n = m1 - m0
        c = ch[i].astype(int)
        op = np.flatnonzero(c >= 0)
        old = np.zeros(Nc)
        pp = np.flatnonzero(prevc >= 0)
        old[pp] = pl[pp, prevc[pp], m0]
        NU = np.zeros((Nc, n)); GL = np.zeros((Nc, n)); GS = np.zeros((Nc, n)); FD = np.zeros((Nc, n))
        E = np.zeros((Nc, n)); B = np.zeros((Nc, n))
        if len(op):
            cc = c[op]
            NU[op] = net[op, cc, m0:m1]
            GL[op] = gl[op, cc, m0:m1]
            GS[op] = gs[op, cc, m0:m1]
            FD[op] = fd[op, cc, m0:m1]
            nuova = pf[op, cc, m0].astype(float)
            propria = pl[op, cc, m0].astype(float)
            NU[op, 0] += (np.abs(nuova - propria) - np.abs(nuova - old[op])) * k[op]       # il cambio alla mezzanotte del mese e' dalla posizione vecchia
            E[op, 1:] = pl[op, cc, m0 + 1:m1]
            B[op] = pf[op, cc, m0:m1]
        fuori = np.setdiff1d(np.arange(Nc), op)
        NU[fuori, 0] -= np.abs(old[fuori]) * k[fuori]                                       # esce dalla moneta: paga la chiusura
        E[:, 0] = old
        persiste = (E == B) & (B != 0)
        pc = (persiste * k[:, None]).sum(axis=0) * p.PESO
        for dd in range(n):
            capc = abs(rprev) * pc[dd]
            d = m0 + dd
            R[d] = NU[:, dd].sum() * p.PESO - capc
            LO[d] = GL[:, dd].sum() * p.PESO
            SH[d] = GS[:, dd].sum() * p.PESO
            FU[d] = FD[:, dd].sum() * p.PESO
            SP[d] = (GL[:, dd] + GS[:, dd] - NU[:, dd]).sum() * p.PESO + capc
            NM[d] = float(((B[:, dd] != 0)).sum())
            rprev = R[d]
        prevc = np.where(c >= 0, c, -1)
    g = np.arange(ND)
    keep = g >= day0
    df = pd.DataFrame({"R": R, "long": LO, "short": SH, "funding": FU, "spese": SP, "monete": NM}, index=g + G0)[keep]
    return df


def settimane(df: pd.DataFrame) -> pd.DataFrame:
    idx = df.index.to_numpy()
    lun = ((idx + 3) // 7) * 7 - 3
    g = df.assign(lun=lun, lr=np.log1p(df["R"]))
    out = g.groupby("lun").agg(netto=("lr", lambda x: float(np.expm1(x.sum()))), long=("long", "sum"), short=("short", "sum"),
                              funding=("funding", "sum"), spese=("spese", "sum"), monete=("monete", "mean"), giorni=("R", "size"))
    out = out[out["giorni"] == 7].drop(columns="giorni")
    return out


def lordo_annuo(x) -> float:
    x = np.asarray(x, float)
    return float(np.prod(1 + x) ** (52 / len(x)) - 1)


def comp_anni(x: pd.Series) -> dict:
    anno = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))}


def sharpe_sett(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(52))


def regr(y, x) -> dict:
    b = np.polyfit(x, y, 1)
    res = y - (b[0] * x + b[1])
    sd = res.std(ddof=2)
    return {"beta": float(b[0]), "intercetta_sett": float(b[1]), "t_intercetta": float(b[1] / (sd / np.sqrt(len(y)))), "sharpe_dopo": float(b[1] / sd * np.sqrt(52))}


def main() -> int:
    from scipy import stats
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove
    RIS.mkdir(exist_ok=True)
    t0, cm = time.time(), p.commit()
    import os
    if os.environ.get("SENZA_REGISTRO"):
        prove.registra = lambda *a, **k: {}
    log = lambda s: print(s, flush=True)
    D = carica()
    mesi = p.mesi_operabili()
    EA, EB = idonee(D, 12), idonee(D, 6)
    conta = EA.sum(axis=1)
    i0 = int(np.flatnonzero(conta >= p.MIN_MONETE_PRIMO)[0])
    log(f"primo mese operato {mesi[i0]} (monete idonee A {int(conta[i0])}); ultimo {mesi[-1]}; monete con candele {int(D['ok'].sum())}/{len(D['ok'])}")
    parA = {"finestra_mesi": 12, "combinazioni_per_moneta": NC, "monete": p.N_MONETE, "primo_mese": "%d-%02d" % mesi[i0], "ultimo_mese": "%d-%02d" % mesi[-1],
            "costi": "mercato 0,05% + scarto", "peso": "1/30"}
    parB = {**parA, "finestra_mesi": 6}
    ris = {}
    for nome, w, E, par in (("A", 0, EA, parA), ("B", 1, EB, parB)):
        try:
            ch, pt = scelte(D, w, E, i0)
            df = opera(D, ch, i0)
            ws = settimane(df)
            ris[nome] = {"ch": ch, "pt": pt, "df": df, "ws": ws, "E": E}
            ws.to_csv(RIS / f"settimane_{nome}.csv.gz")
            log(f"[{nome}] {time.time() - t0:.0f}s settimane {len(ws)} sharpe {sharpe_sett(ws['netto']):.2f} annuo {100 * lordo_annuo(ws['netto']):+.1f}%")
        except Exception as ex:  # noqa: BLE001
            prove.registra(ID, nome, par, "giorno", 0, {"errore": repr(ex)}, "ERRORE", note="variante interrotta da un errore", seme=SEME, commit=cm)
            raise
    # scelte mese per mese
    for nome in ("A", "B"):
        r = ris[nome]
        righe = []
        for i in range(i0, len(mesi)):
            for j in np.flatnonzero(r["E"][i] | (r["ch"][i] >= 0)):
                c = int(r["ch"][i, j])
                righe.append({"mese": "%d-%02d" % mesi[i], "simbolo": D["simboli"][j], "combinazione": c, "nome": p.nome_combo(c) if c >= 0 else "ferma",
                              "punteggio_sharpe_giorno": None if c < 0 else float(r["pt"][i, j])})
        pd.DataFrame(righe).to_csv(RIS / f"scelte_{nome}.csv.gz", index=False)
    # controllo C (per A e per B, con le stesse monete idonee di ciascuna)
    C = {}
    for nome, E in (("A", EA), ("B", EB)):
        serie, misure_c, dfs = [], [], []
        for n in range(1, p.N_ESTRAZIONI + 1):
            idv = f"C_{nome}_estrazione_{n:02d}"
            par = {"idonee": f"come {nome}", "finestra_non_usata": True, "combinazioni_per_moneta": NC, "seme_estrazione": SEME + n, "peso": "1/30"}
            try:
                ch = a_caso(E, i0, SEME + n)
                df = opera(D, ch, i0)
                ws = settimane(df)
                x = ws["netto"]
                m = {**te.numeri_settimana(x), "annuo": lordo_annuo(x), "per_anno": comp_anni(x)}
                serie.append(x); misure_c.append(m); dfs.append(ws)
                prove.registra(ID, idv, par, "giorno", len(ws), {"annuo": m["annuo"], "sharpe": m["sharpe"], "discesa_max": m["discesa_max"], "per_anno": m["per_anno"]},
                               "CONTROLLO", note="combinazione a caso ogni mese e moneta (non e' una famiglia)", seme=SEME + n, commit=cm)
            except Exception as ex:  # noqa: BLE001
                prove.registra(ID, idv, par, "giorno", 0, {"errore": repr(ex)}, "ERRORE", note="estrazione interrotta da un errore", seme=SEME + n, commit=cm)
                log(f"[{idv}] ERRORE {ex!r}")
        media = pd.concat(serie, axis=1).mean(axis=1)
        pd.DataFrame({"netto": media}).to_csv(RIS / f"settimane_C_{nome}_media.csv.gz")
        C[nome] = {"serie": serie, "misure": misure_c, "media_serie": media, "dfs": dfs}
        log(f"[C_{nome}] {time.time() - t0:.0f}s annuo medio {100 * np.mean([m['annuo'] for m in misure_c]):+.1f}%")
    # esame in vigore
    nuove, cand = {}, {}
    for nome in ("A", "B"):
        x = ris[nome]["ws"]["netto"]
        nuove[f"182 {nome}"] = x
        cand[f"182 {nome}"] = {**te.numeri_settimana(x), "annuo": lordo_annuo(x), "per_anno": comp_anni(x)}
    ex = ast.esame(nuove, cand)
    # confronti con G1 e F5
    CAPF = p.QUI / "risultati_capitale_finale"
    g = pd.read_csv(CAPF / "giorni_G1_G1.csv.gz").set_index("giorno")["capitale_inizio_giorno_senza_stop"]
    f5 = pd.read_csv(p.QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    out = {"commit": cm, "primo_mese": "%d-%02d" % mesi[i0], "ultimo_mese": "%d-%02d" % mesi[-1], "combinazioni": NC, "monete_con_candele": int(D["ok"].sum()),
           "monete_nell_universo": len(D["ok"])}
    for nome in ("A", "B"):
        ws, ch, pt, E = ris[nome]["ws"], ris[nome]["ch"], ris[nome]["pt"], ris[nome]["E"]
        a = ws["netto"]
        g1 = pd.Series({int(m): float(g.get(m + 7) / g.get(m) - 1) for m in a.index if (m in g.index and (m + 7) in g.index)})
        c = a.index.intersection(g1.index)
        xa, xg = a.loc[c].to_numpy(), g1.loc[c].to_numpy()
        cf = a.index.intersection(f5.index)
        d_g1, d_f5 = regr(xa, xg), regr(a.loc[cf].to_numpy(), f5.loc[cf].to_numpy())
        mix = 0.5 * xa + 0.5 * xg
        # per meta' periodo
        anno = pd.to_datetime(a.index.to_numpy() * 86400, unit="s").year
        meta = {}
        for nm_, mk in (("2021-2023", anno <= 2023), ("2024-2026", anno >= 2024)):
            meta[nm_] = {"settimane": int(mk.sum()), "annuo": lordo_annuo(a[mk]), "sharpe": sharpe_sett(a[mk]),
                         "C_annuo_medio": float(np.mean([lordo_annuo(s[(pd.to_datetime(s.index.to_numpy() * 86400, unit='s').year <= 2023) == (nm_ == '2021-2023')]) for s in C[nome]["serie"]]))}
        annoC = float(np.mean([m["annuo"] for m in C[nome]["misure"]]))
        placebo = {"annuo_variante": lordo_annuo(a), "annuo_C_media_delle_20": annoC, "variante_meno_C": lordo_annuo(a) - annoC, "meta_variante": 0.5 * lordo_annuo(a),
                   "supera": bool(lordo_annuo(a) > 0 and lordo_annuo(a) - annoC >= 0.5 * lordo_annuo(a)),
                   "sharpe_C_min_mediana_max": [float(f([m["sharpe"] for m in C[nome]["misure"]])) for f in (min, np.median, max)],
                   "variante_sopra_quante_su_20": int(sum(sharpe_sett(a) > m["sharpe"] for m in C[nome]["misure"]))}
        # statistiche delle scelte
        ops = [(i, j) for i in range(i0, len(mesi)) for j in np.flatnonzero(E[i])]
        fermi = sum(1 for i, j in ops if ch[i, j] < 0)
        scelte_c = [int(ch[i, j]) for i, j in ops if ch[i, j] >= 0]
        cambi_mon = Counter(); n_cambi = 0; n_conf = 0
        for j in range(ch.shape[1]):
            prec = None
            for i in range(i0, len(mesi)):
                if not E[i, j]:
                    prec = None
                    continue
                if prec is not None:
                    n_conf += 1
                    if ch[i, j] != prec:
                        n_cambi += 1; cambi_mon[D["simboli"][j]] += 1
                prec = int(ch[i, j])
        riemp = int(sum(1 for i, j in ops if ch[i, j] >= 0 and D["riempite"][j, p.sc.giorno(*mesi[i], 1) - G0:p.sc.giorno(mesi[i][0] + (mesi[i][1] == 12), 1 if mesi[i][1] == 12 else mesi[i][1] + 1, 1) - G0].sum() > 0))
        st = {"mesi_moneta_idonei": len(ops), "mesi_moneta_fermi": fermi, "mesi_moneta_operati": len(ops) - fermi,
              "confronti_mese_su_mese": n_conf, "cambi_di_combinazione": n_cambi, "cambi_per_moneta_top5": cambi_mon.most_common(5),
              "per_intervallo": dict(Counter(f"{p.intervallo_combo(c)}h" if p.intervallo_combo(c) < 24 else "1g" for c in scelte_c)),
              "per_famiglia": dict(Counter(p.famiglia_combo(c) for c in scelte_c)),
              "solo_lunga": int(sum(1 for c in scelte_c if c % (2 * p.NB) >= p.NB)),
              "top10": [(p.nome_combo(c), n) for c, n in Counter(scelte_c).most_common(10)],
              "mesi_moneta_operati_con_ore_riempite": riemp,
              "monete_medie_in_posizione_giorno": float(ris[nome]["df"]["monete"].mean())}
        lato = {"lungo_annuo_semplice": float(ws["long"].mean() * 52), "corto_annuo_semplice": float(ws["short"].mean() * 52),
                "funding_annuo": float(ws["funding"].mean() * 52), "spese_annue": float(ws["spese"].mean() * 52)}
        k = f"182 {nome}"
        out[nome] = {"misure": cand[k], "esame_in_vigore": ex["candidate"][k]["in_vigore"], "non_ufficiali": ex["candidate"][k]["non_ufficiali"],
                     "gruppo": ex["candidate"][k]["gruppo"], "placebo_C": placebo, "meta": meta, "correlazione_G1": float(np.corrcoef(xa, xg)[0, 1]), "n_comuni_G1": int(len(c)),
                     "dopo_G1": d_g1, "dopo_F5": d_f5,
                     "miscela_G1": {"sharpe_G1": sharpe_sett(xg), "sharpe_miscela": sharpe_sett(mix), "sharpe_variante": sharpe_sett(xa),
                                    "annuo_G1": lordo_annuo(xg), "annuo_miscela": lordo_annuo(mix)},
                     "scelte": st, "lati_e_costi": lato, "per_anno": comp_anni(a),
                     "C": {"annuo_medio": annoC, "sharpe_media_serie": sharpe_sett(C[nome]["media_serie"]), "per_anno_medio": {
                         y: float(np.mean([m["per_anno"].get(y, np.nan) for m in C[nome]["misure"]])) for y in cand[k]["per_anno"]},
                         "discesa_max_media": float(np.mean([m["discesa_max"] for m in C[nome]["misure"]]))}}
    out["mazzo"] = {kk: ex["in_vigore"][kk] for kk in ("famiglie", "in_v", "deviazione_v") if kk in ex["in_vigore"]}
    n_u = int(D["U"][i0:].sum()); n_senza = int((D["U"][i0:] & ~D["ok"][None, :]).sum())
    out["universo"] = {"mesi_moneta_nell_universo": n_u, "senza_nessuna_candela": n_senza, "idonei_A": int(EA[i0:].sum()), "idonei_B": int(EB[i0:].sum()),
                       "monete_senza_candele": [D["simboli"][j] for j in np.flatnonzero(~D["ok"])]}
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if isinstance(o, np.generic) else str(o)))
    # registro delle varianti A e B
    for nome in ("A", "B"):
        o = out[nome]
        e = o["esame_in_vigore"]
        prove.registra(ID, nome, parA if nome == "A" else parB, "giorno", len(ris[nome]["ws"]),
                       {"annuo": o["misure"]["annuo"], "sharpe": o["misure"]["sharpe"], "discesa_max": o["misure"]["discesa_max"], "t": e["t"], "probabilita": e["probabilita"],
                        "per_anno": o["misure"]["per_anno"], "ogni_anno_positivo": e["ogni_anno_positivo"], "corr_G1": o["correlazione_G1"],
                        "sharpe_dopo_G1": o["dopo_G1"]["sharpe_dopo"], "sharpe_dopo_F5": o["dopo_F5"]["sharpe_dopo"], "spese_annue": o["lati_e_costi"]["spese_annue"],
                        "C_annuo_medio": o["placebo_C"]["annuo_C_media_delle_20"], "supera_C": o["placebo_C"]["supera"]},
                       e["esito"], note="costi del motore ufficiale, a mercato; 84 combinazioni (lettura 10)", seme=SEME, commit=cm)
        prove.registra(ID, f"C_{nome}_media", {"estrazioni": p.N_ESTRAZIONI, "seme_base": SEME}, "giorno", len(C[nome]["media_serie"]),
                       {"annuo_medio_estrazioni": o["C"]["annuo_medio"], "sharpe_media_serie": o["C"]["sharpe_media_serie"], "supera": o["placebo_C"]["supera"]},
                       "CONTROLLO", note=f"riassunto delle 20 estrazioni a caso per {nome}", seme=SEME, commit=cm)
    for nome in ("A", "B"):
        o = out[nome]; e = o["esame_in_vigore"]
        log(f"{nome}: {e['esito']} | t {e['t']:.2f} prob {e['probabilita']:.2f} | annuo {100 * o['misure']['annuo']:+.1f}% sharpe {o['misure']['sharpe']:.2f} dd {100 * o['misure']['discesa_max']:.0f}% "
            f"| C {100 * o['C']['annuo_medio']:+.1f}% supera {o['placebo_C']['supera']} | anni {({k: round(100 * v, 1) for k, v in o['per_anno'].items()})}")
    log(f"[fatto] {time.time() - t0:.0f}s")
    return 0
