"""Parti pesanti di `prova331_apertura_2026-12-30.py` (parita, secco, taglio, base, ore). Solo sviluppo 2021-2024; `ore` legge solo le date delle candele."""
import json, sys, tempfile, time
from pathlib import Path
import numpy as np, pandas as pd
from research.programma6 import seconda as sc
from research.programma7 import trecentotrentunesima as t, trecentoventinovesima as d329, trecentotrentesima as d330, duecentocinquantasettesima as d257
from research.src import vault
P7 = Path(t.__file__).resolve().parent
S = Path(tempfile.gettempdir())


def V():
    from research.programma7 import trecentotrentunesima_vault as v
    v.prove.registra = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("l'audit non registra"))
    return v


def parita():
    costanti = {"Q": t.Q, "LEVA": t.LEVA, "PASSO": t.PASSO, "VARIANTI": d330.VARIANTI, "TAGLIA": d330.TAGLIA, "TETTO": d330.TETTO, "MIN_BTC": d330.MIN_BTC,
                "PER_MONETA": d329.PER_MONETA, "MM": d257.MM, "STOP": d257.SOGLIA_STOP}
    # 1) la 331 con i suoi moduli intatti
    ds, dm = d330.Dati(), d329.Dati()
    so = t.media([t.sorelle_giorni(ds, d330.scegli(ds, H)[0]) for H in d330.VARIANTI.values()])
    ma = t.media([t.marea_giorni(dm, t.gambe_salvate(dm, v)) for v in "ABC"])
    salv = pd.read_csv(P7 / "risultati_trecentotrentunesima" / "giorni_C.csv.gz")
    basi = {"F5": d257.RIS / "base_F5.csv.gz", "F5T": d329.P289 / "confronto_T1s_F5.csv.gz"}
    b = {n: pd.read_csv(f)["rendimento"].to_numpy(float) for n, f in basi.items()}
    out = {"costanti": costanti, "originale_contro_salvata": {n: float(np.abs(t.insieme(b[n], [so, ma]) - salv[n].to_numpy()).max()) for n in b}}
    # 2) il programma nuovo
    v = V()
    dopo = {"Q": t.Q, "LEVA": t.LEVA, "PASSO": t.PASSO, "VARIANTI": d330.VARIANTI, "TAGLIA": d330.TAGLIA, "TETTO": d330.TETTO, "MIN_BTC": d330.MIN_BTC,
            "PER_MONETA": d329.PER_MONETA, "MM": d257.MM, "STOP": d257.SOGLIA_STOP}
    out["costanti_uguali_dopo_import"] = dopo == costanti
    with tempfile.TemporaryDirectory() as tmp:
        ris, serie = v.conto(vault.pannello_sviluppo(), v.LUN_SVILUPPO, vault.ore_sviluppo, Path(tmp), 2, v.SENZA_ORE_MASSIMO)
    out["programma_contro_salvata"] = {n: float(np.abs(t.insieme(b[n], serie["cs"]) - salv[n].to_numpy()).max()) for n in b}
    for k in ("c", "u", "lordo", "spese", "funding"):
        out[f"compagne_{k}"] = [float(np.abs(serie["cs"][0][k] - so[k]).max()), float(np.abs(serie["cs"][1][k] - ma[k]).max())]
    out["F5"] = ris["F5"]; out["stop_conto"] = {k: ris["stop_sul_conto_intero"][k] for k in ("stop", "stop_base_sola", "controllo_base_sola_scarto_massimo")}
    # criterio rifatto a mano, con pandas e senza le funzioni della prova
    m, bb = serie["F5"]["settimane_versione"], serie["F5"]["settimane_base"]
    gm, gb = pd.Series(serie["F5"]["giorni_versione"]).to_numpy().reshape(-1, 7), serie["F5"]["giorni_base"].reshape(-1, 7)
    M, B = np.prod(1 + gm, axis=1) - 1, np.prod(1 + gb, axis=1) - 1
    out["settimane_scarto"] = float(max(np.abs(M - m.to_numpy()).max(), np.abs(B - bb.to_numpy()).max()))
    out["criterio_a_mano"] = mano(vault.pannello_sviluppo(), v.LUN_SVILUPPO, M, B, sum(t.Q * t.LEVA * x["c"] for x in serie["cs"]).reshape(-1, 7))
    return out


