"""Prova 346: ordine d'acquisto lontano sulle coppie a pronti in Bitcoin o Ether (regole in TRECENTOQUARANTASEIESIMA.md). Solo 2021-2024.

Uso: python3 -m research.programma7.trecentoquarantaseiesima classifica | scarico | conta | contratti | inventati | calcola
`classifica` sceglie l'universo (candele di un giorno), `scarico` prende i minuti (riprendibile, impronte), `conta` conta i riempimenti (nessun
rendimento), `contratti` prende i minuti dei contratti per la versione C, `inventati` prova i conti su dati finti, `calcola` esegue le tre
versioni: rifiuta finché in fondo alle regole non c'è «Chiuso prima del calcolo».
"""
import hashlib
import io
import json
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import trecentoventesima_scarico as sca

QUI = Path(__file__).resolve().parent
RADICE = sca.RADICE
DATI = RADICE / "research" / "data" / "p346"
USCITA = QUI / "risultati_trecentoquarantaseiesima"
REGOLE = QUI / "TRECENTOQUARANTASEIESIMA.md"
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
PRE = "data/spot/monthly/klines/"
ANNI = (2021, 2022, 2023, 2024)
CONTO, ORDINE, SCORTA = 1000.0, 25.0, 750.0
COMM, COMM_FUT = 0.0010, 0.0005
MINIMO_COPPIA = 300.0
STABILI = set("USDC BUSD TUSD PAX USDP FDUSD DAI SUSD UST USTC USDS USDSB EUR GBP AUD TRY BRL RUB UAH NGN ZAR IDRT BIDR BVND AEUR EURI".split())
AVVOLTE = set("WBTC WBETH BETH BNSOL WBNB PAXG XAUT".split())
VERSIONI = {"A": (0.02, False), "B": (0.01, False), "C": (0.02, True)}
T0 = int(pd.Timestamp("2021-01-01").value // 60_000_000_000)


def scarto(moneta):
    return 0.0001 if moneta in ("BTC", "ETH") else 0.0002


def minuto_di(testo):
    return int(pd.Timestamp(testo).value // 60_000_000_000)


# ---------------------------------------------------------------- scarico

def zip_verificato(chiave):
    """(tabella grezza, impronta del compresso) oppure None se il file non esiste. Rifiuta se l'impronta non è quella dell'archivio."""
    assert not any(f"-{a}-" in chiave for a in (2025, 2026, 2027)), chiave
    r = sca.chiedi(f"{sca.FILE}/{chiave}")
    if r.status_code == 404:
        return None
    h = hashlib.sha256(r.content).hexdigest()
    c = sca.chiedi(f"{sca.FILE}/{chiave}.CHECKSUM")
    if c.status_code == 200:
        assert c.text.split()[0] == h, f"impronta diversa: {chiave}"
    z = zipfile.ZipFile(io.BytesIO(r.content))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7], low_memory=False)
    d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
    return d, h


def riduci(chiave, dove):
    """Un file mensile -> npz compresso (minuto, apertura, massimo, minimo, chiusura, volume in quotazione). Riprendibile."""
    segno = dove.with_suffix(".json")
    if segno.exists():
        return
    dove.parent.mkdir(parents=True, exist_ok=True)
    x = zip_verificato(chiave)
    if x is None:
        segno.write_text(json.dumps({"chiave": chiave, "manca": True}))
        return
    d, h = x
    t = d[0].to_numpy(np.int64)
    t = np.where(t > 10**14, t // 1000, t)
    tmp = dove.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, t=(t // 60_000).astype(np.int64), o=d[1].to_numpy(np.float64), h=d[2].to_numpy(np.float64),
                        l=d[3].to_numpy(np.float64), c=d[4].to_numpy(np.float64), v=d[7].to_numpy(np.float32))
    tmp.replace(dove)
    segno.write_text(json.dumps({"chiave": chiave, "righe": len(d), "sha256_zip": h, "sha256": hashlib.sha256(dove.read_bytes()).hexdigest()}))


def in_parallelo(lavori, nome):
    fatti = 0
    with ThreadPoolExecutor(4) as ex:
        for _ in ex.map(lambda x: riduci(*x), lavori):
            fatti += 1
            if fatti % 100 == 0 or fatti == len(lavori):
                byte = sum(f.stat().st_size for f in DATI.rglob("*") if f.is_file())
                print(nome, fatti, "di", len(lavori), f"{byte / 1e9:.2f} GB", flush=True)
                assert byte < 5e9, "sopra i 5 GB: mi fermo"


def impronte(nome):
    voci = {str(f.relative_to(DATI)): json.loads(f.read_text()) for f in sorted(DATI.rglob("*.json"))}
    USCITA.mkdir(parents=True, exist_ok=True)
    (USCITA / f"impronte_{nome}.json").write_text(json.dumps(voci, indent=0) + "\n")


def carica(cartella, simbolo, mesi):
    pezzi = []
    for m in mesi:
        f = DATI / cartella / simbolo / f"{m}.npz"
        if f.exists():
            z = np.load(f)
            pezzi.append(pd.DataFrame({k: z[k] for k in "tohlcv"}))
    if not pezzi:
        return None
    return pd.concat(pezzi, ignore_index=True).drop_duplicates("t").sort_values("t")


# ---------------------------------------------------------------- universo

def escluse(base, basi):
    leva = any(base.endswith(s) and base[:-len(s)] in basi for s in ("UP", "DOWN", "BULL", "BEAR"))
    return leva or base in ("BULL", "BEAR") or base in STABILI or base in AVVOLTE


def scegli(giorni, anno):
    """giorni: {simbolo: tabella di un giorno del dicembre prima}. Posizioni 11-40 per volume mediano della coppia, in USDT."""
    basi = {s[:-4] for s in giorni if s.endswith("USDT")}
    voti = []
    for s, d in giorni.items():
        q, a = s[-3:], s[:-3]
        if q not in ("BTC", "ETH") or f"{a}USDT" not in giorni or escluse(a, basi):
            continue
        au = giorni[f"{a}USDT"]
        if len(d) < 25 or len(au) < 25 or d["c"].median() < 0.000005:
            continue
        cambio = giorni[f"{q}USDT"].set_index("t")["c"]
        vol = float(np.nanmedian(d["v"].to_numpy() * cambio.reindex(d["t"]).to_numpy()))
        voti.append((vol, s, a, q))
    voti.sort(key=lambda x: (-x[0], x[1]))
    return [{"coppia": s, "a": a, "q": q, "posto": i + 1, "volume_usdt": round(v)} for i, (v, s, a, q) in enumerate(voti)][10:40]


def classifica():
    simboli = sorted(x[len(PRE):].strip("/") for x in sca.elenco(PRE, "Prefix"))
    usdt = {s[:-4] for s in simboli if s.endswith("USDT")}
    voluti = [s for s in simboli if s[-3:] in ("BTC", "ETH") and s[:-3] in usdt]
    voluti = sorted(set(voluti) | {f"{s[:-3]}USDT" for s in voluti} | {"BTCUSDT", "ETHUSDT"})
    mesi = [f"{a - 1}-12" for a in ANNI]
    in_parallelo([(f"{PRE}{s}/1d/{s}-1d-{m}.zip", DATI / "1d" / s / f"{m}.npz") for s in voluti for m in mesi], "giorni")
    out = {}
    for a in ANNI:
        g = {s: carica("1d", s, [f"{a - 1}-12"]) for s in voluti}
        out[str(a)] = scegli({s: d for s, d in g.items() if d is not None}, a)
        assert len(out[str(a)]) == 30
    USCITA.mkdir(parents=True, exist_ok=True)
    (USCITA / "universo.json").write_text(json.dumps(out, indent=1) + "\n")
    print({a: sum(c["q"] == "ETH" for c in v) for a, v in out.items()}, "coppie in Ether per anno")


def universo():
    return json.loads((USCITA / "universo.json").read_text())


def mesi_di(anno):
    return [f"{anno}-{m:02d}" for m in range(1, 13)]


def scarico():
    lavori = []
    for a, coppie in universo().items():
        sim = {"BTCUSDT", "ETHUSDT"} | {c["coppia"] for c in coppie} | {f"{c['a']}USDT" for c in coppie}
        lavori += [(f"{PRE}{s}/1m/{s}-1m-{m}.zip", DATI / "1m" / s / f"{m}.npz") for s in sorted(sim) for m in mesi_di(int(a))]
    in_parallelo(lavori, "minuti")
    impronte("pronti")
    print("scarico finito")


# ---------------------------------------------------------------- conti

def griglia(d, t0, n):
    """Tabella al minuto sulla griglia piena [t0, t0+n): NaN dove manca la candela (volume 0)."""
    out = {k: np.full(n, np.nan) for k in "ohlc"}
    out["v"] = np.zeros(n)
    if d is not None:
        i = d["t"].to_numpy() - t0
        ok = (i >= 0) & (i < n)
        for k in "ohlcv":
            out[k][i[ok]] = d[k].to_numpy()[ok]
    return out


def riempimenti(aq, au, qu, d, severo=False):
    """Minuti in cui l'ordine è riempito, con il riposo di 60 minuti. Torna (indici, limiti). Niente ordine nel primo e negli ultimi 61 minuti."""
    n = len(aq["o"])
    lim = np.full(n, np.nan)
    lim[1:] = au["c"][:-1] / qu["c"][:-1] * (1 - d)
    cambio = np.full(n, np.nan)
    cambio[1:] = qu["c"][:-1]
    soglia = lim * (1 - 0.001) if severo else lim
    with np.errstate(invalid="ignore"):
        ok = (aq["o"] > lim) & (aq["l"] < soglia) & (aq["v"] * cambio >= MINIMO_COPPIA)
    ok[max(0, n - 61):] = False
    idx, libero = [], 0
    for m in np.flatnonzero(ok):
        if m >= libero:
            idx.append(int(m))
            libero = m + 61
    return idx, lim


def primo(serie, da):
    """Primo minuto >= da con almeno uno scambio (None se non ce n'è più)."""
    j = da
    while j < len(serie["v"]):
        if serie["v"][j] > 0:
            return j
        j += 1
    return None


def giu(q, filtro, prezzo):
    """Quantità arrotondata in giù al passo; 0 se sotto il minimo di Binance (mai in su)."""
    passo = filtro.get("passo") or 0.0
    if passo:
        q = np.floor(q / passo + 1e-9) * passo
    return q if q > 0 and q >= filtro.get("quantita_minima", 0) and q * prezzo >= filtro.get("valore_minimo", 5.0) else 0.0


def operazione(m, lim, aq, au, qu, a, q, attesa, severo=False, fa=None, fq=None, filtri=None, fondi=()):
    """Un riempimento al minuto m. fa/fq: minuti del contratto di A e di Q (griglie), solo per la versione con attesa.
    fondi: [(indice, tasso)] del contratto di A. Torna il dizionario dell'operazione in USDT."""
    P = lim[m]
    speso = ORDINE / qu["c"][m - 1]
    preso = speso / P
    netta = preso * (1 - COMM)
    sa, sq = scarto(a), scarto(q)
    r = {"entrata": m, "uscita_come": "subito", "lordo": 0.0, "netto": 0.0, "funding_pagato": 0.0, "funding_incassato": 0.0,
         "scoperta": False, "q_non_ridotta": False}
    fine = None
    if attesa:
        for k in range(m + 1, min(m + 61, len(aq["o"]) - 1)):
            L = au["c"][k - 1] / qu["c"][k - 1]
            if aq["o"][k] < L and aq["h"][k] > L:
                j = primo(qu, k + 1)
                if j is None:
                    break
                r["lordo"] = (preso * L - speso) * qu["o"][j]
                r["netto"] = (netta * L * (1 - COMM) - speso) * qu["o"][j]
                fine, uscita_contratti, r["uscita_come"] = j, j, "limite"
                break
    if fine is None:
        parti = m + 61 if attesa else m + 1
        ja, jq = primo(au, parti), primo(qu, parti)
        assert jq is not None, "la coppia in USDT di Q non ha più candele"
        if ja is None:                                          # moneta tolta dal listino: ultima chiusura scambiata
            ja = int(np.flatnonzero(au["v"][:parti] > 0)[-1])
            pa, pq, r["uscita_come"] = au["c"][ja], qu["o"][jq], "ultima chiusura"
        else:
            pa, pq = (au["l"][ja], qu["h"][jq]) if severo else (au["o"][ja], qu["o"][jq])
        r["lordo"] = preso * pa - speso * pq
        r["netto"] = netta * pa * (1 - sa) * (1 - COMM) - speso * pq * (1 + sq) / (1 - COMM)
        fine, uscita_contratti = max(ja, jq), parti
        if attesa and r["uscita_come"] == "subito":
            r["uscita_come"] = "mercato dopo 60"
    r["uscita"] = fine
    if attesa:
        _coperture(r, m, uscita_contratti, netta, speso, sa, sq, fa, fq, filtri or ({}, {}), fondi)
    r["spese"] = r["lordo"] - r["netto"] - r["funding_pagato"] + r["funding_incassato"] if not attesa else r["spese_parz"]
    r.pop("spese_parz", None)
    return r


def _coperture(r, m, esce, netta, speso, sa, sq, fa, fq, filtri, fondi):
    """Contratti della versione C: venduto A (se esiste e sopra il minimo) e ricomprato Q per quanto speso. Aggiorna r."""
    spese = r["lordo"] - r["netto"]
    i = None if fa is None else primo(fa, m + 1)
    j = None if fa is None else primo(fa, esce)
    qa = 0.0 if i is None or i >= esce or j is None else giu(netta, filtri[0], fa["o"][i])
    if qa:
        lordo = qa * (fa["o"][i] - fa["o"][j])
        costo = qa * (fa["o"][i] + fa["o"][j]) * (COMM_FUT + sa)
        r["lordo"] += lordo
        r["netto"] += lordo - costo
        spese += costo
        for t, tasso in fondi:
            if i < t <= j:
                x = tasso * qa * fa["o"][t]                      # venduto: incassa se il tasso è positivo
                r["funding_incassato" if x > 0 else "funding_pagato"] += abs(x)
                r["netto"] += x
    else:
        r["scoperta"] = True
    i = None if fq is None else primo(fq, m + 1)
    j = None if fq is None else primo(fq, esce)
    qq = 0.0 if i is None or i >= esce or j is None else giu(speso, filtri[1], fq["o"][i])
    if qq:
        lordo = qq * (fq["o"][j] - fq["o"][i])
        costo = qq * (fq["o"][i] + fq["o"][j]) * (COMM_FUT + sq)
        r["lordo"] += lordo
        r["netto"] += lordo - costo
        spese += costo
    else:
        r["q_non_ridotta"] = True
    r["spese_parz"] = spese


def coppie_anno(anno):
    """Genera (coppia, griglia A/Q, A/USDT, Q/USDT, minuto iniziale) per l'anno."""
    t0 = minuto_di(f"{anno}-01-01")
    n = minuto_di(f"{anno + 1}-01-01") - t0
    base = {q: griglia(carica("1m", f"{q}USDT", mesi_di(anno)), t0, n) for q in ("BTC", "ETH")}
    for c in universo()[str(anno)]:
        aq = griglia(carica("1m", c["coppia"], mesi_di(anno)), t0, n)
        au = griglia(carica("1m", f"{c['a']}USDT", mesi_di(anno)), t0, n)
        yield c, aq, au, base[c["q"]], t0


def conta():
    righe, mesi_c = [], set()
    for anno in ANNI:
        for c, aq, au, qu, t0 in coppie_anno(anno):
            for d in (0.01, 0.02, 0.04):
                for m in riempimenti(aq, au, qu, d)[0]:
                    righe.append((anno, d, c["coppia"], c["a"], c["q"], (t0 + m) // 1440))
                    if d == 0.02:
                        for mm in (t0 + m, t0 + m + 62):
                            mese = str(pd.Timestamp(mm * 60, unit="s"))[:7]
                            if mese < "2025":
                                mesi_c |= {(c["a"], mese), (c["q"], mese)}
        print("contato", anno, flush=True)
    r = pd.DataFrame(righe, columns=["anno", "d", "coppia", "a", "q", "giorno"])
    g = r.groupby(["anno", "d"])
    t = pd.DataFrame({"casi": g.size(), "giorni": g["giorno"].nunique(), "massimo_in_un_giorno": r.groupby(["anno", "d", "giorno"]).size().groupby(["anno", "d"]).max(),
                      "in_ether": g["q"].apply(lambda s: int((s == "ETH").sum())), "coppie_con_casi": g["coppia"].nunique()})
    t.to_csv(USCITA / "conteggi.csv")
    (USCITA / "mesi_contratti.json").write_text(json.dumps(sorted(mesi_c)) + "\n")
    print(t.to_string())


def contratto(moneta):
    """Nome del contratto (anche quello a 1000 pezzi) e moltiplicatore, dai file scaricati."""
    for nome, k in ((f"{moneta}USDT", 1), (f"1000{moneta}USDT", 1000)):
        if any((DATI / "fut" / nome).glob("*.npz")):
            return nome, k
    return None, 1


def contratti():
    voci = json.loads((USCITA / "mesi_contratti.json").read_text())
    voci += [[q, m] for q in ("BTC", "ETH") for a in ANNI for m in mesi_di(a)]          # funding della copertura della scorta
    voci = sorted({tuple(v) for v in voci})
    lavori = []
    for a, m in voci:
        for s in (f"{a}USDT", f"1000{a}USDT"):
            lavori.append((f"data/futures/um/monthly/klines/{s}/1m/{s}-1m-{m}.zip", DATI / "fut" / s / f"{m}.npz"))
    in_parallelo(lavori, "contratti")
    fondi = DATI / "funding"
    fondi.mkdir(parents=True, exist_ok=True)
    for a, m in voci:
        for s in (f"{a}USDT", f"1000{a}USDT"):
            f = fondi / f"{s}-{m}.csv"
            if f.exists():
                continue
            r = sca.chiedi(f"{sca.FILE}/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip")
            if r.status_code == 404:
                f.write_text("")
                continue
            z = zipfile.ZipFile(io.BytesIO(r.content))
            f.write_bytes(z.read(z.namelist()[0]))
    impronte("contratti")
    print("contratti finiti")


def fondi_di(nome, mesi):
    """[(minuto dall'epoca, tasso)] dai file mensili scaricati."""
    out = []
    for m in mesi:
        f = DATI / "funding" / f"{nome}-{m}.csv"
        if f.exists() and f.stat().st_size:
            d = pd.read_csv(f, header=None)
            d = d[pd.to_numeric(d[0], errors="coerce").notna()]
            out += [(int(float(t) // 60_000), float(x)) for t, x in zip(d[0], d[d.columns[-1]])]
    return out


def scorta(uni):
    """Serie giornaliera (USDT) della scorta: spese d'apertura e dei cambi, funding pagato; a parte l'incassato."""
    spese, pagato, incassato = {}, {}, {}
    prima = {"BTC": 0.0, "ETH": 0.0}
    for q in ("BTC", "ETH"):
        prezzi = {a: carica("1m", f"{q}USDT", mesi_di(a)) for a in ANNI}
        tutto = pd.concat(prezzi.values()).set_index("t")["o"]
        f = pd.DataFrame(fondi_di(f"{q}USDT", [m for a in ANNI for m in mesi_di(a)]), columns=["minuto", "tasso"])   # archivio pubblico
        for a in ANNI:
            t0, t1 = minuto_di(f"{a}-01-01"), minuto_di(f"{a + 1}-01-01")
            p0 = float(tutto[tutto.index >= t0].iloc[0])
            nuova = SCORTA * sum(c["q"] == q for c in uni[str(a)]) / len(uni[str(a)]) / p0
            g = t0 // 1440
            spese[g] = spese.get(g, 0.0) + abs(nuova - prima[q]) * p0 * (COMM + scarto(q) + COMM_FUT + scarto(q))
            prima[q] = nuova
            x = f[(f["minuto"] >= t0) & (f["minuto"] < t1)]
            assert len(x) > 1000, f"funding {q} {a} incompleto: {len(x)}"
            for m, tasso in zip(x["minuto"], x["tasso"]):
                v = tasso * nuova * float(tutto.asof(m))
                dove = incassato if v > 0 else pagato
                dove[m // 1440] = dove.get(m // 1440, 0.0) + abs(v)
    return spese, pagato, incassato


def versione(nome, severo_in=False, severo_out=False):
    d, attesa = VERSIONI[nome]
    filtri = json.loads(FILTRI.read_text())["vero"]
    ops = []
    for anno in ANNI:
        t0 = minuto_di(f"{anno}-01-01")
        n = minuto_di(f"{anno + 1}-01-01") - t0
        cache = {}

        def fut(moneta):
            if moneta not in cache:
                s, k = contratto(moneta)
                g = None if s is None else griglia(carica("fut", s, mesi_di(anno)), t0, n)
                if g is not None and k != 1:
                    g = {x: (y / k if x in "ohlc" else y) for x, y in g.items()}
                fi = dict(filtri.get(s, {}))
                if k != 1 and fi:
                    fi["passo"], fi["quantita_minima"] = fi.get("passo", 0) * k, fi.get("quantita_minima", 0) * k
                fondi = [] if s is None else [(t - t0, x) for t, x in fondi_di(s, mesi_di(anno))]
                cache[moneta] = (g, fi, fondi)
            return cache[moneta]

        for c, aq, au, qu, _ in coppie_anno(anno):
            idx, lim = riempimenti(aq, au, qu, d, severo_in)
            for m in idx:
                extra = {}
                if attesa:
                    (fa, filtro_a, fondi), (fq, filtro_q, _f) = fut(c["a"]), fut(c["q"])
                    extra = {"fa": fa, "fq": fq, "filtri": (filtro_a, filtro_q), "fondi": fondi}
                r = operazione(m, lim, aq, au, qu, c["a"], c["q"], attesa, severo_out, **extra)
                r.update(anno=anno, coppia=c["coppia"], q=c["q"], minuto=t0 + m, giorno=(t0 + r["uscita"]) // 1440, durata=r["uscita"] - m)
                ops.append(r)
    return pd.DataFrame(ops)


def serie_di(ops, spese_s, pagato_s):
    giorni = np.arange(minuto_di("2021-01-01") // 1440, minuto_di("2025-01-01") // 1440)
    s = ops.groupby("giorno")["netto"].sum().reindex(giorni, fill_value=0.0)
    for voce in (spese_s, pagato_s):
        s = s - pd.Series(voce, dtype=float).reindex(giorni, fill_value=0.0)
    return s / CONTO


def settimane(g):
    """Solo settimane intere: lunedì dal 4 gennaio 2021 al 23 dicembre 2024."""
    lun = g.index.to_numpy() - ((g.index.to_numpy() + 3) % 7)
    w = g.groupby(lun).sum()
    return w[(w.index >= minuto_di("2021-01-04") // 1440) & (w.index <= minuto_di("2024-12-23") // 1440)]


def calcola():
    if "Chiuso prima del calcolo" not in REGOLE.read_text():
        raise SystemExit("le ambiguità non sono ancora chiuse nelle regole: nessun rendimento")
    from research.programma6 import asticella
    from research.src import prove, vault
    uni = universo()
    spese_s, pagato_s, incassato_s = scorta(uni)
    serie, misure = {}, {}
    for nome in VERSIONI:
        parametri = {"d": VERSIONI[nome][0], "attesa": VERSIONI[nome][1]}
        try:
            for tipo, si, so in (("ufficiale", False, False), ("severo_entrata", True, False), ("severo_uscita", False, True)):
                ops = versione(nome, si, so)
                g = serie_di(ops, spese_s, pagato_s)
                vault.controlla_serie(g, "giorni")
                ops[["giorno"] + [k for k in ops.columns if k != "giorno"]].to_csv(USCITA / f"operazioni_{nome}_{tipo}.csv.gz", index=False)
                g.to_csv(USCITA / f"serie_{nome}_{tipo}.csv", header=["netto"])
                misure[f"{nome}_{tipo}"] = riassunto(ops, g, spese_s, pagato_s, incassato_s)
                if tipo == "ufficiale":
                    serie[f"p346{nome}"] = w = settimane(g)
                    vault.controlla_serie(w, "settimane")
                    w.rename("netto").rename_axis("lunedi").to_csv(USCITA / f"settimane_{nome}.csv.gz")
        except Exception as e:
            prove.registra("trecentoquarantaseiesima", nome, parametri, "1 minuto", 0, {}, "interrotta", repr(e)[:200], seme=0)
            raise
    try:
        es = asticella.esame(serie, list(serie))["candidate"]      # si tiene solo l'esame in vigore (METODO_PROVE, punto 3)
    except Exception as e:
        for nome in VERSIONI:
            prove.registra("trecentoquarantaseiesima", nome, {"d": VERSIONI[nome][0], "attesa": VERSIONI[nome][1]}, "1 minuto", misure[f"{nome}_ufficiale"]["operazioni"],
                           {}, "interrotta all'esame", repr(e)[:200], seme=0)
        raise
    for nome in VERSIONI:
        v = es[f"p346{nome}"]["in_vigore"]
        misure[f"{nome}_ufficiale"]["esame"] = v
        prove.registra("trecentoquarantaseiesima", nome, {"d": VERSIONI[nome][0], "attesa": VERSIONI[nome][1]}, "1 minuto", misure[f"{nome}_ufficiale"]["operazioni"],
                       {k: misure[f"{nome}_{k}"]["netto_percento"] for k in ("ufficiale", "severo_entrata", "severo_uscita")},
                       v["esito"], "", seme=0)
    misure["rialzo_massimo_anno"] = rialzi()
    (USCITA / "misure.json").write_text(json.dumps(misure, indent=1, default=float) + "\n")
    for k, v in misure.items():
        if k != "rialzo_massimo_anno":
            print(k, v["operazioni"], round(v["netto_percento"], 2), {a: round(x["netto"], 2) for a, x in v["anni"].items()})


def rialzi():
    """Rialzo massimo di ogni anno sull'apertura del 1° gennaio, in percento (la copertura venduta perde di altrettanto)."""
    out = {}
    for q in ("BTC", "ETH"):
        for a in ANNI:
            d = carica("1m", f"{q}USDT", mesi_di(a))
            su = d["h"].to_numpy() / d["o"].iloc[0] - 1
            oltre = np.flatnonzero(su >= 1 / 3)
            out[f"{q} {a}"] = {"massimo": float(su.max() * 100),
                               "primo_giorno_oltre_33": str(pd.Timestamp(int(d["t"].iloc[oltre[0]]) * 60, unit="s").date()) if len(oltre) else None}
    return out


def riassunto(ops, g, spese_s, pagato_s, incassato_s):
    anno_g = pd.to_datetime(g.index, unit="D").year
    cum = g.cumsum()
    def di(o, anno=None):
        sc = lambda v: sum(x for k, x in v.items() if anno is None or pd.Timestamp(k, unit="D").year == anno) / CONTO * 100
        vinte, perse = o[o["netto"] > 0]["netto"], o[o["netto"] <= 0]["netto"]
        return {"operazioni": len(o), "lordo": o["lordo"].sum() / CONTO * 100, "spese_operazioni": o["spese"].sum() / CONTO * 100,
                "spese_scorta": sc(spese_s), "funding_pagato": sc(pagato_s) + o["funding_pagato"].sum() / CONTO * 100,
                "funding_incassato_scorta": sc(incassato_s), "funding_incassato_coperture": o["funding_incassato"].sum() / CONTO * 100,
                "quota_vinte": len(vinte) / max(1, len(o)), "vincita_media_usdt": vinte.mean(), "perdita_media_usdt": perse.mean(),
                "peggiori_usdt": sorted(o["netto"])[:5], "durata_media_minuti": o["durata"].mean(), "costo_medio_usdt": o["spese"].mean(),
                "netto_ether": o[o["q"] == "ETH"]["netto"].sum() / CONTO * 100, "netto_operazioni": o["netto"].sum() / CONTO * 100,
                "uscite": o["uscita_come"].value_counts().to_dict(), "scoperte": int(o["scoperta"].sum()), "q_non_ridotta": int(o["q_non_ridotta"].sum())}
    migliori = g.sort_values(ascending=False).head(10)
    scorta_g = -(pd.Series(spese_s, dtype=float).reindex(g.index, fill_value=0.0) + pd.Series(pagato_s, dtype=float).reindex(g.index, fill_value=0.0)) / CONTO
    return {**di(ops), "netto_percento": g.sum() * 100, "netto_annuo_percento": g.sum() * 100 / len(ANNI), "scorta_percento": scorta_g.sum() * 100,
            "scorta_anni": {int(a): scorta_g[anno_g == a].sum() * 100 for a in ANNI}, "dieci_somma_percento": migliori.sum() * 100,
            "netto_senza_dieci": (g.sum() - migliori.sum()) * 100, "composto_percento": ((1 + g).prod() - 1) * 100,
            "discesa_massima": float((cum - cum.cummax().clip(lower=0)).min() * 100), "sharpe_365": float(g.mean() / g.std() * 365 ** 0.5),
            "dieci_migliori": {str(pd.Timestamp(k, unit="D").date()): v * 100 for k, v in migliori.items()},
            "anni": {int(a): {**di(ops[ops["anno"] == a], a), "netto": g[anno_g == a].sum() * 100} for a in ANNI}}


# ---------------------------------------------------------------- dati inventati

def inventati():
    def g(n, p, v=1e6):
        return {"o": np.full(n, p), "h": np.full(n, p), "l": np.full(n, p), "c": np.full(n, p), "v": np.full(n, v)}
    n = 300
    au, qu, aq = g(n, 10.0), g(n, 50000.0), g(n, 0.0002)
    aq["l"][10] = aq["l"][40] = aq["l"][100] = 0.00019
    aq["v"][10] = aq["v"][40] = aq["v"][100] = 1.0                     # 1 Bitcoin di volume
    idx, lim = riempimenti(aq, au, qu, 0.02)
    assert idx == [10, 100] and abs(lim[10] - 0.000196) < 1e-12        # il 40 cade nel riposo
    aq["o"][100] = 0.000195
    assert riempimenti(aq, au, qu, 0.02)[0] == [10]                    # apertura sotto il limite: rifiutato
    assert riempimenti(aq, au, qu, 0.06)[0] == []
    r = operazione(10, lim, aq, au, qu, "X", "BTC", False)
    assert abs(r["lordo"] - (25 / 0.98 - 25)) < 1e-9 and 0.079 < r["spese"] < 0.09, r    # circa 0,33% di 25
    assert operazione(10, lim, aq, au, qu, "X", "BTC", False, severo=True)["netto"] == r["netto"]
    c = operazione(10, lim, aq, au, qu, "X", "BTC", True)
    assert c["uscita_come"] == "mercato dopo 60" and c["uscita"] == 71 and c["scoperta"] and c["q_non_ridotta"]
    aq["o"][20], aq["h"][20] = 0.000199, 0.000201
    fa, fq = g(n, 10.0), g(n, 50000.0)
    c = operazione(10, lim, aq, au, qu, "X", "BTC", True, fa=fa, fq=fq, filtri=({"passo": 0.1, "valore_minimo": 5}, {"passo": 0.001, "valore_minimo": 50}), fondi=[(15, 0.001)])
    assert c["uscita_come"] == "limite" and c["uscita"] == 21 and not c["scoperta"] and c["q_non_ridotta"] and c["funding_incassato"] > 0, c
    assert abs(c["netto"] - (c["lordo"] - c["spese"])) < 0.05
    assert giu(0.0005, {"passo": 0.001}, 50000) == 0.0 and giu(1.27, {"passo": 0.1, "valore_minimo": 5}, 10) > 1.19
    assert escluse("BTCUP", {"BTC"}) and not escluse("JUP", {"BTC"}) and escluse("WBTC", set())
    s = pd.Series(1.0, index=np.arange(minuto_di("2021-01-01") // 1440, minuto_di("2025-01-01") // 1440))
    w = settimane(s)
    assert len(w) == 208 and (w == 7).all()
    print("prove sui dati inventati: tutte superate")


if __name__ == "__main__":
    {"classifica": classifica, "scarico": scarico, "conta": conta, "contratti": contratti, "inventati": inventati, "calcola": calcola}[sys.argv[1]]()