def mano(pan, lun, M, B, gc):
    G = np.prod(1 + gc, axis=1) - 1
    jb = pan["simboli"].index("BTCUSDT"); O = pan["open"][:, jb]; F = np.nan_to_num(pan["funding"][:, jb]); i = np.asarray(lun) - pan["t0"]
    q = np.array([O[x + 7] / O[x] - 1 - sum(F[x + j] * O[x + j] / O[x] for j in range(7)) for x in i])
    q[0] -= 0.0007 if False else 0.0006; q[-1] -= 0.0006
    r = 0.8 * B + 0.2 * q
    comp = lambda x: float(np.prod(1 + x) - 1); sh = lambda x: float(x.mean() / x.std(ddof=1) * 52 ** .5)
    def dd(x):
        e = np.r_[1, np.cumprod(1 + x)]; return float((e / np.maximum.accumulate(e) - 1).min())
    k = int(np.argmax(M - B)); z = np.arange(len(M)) != k; male = B < -0.05
    n = len(M)
    return {"annuo": [(1 + comp(M)) ** (52 / n) - 1, (1 + comp(B)) ** (52 / n) - 1], "sharpe": [sh(M), sh(B), sh(r)], "discesa": [dd(M), dd(B)],
            "punti": [comp(M) > 0, comp(M) > comp(B) and sh(M) > sh(B), dd(M) >= dd(B) - 0.02, comp(G) > 0 and G[male].mean() > 0, sh(M) > sh(r), comp(M[z]) > comp(B[z])],
            "compagne": [comp(G), float(G[male].mean()), int(male.sum())], "sesto": comp(M[z]) - comp(B[z])}


def _giro(v, primo, n, pan0=None, giri=2):
    lun = np.arange(primo, primo + 7 * n, 7); ultima = int(lun[-1]) + 7
    pan = vault._taglia(pan0 or vault.pannello_sviluppo(), ultima + 1); pan.pop("fine_sviluppo")
    vecchi = v.PRIMO_CHIUSO, v.ULTIMA_USCITA
    v.PRIMO_CHIUSO, v.ULTIMA_USCITA = int(lun[0]), ultima
    v.pronto_per_aprire(pan)
    v.PRIMO_CHIUSO, v.ULTIMA_USCITA = vecchi
    with tempfile.TemporaryDirectory() as tmp:
        ris, serie = v.conto(pan, lun, lambda s: vault.ore_sviluppo(s), Path(tmp), giri, v.SENZA_ORE_MASSIMO)
        gambe = {x: pd.read_csv(Path(tmp) / f"operazioni_{x}.csv.gz") for x in "ABC"}
    return lun, ris, serie, gambe


def secco():
    v = V(); out = {}
    primo = sc.giorno(2023, 1, 30)
    lun, ris, serie, gambe = _giro(v, primo, 100, giri=5)
    salv = pd.read_csv(P7 / "risultati_trecentotrentunesima" / "giorni_C.csv.gz").set_index("giorno")
    base = pd.read_csv(d257.RIS / "base_F5.csv.gz")["rendimento"].to_numpy(float)
    out["lunedi"] = [sc.data(lun[0]), sc.data(lun[-1])]; out["F5"] = ris["F5"]; out["dati"] = ris["dati"]
    out["base_stop"] = ris["base_stop"]; out["stop_conto"] = ris["stop_sul_conto_intero"]["stop"]; out["controllo_base_sola"] = ris["stop_sul_conto_intero"]["controllo_base_sola_scarto_massimo"]
    out["caso"] = ris["sorelle_contro_il_caso"]["giri"]
    for x in "ABC":                                        # le gambe della marea: uguali a quelle salvate nelle stesse settimane
        s = pd.read_csv(P7 / "risultati_trecentoventinovesima" / f"operazioni_{x}.csv.gz"); s = s[s.lunedi >= primo].reset_index(drop=True)
        g = gambe[x]; num = s.select_dtypes("number").columns
        out[f"marea_{x}"] = [len(g), len(s), float(np.abs(g[num].to_numpy() - s[num].to_numpy()).max()) if len(g) == len(s) else None]
    # la C contro la storia intera (la partenza da vuoto cambia solo i primi giorni)
    att = salv.loc[t.GIORNI, "F5"].to_numpy(); c = t.insieme(base[-700:], serie["cs"]); d = np.abs(c - att)
    out["contro_storia_intera"] = {"giorni_diversi": int((d > 1e-9).sum()), "ultimo_diverso": sc.data(int(t.GIORNI[np.flatnonzero(d > 1e-9)[-1]])) if (d > 1e-9).any() else None, "max": float(d.max())}
    M = np.prod(1 + serie["F5"]["giorni_versione"].reshape(-1, 7), axis=1) - 1; B = np.prod(1 + serie["F5"]["giorni_base"].reshape(-1, 7), axis=1) - 1
    out["a_mano"] = mano(vault.pannello_sviluppo(), lun, M, B, sum(t.Q * t.LEVA * x["c"] for x in serie["cs"]).reshape(-1, 7))
    # scrittura dei file come in `apri`, altrove
    with tempfile.TemporaryDirectory() as tmp:
        S5 = serie["F5"]
        S5["settimane_versione"].rename("netto").rename_axis("lunedi").to_frame().to_csv(Path(tmp) / "w.csv.gz", float_format="%.12g")
        pd.DataFrame({"F5": S5["giorni_versione"], "base_F5T": serie["F5T"]["giorni_base"]}, index=pd.Index(t.GIORNI, name="giorno")).to_csv(Path(tmp) / "g.csv.gz")
        (Path(tmp) / "r.json").write_text(json.dumps(v.puro(ris), indent=1)); out["scritti"] = sorted(p.name for p in Path(tmp).iterdir())
    v.stampa(ris)
    # arresti
    arresti = {}
    p = vault.pannello_sviluppo(); a, b = v.PRIMO_CHIUSO, v.ULTIMA_USCITA
    v.PRIMO_CHIUSO, v.ULTIMA_USCITA = primo, sc.giorno(2025, 1, 6)
    try: v.pronto_per_aprire(p); arresti["dati_corti"] = "NON si ferma"
    except SystemExit as e: arresti["dati_corti"] = str(e)[:140]
    v.ULTIMA_USCITA = sc.giorno(2024, 12, 30); q = dict(p); q["quote_volume"] = p["quote_volume"].copy(); r = sc.giorno(2024, 3, 5) - p["t0"]; q["quote_volume"][r, 150:] = np.nan
    n1 = int(np.isfinite(q["quote_volume"][r]).sum()); n0 = int(np.isfinite(p["quote_volume"][r]).sum())
    try: v.pronto_per_aprire(q); arresti[f"giorno a meta' ({n1} su {n0} monete)"] = "NON si ferma"
    except SystemExit as e: arresti["giorno a meta'"] = str(e)[:140]
    v.PRIMO_CHIUSO, v.ULTIMA_USCITA = a, b
    lun20 = np.arange(sc.giorno(2024, 8, 12), sc.giorno(2024, 12, 30), 7)
    vuoto = pd.DataFrame(columns=["open", "high", "low", "close"])
    def ore(s, quali): return vuoto if s in quali else vault.ore_sviluppo(s)
    for quali in (set(p["simboli"][::25]),):
        with tempfile.TemporaryDirectory() as tmp:
            try: v.conto(p, lun20, lambda s: ore(s, quali), Path(tmp), 1, v.SENZA_ORE_MASSIMO); arresti["senza ore"] = "NON si ferma"
            except SystemExit as e: arresti["senza ore"] = str(e)[:160]
    out["arresti"] = arresti
    return out


def taglio():
    """Stesso inizio, fine 40 settimane prima: le serie devono coincidere fino a prima della settimana finale corta."""
    v = V(); primo = sc.giorno(2023, 1, 30)
    _, r1, s1, _ = _giro(v, primo, 100); _, r2, s2, _ = _giro(v, primo, 60)
    n = 59 * 7 - 7; out = {}
    for b in ("F5", "F5T"):
        for k in ("giorni_versione", "giorni_base"):
            d = np.abs(s1[b][k][:60 * 7] - s2[b][k]); i = np.flatnonzero(d > 1e-12)
            out[f"{b}_{k}"] = {"giorni_diversi": len(i), "primo": int(i[0]) if len(i) else None, "su": 420}
    for f, a, c in zip(("sorelle", "marea"), s1["cs"], s2["cs"]):
        d = np.abs(a["c"][:420] - c["c"]); i = np.flatnonzero(d > 1e-12); out[f] = {"giorni_diversi": len(i), "primo": int(i[0]) if len(i) else None, "max": float(d.max())}
        d = np.abs(a["u"][:420] - c["u"]); out[f + "_carico"] = float(d.max())
    out["quota_btc"] = "riportata nel criterio"
    return out


def ore():
    """Candele a 1 ora del 2024-12-30..2026-11-30: quante ore ci sono contro quelle attese dai giorni del pannello (solo date)."""
    from research.programma6 import esecuzione as ex
    p = sc.pannello(); t0, sim, C = int(p["t0"]), list(p["simboli"]), np.isfinite(p["close"]); del p
    a, b = sc.giorno(2024, 12, 30), sc.giorno(2026, 11, 30); righe = {}; att = pres = 0; t1 = time.time()
    for j, s in enumerate(sim):
        gg = np.flatnonzero(C[a - t0:b - t0 + 1, j]) + a
        if not len(gg): continue
        idx = ex.ore_di(s).index.to_numpy()
        idx = idx[(idx >= a * 24) & (idx < (b + 1) * 24)]
        n = np.bincount((idx // 24 - a).astype(int), minlength=b - a + 1)[gg - a]
        att += 24 * len(gg); pres += int(n.sum()); manca = gg[n < 20]
        if len(manca): righe[s] = [int(len(manca)), int(len(gg)), sc.data(int(manca[0])), sc.data(int(manca[-1]))]
    return {"ore_attese": att, "ore_presenti": pres, "secondi": time.time() - t1, "monete_con_giorni_incompleti": len(righe),
            "giorni_moneta_incompleti": sum(x[0] for x in righe.values()), "elenco": dict(sorted(righe.items(), key=lambda x: -x[1][0])[:60])}


def base():
    """Da dove viene la differenza fra la base F5 di oggi e quella salvata: settimana per settimana, quali monete senza candele orarie la ridanno."""
    v = V(); pan = vault.pannello_sviluppo(); lun = v.LUN_SVILUPPO
    cx = v.contesto_f5(pan, vault.ore_sviluppo); out = {}
    salv = {"F5": d257.RIS / "base_F5.csv.gz", "F5T": d329.P289 / "confronto_T1s_F5.csv.gz"}
    for n in ("F5", "F5T"):
        B = v.base_f5(cx, n, lun); P = B["P"]; s = pd.read_csv(salv[n])["rendimento"].to_numpy(float); r = B["r"]
        d = np.abs(r - s); w = np.flatnonzero((d.reshape(-1, 7) > 1e-9).any(axis=1)); righe = []
        for k in w:
            C, ww = P["C"][k], P["w"][k]; sa, og = s[k * 7:k * 7 + 7], r[k * 7:k * 7 + 7]
            if (sa == 0).sum() > 2 or (og == 0).sum() > 2:
                righe.append([sc.data(int(lun[k])), "settimana con stop", float(d[k * 7:k * 7 + 7].max()), None]); continue
            def giorni(CC, sp, lordo=None):
                VV = 1 + (CC - 1) @ ww - sp; e = np.r_[VV[23::24][:6] - P["fund"][k] * np.arange(1, 7) / 7, 1 + P["lordo"][k] - sp - P["fund"][k]]
                return e / np.r_[1.0, e[:-1]] - 1
            prova0 = np.abs(giorni(C, P["sp_n"][k]) - og).max()
            tolte = []; CC = C.copy(); err = np.abs(giorni(CC, P["sp_n"][k]) - sa)[:6].max()
            for _ in range(12):
                cand = []
                for q in range(C.shape[1]):
                    if q in tolte: continue
                    X = CC.copy(); X[:-1, q] = 1.0; cand.append((np.abs(giorni(X, P["sp_n"][k]) - sa)[:6].max(), q))
                e, q = min(cand)
                if e >= err - 1e-12: break
                tolte.append(q); CC[:-1, q] = 1.0; err = e
                if err < 1e-3: break
            righe.append([sc.data(int(lun[k])), [P["nz"][k][q] for q in tolte], float(d[k * 7:k * 7 + 7].max()), float(err)])
        nome = lambda q: pan["simboli"][q]
        righe = [[a, [nome(x) for x in b] if isinstance(b, list) else b, c, e] for a, b, c, e in righe]
        conta = {}
        for x in righe:
            if isinstance(x[1], list):
                for s_ in x[1]: conta[s_] = conta.get(s_, 0) + 1
        out[n] = {"settimane_diverse": len(w), "spiegate (scarto residuo sotto 0,001)": sum(1 for x in righe if x[3] is not None and x[3] < 1e-3), "monete": dict(sorted(conta.items(), key=lambda z: -z[1])),
                  "stop_oggi": B["stop"], "dieci_piu_grandi": sorted(righe, key=lambda x: -x[2])[:10], "righe": righe}
    return out


def vecchia():
    """La base di oggi senza le candele orarie arrivate dopo la base salvata (monete della parte `base`): torna quella salvata, stop compresi?"""
    v = V(); pan = vault.pannello_sviluppo(); lun = v.LUN_SVILUPPO
    e = json.loads((Path(__file__).with_name("prova331_apertura_2026-12-30_esito_base.json")).read_text()); out = {}
    for n, f in (("F5", d257.RIS / "base_F5.csv.gz"), ("F5T", d329.P289 / "confronto_T1s_F5.csv.gz")):
        via = {}
        for a, b, c, z in e["F5"]["righe"] + e["F5T"]["righe"]:
            if isinstance(b, list) and z < 1e-3 and c > 1e-4:
                for s in b: via.setdefault(s, set()).add(sc.giorno(*map(int, a.split("-"))))
        if n == "F5T": via.setdefault("FRONTUSDT", set()).add(sc.giorno(2024, 5, 27))
        def ore(s):
            o = vault.ore_sviluppo(s)
            for g in via.get(s, ()): o = o[(o.index < g * 24) | (o.index >= (g + 7) * 24)]
            return o
        B = v.base_f5(v.contesto_f5(pan, ore), n, lun); s = pd.read_csv(f)["rendimento"].to_numpy(float); d = np.abs(B["r"] - s)
        out[n] = {"monete_tolte": len(via), "monete_settimana_tolte": sum(map(len, via.values())), "stop": B["stop"], "scarto_massimo_giorno": float(d.max()),
                  "giorni_oltre_0,0001": int((d > 1e-4).sum()), "stat": B["stat"]}
    return out


def stop():
    """Il ramo di `stop_conto_intero` che sullo sviluppo non scatta mai (ripartenza con le sole posizioni nuove): soglia finta all'80-85%."""
    v = V(); out = {}; pan = vault.pannello_sviluppo(); primo = sc.giorno(2023, 1, 30); lun = np.arange(primo, primo + 700, 7)
    pan = vault._taglia(pan, int(lun[-1]) + 8)
    with tempfile.TemporaryDirectory() as tmp:
        v.configura(pan, lun); ds, dm = d330.Dati(), d329.Dati(); K = v.Compagne(ds, dm, v.operazioni_marea(dm, Path(tmp)))
    cx = v.contesto_f5(pan, vault.ore_sviluppo); B = v.base_f5(cx, "F5", lun); vera = d257.SOGLIA_STOP
    for s in (0.65, 0.75, 0.80, 0.85):
        d257.SOGLIA_STOP = s
        r = v.stop_conto_intero(cx, B["P"], K); w = t.settimane(r["r"])
        out[str(s)] = {"stop": r["stop"], "annuo": t.annuo(w), "finiti": bool(np.isfinite(r["r"]).all()), "giorni_fermi": int((r["r"] == 0).sum())}
    d257.SOGLIA_STOP = vera
    return out


def forza():
    """Quante volte i sei punti danno «si'» su 100 settimane ricampionate (blocchi di 4) dallo sviluppo, con il vantaggio com'e' e con vantaggio nullo."""
    from research.programma7.duecentoventiquattresima import riferimento_g1
    v = V(); pan = vault.pannello_sviluppo()
    with tempfile.TemporaryDirectory() as tmp:
        v.configura(pan, v.LUN_SVILUPPO); ds, dm = d330.Dati(), d329.Dati(); K = v.Compagne(ds, dm, v.operazioni_marea(dm, Path(tmp)))
    cs = [K.med[f] for f in v.FAM]; b_g = pd.read_csv(d257.RIS / "base_F5.csv.gz")["rendimento"].to_numpy(float)
    M, B, G = t.settimane(t.insieme(b_g, cs)), t.settimane(b_g), t.settimane(t.guadagno_compagne(cs)); q = v.quota(pan, pd.Index(v.LUN_SVILUPPO), False)
    rng = np.random.default_rng(331); out = {}
    for nome, da in (("2021-2024", 0), ("2022-2024", 52)):
        for tipo in ("com'e'", "nullo"):
            m, b, g, x = (z.to_numpy()[da:] for z in (M, B, G, q))
            if tipo == "nullo":
                k = (np.log1p(m) - np.log1p(b)).mean(); m = (1 + m) * np.exp(-k) - 1; g = g - g.mean()
            n, si, voci = len(m), 0, np.zeros(6)
            for _ in range(2000):
                i = (rng.integers(0, n, 25)[:, None] + np.arange(4)).ravel() % n; ix = pd.Index(v.LUN_CHIUSO)
                s = [pd.Series(z[i], index=ix) for z in (m, b, x, g)]
                c = v.criterio(s[0], s[1], riferimento_g1(s[1], s[2]), s[3]); si += c["passa"]; voci += list(c["punti"].values())
            out[f"{nome} {tipo}"] = {"si": si / 2000, "punti": [round(float(a) / 2000, 2) for a in voci]}
    return out


def ore_buchi():
    """Solo date, 30 dic 2024 - 30 nov 2026: monete senza nessuna candela oraria, e giorni in cui mancano le ore a monete che negli altri giorni le hanno.
    In piu' sul 2021-2024: quanta parte del comprato delle compagne non ha le ore (serve solo allo stop sul conto intero)."""
    from research.programma6 import esecuzione as ex
    p = sc.pannello(); t0, sim, C = int(p["t0"]), list(p["simboli"]), np.isfinite(p["close"]); del p
    a, b = sc.giorno(2024, 12, 30), sc.giorno(2026, 11, 30); prima = C.argmax(axis=0); G = np.arange(a, b + 1); H = np.zeros((len(G), len(sim)), int)
    for j, s in enumerate(sim):
        i = ex.ore_di(s).index.to_numpy(); i = i[(i >= a * 24) & (i < (b + 1) * 24)]
        H[:, j] = np.bincount((i // 24 - a).astype(int), minlength=len(G))
    P = C[a - t0:b - t0 + 1]; vuote = [j for j in range(len(sim)) if P[:, j].any() and not H[P[:, j], j].any()]
    amm = [sim[j] for j in range(len(sim)) if P[:, j].any() and (P[:, j] & (H[:, j] < 20) & (G - t0 - prima[j] >= 200)).any()]
    ha = np.ones(len(sim), bool); ha[vuote] = False
    m = (P & (H < 24))[:, ha].sum(axis=1); n = P[:, ha].sum(axis=1); quota = m / n
    ordine = np.argsort(-quota)[:12]
    out = {"monete_senza_nessuna_ora": len(vuote), "elenco_vuote": [sim[j] for j in vuote], "con_200_giorni_e_ore_mancanti": amm,
           "giorni_peggiori (fra le monete che le ore le hanno)": [[sc.data(int(G[i])), int(m[i]), int(n[i])] for i in ordine], "mediana_quota": float(np.median(quota)),
           "quota_per_mese": {k: round(float(quota[pd.to_datetime(G * 86400, unit="s").strftime("%Y-%m") == k].mean()), 3) for k in sorted(set(pd.to_datetime(G * 86400, unit="s").strftime("%Y-%m")))}}
    v = V(); ds, dm = d330.Dati(), d329.Dati()
    with tempfile.TemporaryDirectory() as tmp:
        v.configura(vault.pannello_sviluppo(), v.LUN_SVILUPPO); ds, dm = d330.Dati(), d329.Dati(); K = v.Compagne(ds, dm, v.operazioni_marea(dm, Path(tmp)))
    tot = senza = 0
    for j, q in K.lunghe().items():
        g = np.flatnonzero(q); i = vault.ore_sviluppo(ds.sim[j]).index.to_numpy() // 24; ok = np.isin(g + t.D0, i); val = q[g] * np.nan_to_num(ds.O[g + t.D0 - ds.t0, j]); tot += val.sum(); senza += val[~ok].sum()
    out["compagne_2021-2024_quota_di_comprato_senza_ore"] = float(senza / tot)
    return out


def scambi():
    """Solo si'/no, 30 dic 2024 - 1 dic 2026: monete con scambi sopra zero per giorno; monete che hanno un giorno a zero fra giorni pieni (uscirebbero dall'universo per 30 giorni)."""
    p = sc.pannello(); t0, sim = int(p["t0"]), list(p["simboli"]); a, b = sc.giorno(2024, 9, 1), sc.giorno(2026, 12, 1)
    s = (np.nan_to_num(p["quote_volume"][a - t0:b - t0 + 1]) > 0); del p
    n = s.sum(axis=1); rif = pd.Series(n).rolling(15, center=True, min_periods=5).median().to_numpy(); m = np.flatnonzero(n < 0.98 * rif)
    buchi = {}
    for j in range(len(sim)):
        i = np.flatnonzero(s[:, j])
        if len(i) and i[-1] - i[0] + 1 > len(i):
            v = [k for k in range(i[0], i[-1]) if not s[k, j]]; buchi[sim[j]] = [len(v), sc.data(a + v[0]), sc.data(a + v[-1])]
    k = sc.giorno(2026, 10, 28) - a
    return {"minimo": int(n.min()), "giorni_sotto_98%": [[sc.data(a + int(i)), int(n[i]), int(rif[i])] for i in m], "monete_con_giorni_a_zero_dentro": buchi,
            "26-30 ott 2026": n[k - 2:k + 3].tolist()}
