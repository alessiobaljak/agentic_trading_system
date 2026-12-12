#!/usr/bin/env python3
"""Audit della prova 205 (12 dicembre 2026): una quota di Bitcoin accanto a F5, miscela 80/20 ribilanciata ogni lunedi'
(A sempre lunga, B lunga solo con la chiusura della domenica sopra la media delle 100 chiusure).

Uso (dalla radice del repo):  python3 -I audits/repro/prova205_2026-12-12.py <parte> [<parte> ...]
Parti: rifai dati tempi costi sensi esame deriva concentrazione margine
Scrive SOLO audits/repro/prova205_2026-12-12_esito_<parte>.json. Non chiama il main della prova (riscrive i risultati e il registro
delle varianti: voce 11 del catalogo). Solo periodo di sviluppo: pannello da research.src.vault (tagliato al 31 dicembre 2024), ore da
vault.ore_sviluppo, serie del mazzo tagliate al 2024 subito dopo la lettura come nella prova. Nulla del 2025 o dopo si stampa o si usa.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from research.programma5.strumenti import motore5 as m5  # noqa: E402
from research.programma6 import asticella as ast, terza as te, seconda as sc  # noqa: E402
from research.programma7 import duecentocinquesima as q5  # noqa: E402
from research.src import vault  # noqa: E402

QUI = Path(__file__).resolve().parent
P7 = RADICE / "research" / "programma7"
RIS = P7 / "risultati_duecentocinquesima"
ULTIMO = vault.GIORNO_FINE - 6           # ultimo lunedi' con la settimana dentro il 2024
COSTO = m5.TAKER + m5.scarto("BTCUSDT")


def log(*a):
    print(*a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova205_2026-12-12_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    log("scritto", f.name)


_CACHE: dict = {}


def base():
    if "f5" not in _CACHE:
        f5 = pd.read_csv(P7 / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
        _CACHE["f5_ultimo_file"] = int(f5.index.max())
        f5 = f5[f5.index <= ULTIMO]
        _CACHE["f5"] = f5
        _CACHE["p"] = vault.pannello_sviluppo()
    return _CACHE["f5"], _CACHE["p"]


def btc(p):
    col = list(p["simboli"]).index("BTCUSDT")
    return {k: p[k][:, col].astype(float) for k in ("open", "high", "low", "close", "quote_volume", "funding", "funding_stimato")}


def quota_mia(p, lunedi, media=None, costo=COSTO, anticipo=0, O=None, riapri=False):
    """Implementazione indipendente della quota (non quella della prova): rendimento netto settimanale della posizione lunga,
    funding dei giorni di tenuta d..d+6 (convenzione di seconda.py: il regolamento delle 00:00 lo paga chi ha tenuto il giorno prima),
    costo a ogni apertura e chiusura. ``anticipo``: la decisione dell'interruttore presa ``anticipo`` giorni prima della domenica.
    ``O``: prezzi di entrata e uscita alternativi (per l'entrata oraria), indice come il pannello."""
    b = btc(p)
    t0 = int(p["t0"])
    Op = b["open"] if O is None else O
    C, F = b["close"], np.nan_to_num(b["funding"])
    idx = np.asarray(lunedi, dtype=np.int64) - t0
    if media is None:
        lunga = np.ones(len(idx), bool)
    else:
        lunga = np.zeros(len(idx), bool)
        for k, i in enumerate(idx):
            u = i - 1 - anticipo                       # ultimo giorno chiuso usato
            fin = C[u - media + 1:u + 1]
            lunga[k] = bool(np.all(np.isfinite(fin)) and C[u] > fin.mean())
    out = np.zeros(len(idx))
    for k, i in enumerate(idx):
        if not lunga[k]:
            continue
        lordo = Op[i + 7] / Op[i] - 1
        fund = float(sum(F[i + j] * b["open"][i + j] / b["open"][i] for j in range(7)))
        apre = riapri or k == 0 or not lunga[k - 1]
        chiude = riapri or k == len(idx) - 1 or not lunga[k + 1]
        out[k] = lordo - fund - costo * (int(apre) + int(chiude))
    return pd.Series(out, index=lunedi), lunga


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    dd = eq / np.maximum.accumulate(eq) - 1
    # durata della discesa piu' lunga (settimane sotto il massimo precedente)
    sotto, lunga, cur = dd < 0, 0, 0
    for s in sotto:
        cur = cur + 1 if s else 0
        lunga = max(lunga, cur)
    return {"settimane": len(v), "composto": comp, "annuo": float((1 + comp) ** (52 / len(v)) - 1), "sharpe": n["sharpe"],
            "sortino": float(v.mean() / np.sqrt(np.mean(np.minimum(v, 0) ** 2)) * math.sqrt(52)),
            "discesa": float(dd.min()), "durata_discesa_settimane": lunga, "asimmetria": n["asimmetria"], "curtosi": n["curtosi"],
            "per_anno": {k: round(v_, 4) for k, v_ in ast.per_anno_composto(x).items()}}


def gruppi_mov(p, idx):
    b = btc(p)
    t0 = int(p["t0"])
    c = b["close"]
    mov = pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in idx], index=idx)
    return mov


def condizioni(f5, mix, q, mov):
    meglio = q.idxmax()
    senza = f5.index != meglio
    sh = lambda s: te.numeri_settimana(s[senza])["sharpe"]
    mf, mm = misure(f5), misure(mix)
    su = mov > 0.05
    c = {"1": mm["sharpe"] - mf["sharpe"] >= 0.10, "2": mm["discesa"] >= mf["discesa"], "3": mix[su].mean() > f5[su].mean(),
         "4": mm["annuo"] >= 0.8 * mf["annuo"], "5": all(v > 0 for v in mm["per_anno"].values()), "6": sh(mix) > sh(f5)}
    c["tutte"] = all(c.values())
    return c


# ------------------------------------------------------------------------------------------------------------------------------
def parte_rifai():
    f5, p = base()
    out = {"f5_ultimo_lunedi_nel_file_ok": _CACHE["f5_ultimo_file"] <= ULTIMO, "settimane": len(f5),
           "primo": sc.data(int(f5.index[0])), "ultimo": sc.data(int(f5.index[-1]))}
    salv = {n: pd.read_csv(RIS / f"settimane_{n}.csv.gz", index_col=0)["netto"] for n in ("A", "B")}
    rj = json.loads((RIS / "risultati.json").read_text())
    for n, media in (("A", None), ("B", q5.MEDIA)):
        q_prova = q5.quota(p, f5.index, media is not None)
        q_mia, lunga = quota_mia(p, f5.index, media)
        mix = 0.8 * f5 + 0.2 * q_mia
        out[n] = {"diff_quota_prova_contro_mia": float((q_prova - q_mia).abs().max()),
                  "diff_miscela_salvata_contro_mia": float((salv[n].reindex(f5.index) - mix).abs().max()),
                  "settimane_lunghe": int(lunga.sum()), "mie": misure(mix),
                  "pubblicate": {k: rj["misure"][n][k] for k in ("annuo_composto", "sharpe_52", "discesa_max")},
                  "condizioni_mie": condizioni(f5, mix, q_mia, gruppi_mov(p, f5.index))}
    out["F5"] = misure(f5)
    out["quota_A"] = misure(quota_mia(p, f5.index)[0])
    out["quota_B"] = misure(quota_mia(p, f5.index, q5.MEDIA)[0])
    salva("rifai", out)
    log(json.dumps({n: {k: out[n][k] for k in ("diff_quota_prova_contro_mia", "diff_miscela_salvata_contro_mia")} for n in ("A", "B")}))


def parte_dati():
    f5, p = base()
    b = btc(p)
    t0 = int(p["t0"])
    i0, i1 = int(f5.index[0]) - t0 - 101, int(f5.index[-1]) - t0 + 7
    rng = slice(i0, i1 + 1)
    out = {"giorni_controllati": f"{sc.data(i0 + t0)}..{sc.data(i1 + t0)}", "n_giorni": i1 - i0 + 1}
    for k in ("open", "high", "low", "close", "quote_volume", "funding"):
        out[f"mancanti_{k}"] = int((~np.isfinite(b[k][rng])).sum())
    out["volume_zero"] = int((np.nan_to_num(b["quote_volume"][rng]) == 0).sum())
    out["funding_stimato_nel_periodo"] = int(np.nan_to_num(b["funding_stimato"][rng]).astype(bool).sum())
    o, h, l, c = (b[k][rng] for k in ("open", "high", "low", "close"))
    out["candele_incoerenti"] = int(((h < np.maximum(o, c) - 1e-9) | (l > np.minimum(o, c) + 1e-9)).sum())
    salto = o[1:] / c[:-1] - 1
    out["salto_apertura_max"] = float(np.abs(salto).max())
    out["giorni_salto_oltre_0_5pc"] = [sc.data(i0 + 1 + t0 + int(j)) for j in np.flatnonzero(np.abs(salto) > 0.005)]
    r = c[1:] / c[:-1] - 1
    out["rendimento_giornaliero_min_max"] = [float(r.min()), float(r.max())]
    # candele dall'archivio: duplicati, ordine, buchi (stessa lettura di buchi_archivio.giorni_mancanti, senza il main)
    cd = sc.candele("BTCUSDT")
    cd = cd[cd.index <= vault.GIORNO_FINE]
    sel = cd[(cd.index >= i0 + t0) & (cd.index <= i1 + t0)]
    out["candele_archivio"] = {"righe": len(sel), "indice_unico": bool(sel.index.is_unique), "in_ordine": bool(sel.index.is_monotonic_increasing),
                               "giorni_mancanti": sorted(set(range(i0 + t0, i1 + t0 + 1)) - set(int(g) for g in sel.index))}
    out["pannello_uguale_archivio_close"] = float(np.nanmax(np.abs(sel["close"].to_numpy() / c[sel.index.to_numpy() - t0 - i0] - 1)))
    # funding: pannello contro regolamenti veri (archivio piu' interfaccia), e orari dei regolamenti letti dai dati
    arch, nuovi, _, _ = sc._regolamenti("BTCUSDT")
    reg = pd.concat([arch, nuovi], ignore_index=True)
    reg = reg[(reg["ts"] // 60_000 - 1) // 1440 <= vault.GIORNO_FINE]
    reg["tenuta"] = (reg["ts"].to_numpy(np.int64) // 60_000 - 1) // 1440
    reg = reg[(reg["tenuta"] >= i0 + t0) & (reg["tenuta"] <= i1 + t0)]
    ore = pd.to_datetime(reg["ts"], unit="ms", utc=True)
    out["regolamenti"] = {"n": len(reg), "minuti_ora": sorted(set((ore.dt.hour * 100 + ore.dt.minute).tolist())),
                          "per_giorno": {str(k): int(v) for k, v in reg.groupby("tenuta").size().value_counts().items()},
                          "giorni_senza": int(len(set(range(i0 + t0, i1 + t0 + 1)) - set(reg["tenuta"].tolist())))}
    vero = reg.groupby("tenuta")["tasso"].sum()
    pan_f = pd.Series(b["funding"][rng], index=np.arange(i0, i1 + 1) + t0)
    out["funding_pannello_meno_vero_max"] = float((pan_f - vero.reindex(pan_f.index).fillna(0)).abs().max())
    # lunedi' veri, settimane consecutive
    giorni_sett = pd.to_datetime(f5.index.to_numpy() * 86400, unit="s").dayofweek
    out["indici_tutti_lunedi"] = bool((giorni_sett == 0).all())
    out["passi_di_7"] = bool((np.diff(f5.index.to_numpy()) == 7).all())
    out["f5_mancanti"] = int(f5.isna().sum())
    out["funding_annuo_quota_A"] = {}
    F = np.nan_to_num(b["funding"])
    for a in (2021, 2022, 2023, 2024):
        g = [int(d) - t0 for d in f5.index if pd.Timestamp(int(d) * 86400, unit="s").year == a]
        out["funding_annuo_quota_A"][a] = float(sum(F[i + j] * b["open"][i + j] / b["open"][i] for i in g for j in range(7)))
    salva("dati", out)
    log(json.dumps({k: v for k, v in out.items() if k not in ("giorni_salto_oltre_0_5pc",)}, default=str)[:1500])


def parte_tempi():
    """Sguardo nel futuro e tempi: la media usa solo chiusure fino alla domenica (prova del taglio), entrata all'01:00 e alle 04:00
    del lunedi' con le candele orarie, decisione un giorno prima (sabato) con entrata il lunedi'."""
    f5, p = base()
    b = btc(p)
    t0 = int(p["t0"])
    out = {}
    # taglio: per ogni lunedi', interruttore calcolato su un pannello che finisce alla domenica (con dati futuri cambiati a caso)
    rng = np.random.default_rng(205)
    _, lunga = quota_mia(p, f5.index, 100)
    diverse = 0
    for k, d in enumerate(f5.index):
        i = int(d) - t0
        C = b["close"].copy()
        C[i:] = C[i:] * rng.uniform(0.5, 1.5, len(C) - i)      # tutto da lunedi' in poi rovinato
        u = i - 1
        dec = C[u] > C[u - 99:u + 1].mean()
        diverse += int(dec != lunga[k])
    out["taglio_interruttore_diverse"] = diverse
    # la domenica: l'ultimo giorno usato e' una domenica
    dom = pd.to_datetime((f5.index.to_numpy() - 1) * 86400, unit="s").dayofweek
    out["giorno_decisione_tutte_domeniche"] = bool((dom == 6).all())
    # entrata e uscita all'ora h del lunedi' (candele orarie fino al 2024)
    oh = vault.ore_sviluppo("BTCUSDT")
    out["ore"] = {}
    for h in (0, 1, 4):
        O = np.full(len(b["open"]), np.nan)
        for d in f5.index:
            for dd in (int(d), int(d) + 7):
                ora = dd * 24 + h
                if ora in oh.index:
                    O[dd - t0] = float(oh.loc[ora, "open"])
        # funding: con l'entrata alle h, il regolamento delle 00:00 del lunedi' d non si paga e quello del lunedi' dopo si paga ancora:
        # stessi regolamenti della lettura giornaliera (00:00 escluso all'entrata, incluso all'uscita) per h >= 0
        mancanti = int(sum(1 for d in f5.index if not np.isfinite(O[int(d) - t0]) or not np.isfinite(O[int(d) + 7 - t0])))
        r = {"lunedi_senza_ora": mancanti}
        for n, media in (("A", None), ("B", 100)):
            q, _ = quota_mia(p, f5.index, media, O=np.where(np.isfinite(O), O, b["open"]))
            mix = 0.8 * f5 + 0.2 * q
            m = misure(mix)
            r[n] = {"sharpe": m["sharpe"], "annuo": m["annuo"], "discesa": m["discesa"], "quota_annuo": misure(q)["annuo"]}
        out["ore"][f"{h:02d}:00"] = r
    # decisione con un giorno di anticipo (chiusura del sabato), entrata lunedi' 00:00
    for anticipo in (1, 2):
        q, lg = quota_mia(p, f5.index, 100, anticipo=anticipo)
        mix = 0.8 * f5 + 0.2 * q
        m = misure(mix)
        out[f"B_decisione_{anticipo}_giorni_prima"] = {"sharpe": m["sharpe"], "annuo": m["annuo"], "discesa": m["discesa"],
                                                       "settimane_lunghe": int(lg.sum()), "cambi_rispetto_alla_domenica": int((lg != lunga).sum())}
    salva("tempi", out)
    log(json.dumps(out)[:1500])


def parte_costi():
    """Il riporto ai pesi fra le due parti ogni lunedi' (che la serie non costa) e la parte di F5 rifatta sul capitale nuovo."""
    f5, p = base()
    out = {}
    for n, media in (("A", None), ("B", 100)):
        q, lunga = quota_mia(p, f5.index, media)
        mix = 0.8 * f5 + 0.2 * q
        f, qq, m = f5.to_numpy(), q.to_numpy(), mix.to_numpy()
        # Bitcoin: a fine settimana vale 0,2(1+q) su 1+m; il lunedi' dopo deve valere 0,2 (se lunga) o 0 (se contanti, gia' contato)
        bt = np.zeros(len(m))
        fv = np.zeros(len(m))
        for k in range(len(m) - 1):
            if lunga[k] and lunga[k + 1]:
                bt[k + 1] = abs(0.2 * (1 + m[k]) - 0.2 * (1 + qq[k])) / (1 + m[k])
            # F5: obiettivo sul capitale della miscela 0,8(1+m) invece di quello della sola F5 0,8(1+f): giro in piu' sul lordo 2
            fv[k + 1] = 2.0 * abs(0.8 * (1 + m[k]) - 0.8 * (1 + f[k])) / (1 + m[k])
        c_btc = bt * COSTO
        r = {}
        for nome, cf5 in (("f5_a_limite_0_02_piu_scarto", 0.0002 + 0.0002), ("f5_a_mercato_0_05_piu_scarto", 0.0005 + 0.0002)):
            netto = mix - c_btc - fv * cf5
            mm = misure(pd.Series(netto, index=f5.index))
            r[nome] = {"sharpe": mm["sharpe"], "annuo": mm["annuo"], "punti_annui_persi": float((c_btc + fv * cf5).mean() * 52)}
        out[n] = {"giro_btc_medio_settimana": float(bt.mean()), "giro_f5_in_piu_medio": float(fv.mean()), "con_riporto": r,
                  "senza_riporto": {"sharpe": misure(mix)["sharpe"], "annuo": misure(mix)["annuo"]}}
        # tutto riaperto ogni lunedi' (lettura opposta)
        qr, _ = quota_mia(p, f5.index, media, riapri=True)
        mm = misure(0.8 * f5 + 0.2 * qr)
        out[n]["riapre_ogni_lunedi"] = {"sharpe": mm["sharpe"], "annuo": mm["annuo"]}
        # costi doppi sulla quota (0,12% per lato)
        q2, _ = quota_mia(p, f5.index, media, costo=2 * COSTO)
        mm = misure(0.8 * f5 + 0.2 * q2)
        out[n]["costi_doppi_quota"] = {"sharpe": mm["sharpe"], "annuo": mm["annuo"]}
    salva("costi", out)
    log(json.dumps(out)[:1500])


def _prob(x: pd.Series, V: list, N: int) -> dict:
    n = te.numeri_settimana(x)
    rob = ast._robusto(x, n["settimane"], n["sharpe"], ast.RITARDI)
    pr = te.sharpe_corretto(n["sharpe"], rob["settimane_efficaci"], n["asimmetria"], n["curtosi"], V, 52, n_prove=N)
    return {"probabilita": float(pr), "t_robusto": float(rob["t"])}


def parte_sensi():
    """Quota 16-24% e media 80-120 giorni (piu' e meno 10% e 20%), con V e N fermi dell'esame della prova (voce 51)."""
    f5, p = base()
    ej = json.loads((RIS / "esame.json").read_text())
    V, N = ej["in_vigore"]["v"], ej["in_vigore"]["famiglie"]
    mov = gruppi_mov(p, f5.index)
    out = {"V_N": {"in_v": len(V), "N": N}, "controllo": {}, "griglia": {}}
    for n, media in (("A", None), ("B", 100)):
        q, _ = quota_mia(p, f5.index, media)
        out["controllo"][n] = _prob(0.8 * f5 + 0.2 * q, V, N)
    out["controllo"]["F5_sola"] = _prob(f5, V, N)
    for media in (None, 80, 90, 100, 110, 120):
        q, lg = quota_mia(p, f5.index, media)
        for w in (0.16, 0.18, 0.20, 0.22, 0.24):
            mix = (1 - w) * f5 + w * q
            m = misure(mix)
            c = condizioni(f5, mix, q, mov)
            out["griglia"][f"media_{media}_quota_{int(round(w * 100))}"] = {
                "sharpe": round(m["sharpe"], 3), "annuo": round(m["annuo"], 3), "discesa": round(m["discesa"], 3),
                "anni": m["per_anno"], "condizioni_tutte": c["tutte"], "condizioni_false": [k for k, v in c.items() if k != "tutte" and not v],
                **{k: round(v, 3) for k, v in _prob(mix, V, N).items()}}
    salva("sensi", out)
    g = out["griglia"]
    log("controllo", out["controllo"])
    for k in g:
        log(k, g[k]["sharpe"], g[k]["annuo"], g[k]["discesa"], g[k]["probabilita"], g[k]["condizioni_false"])


def parte_esame():
    """L'esame rifatto come nella prova (mazzo tagliato al 2024), con la famiglia della candidata dentro V (voce 50) e F5 da sola."""
    f5, p = base()
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ULTIMO] for k, s in serie_m.items()}
    out = {}
    nuove = {}
    for n, media in (("A", None), ("B", 100)):
        q, _ = quota_mia(p, f5.index, media)
        nuove[f"205 {n}"] = 0.8 * f5 + 0.2 * q

    def con_famiglia(nv):
        cand = {k: {**te.numeri_settimana(s), "annuo": misure(s)["annuo"], "per_anno": ast.per_anno_composto(s)} for k, s in nv.items()}
        e = ast.esame(nv, cand, base=(serie_m, soli))
        r = {}
        serie = dict(serie_m)
        serie.update({k: ast.periodo(s) for k, s in nv.items()})
        gr_b = ast._senza(e["gruppi"], serie, ast.BOCCIATE_DAL_REVISORE)
        Nf = e["in_vigore"]["famiglie"]
        for k in nv:
            c = e["candidate"][k]
            fam = next(g for g in gr_b if k in g["membri"])
            v = [g["sharpe"] for g in gr_b if g is not fam and abs(g["sharpe"] * math.sqrt(g["settimane"] / 52)) <= 3] + [fam["sharpe"]]
            v += [float(x) for x in soli if abs(float(x) * math.sqrt(getattr(x, "settimane", 300) / 52)) <= 3]
            m = c["misure"]
            pf = te.sharpe_corretto(m["sharpe"], c["in_vigore"]["settimane_efficaci"], m["asimmetria"], m["curtosi"], v, 52, n_prove=Nf)
            r[k] = {"probabilita": c["in_vigore"]["probabilita"], "t_robusto": c["in_vigore"]["t"], "esito": c["in_vigore"]["esito"],
                    "regola_fino_al_27_nov": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"],
                    "probabilita_famiglia_in_v": pf, "famiglia": {"membri": len(fam["membri"]), "sharpe": fam["sharpe"]},
                    "N": Nf, "in_v": e["in_vigore"]["in_v"]}
        return r

    out["miscele"] = con_famiglia(nuove)
    out["F5_sola_stesse_settimane"] = con_famiglia({"205 F5 sola": f5.copy()})
    pub = json.loads((RIS / "esame.json").read_text())["candidate"]
    out["pubblicate"] = {k: pub[k]["in_vigore"]["probabilita"] for k in pub}
    salva("esame", out)
    log(json.dumps(out, default=str)[:2000])


def parte_deriva():
    """Da dove viene il miglioramento: la quota senza la sua media (solo diversificazione), il miglioramento con il ricampionamento a
    blocchi di 4 settimane, la correlazione per anno."""
    f5, p = base()
    out = {}
    rng = np.random.default_rng(205)
    T = len(f5)
    blocchi = 4
    nrip = 5000
    starts = rng.integers(0, T - blocchi + 1, size=(nrip, int(math.ceil(T / blocchi))))
    for n, media in (("A", None), ("B", 100)):
        q, lg = quota_mia(p, f5.index, media)
        mix = 0.8 * f5 + 0.2 * q
        r = {"sharpe_mix": misure(mix)["sharpe"], "sharpe_f5": misure(f5)["sharpe"]}
        qd = q.copy()
        qd[lg] = q[lg] - q[lg].mean()                            # stessa volatilita', media zero nelle settimane lunghe
        r["quota_a_media_zero"] = {k: misure(0.8 * f5 + 0.2 * qd)[k] for k in ("sharpe", "annuo", "discesa")}
        qh = q.copy()
        qh[lg] = q[lg] - 0.5 * q[lg].mean()
        r["quota_a_meta_media"] = {k: misure(0.8 * f5 + 0.2 * qh)[k] for k in ("sharpe", "annuo", "discesa")}
        r["media_settimanale_quota_nelle_lunghe"] = float(q[lg].mean())
        # ricampionamento a blocchi della differenza di Sharpe
        fv, mv = f5.to_numpy(), mix.to_numpy()
        diffs = np.empty(nrip)
        for b_ in range(nrip):
            ii = (starts[b_][:, None] + np.arange(blocchi)[None, :]).ravel()[:T]
            a, m = fv[ii], mv[ii]
            diffs[b_] = (m.mean() / m.std(ddof=1) - a.mean() / a.std(ddof=1)) * math.sqrt(52)
        r["blocchi_4"] = {"quota_diff_sotto_zero": float((diffs <= 0).mean()), "quota_diff_sotto_0_10": float((diffs < 0.10).mean()),
                          "p5_p50_p95": [float(np.percentile(diffs, x)) for x in (5, 50, 95)]}
        anni = pd.to_datetime(f5.index.to_numpy() * 86400, unit="s").year
        r["correlazione_per_anno"] = {int(a): float(np.corrcoef(f5[anni == a], q[anni == a])[0, 1]) for a in sorted(set(anni))
                                      if q[anni == a].std() > 0}
        r["differenza_sharpe_per_anno"] = {int(a): float(te.numeri_settimana(mix[anni == a])["sharpe"] - te.numeri_settimana(f5[anni == a])["sharpe"])
                                           for a in sorted(set(anni))}
        out[n] = r
    salva("deriva", out)
    log(json.dumps(out)[:2000])


def parte_concentrazione():
    f5, p = base()
    out = {}
    mov = gruppi_mov(p, f5.index)
    for n, media in (("F5", "nessuna"), ("A", None), ("B", 100)):
        if n == "F5":
            s = f5
            q = None
        else:
            q, _ = quota_mia(p, f5.index, media)
            s = 0.8 * f5 + 0.2 * q
        v = s.sort_values(ascending=False)
        date = pd.to_datetime(s.index.to_numpy() * 86400, unit="s")
        mesi = s.groupby(date.to_period("M")).sum().sort_values(ascending=False)
        r = {"quota_5_settimane_migliori": float(v.iloc[:5].sum() / s.sum()), "quota_3_mesi_migliori": float(mesi.iloc[:3].sum() / s.sum()),
             "mesi_migliori": [str(x) for x in mesi.index[:3]], "esposizione_lorda_media": None}
        if q is not None:
            d = s - f5                                            # il contributo della quota rispetto a F5 da sola
            dv = d.sort_values(ascending=False)
            r["miglioramento_somma"] = float(d.sum())
            r["quota_del_miglioramento_5_settimane_migliori_della_differenza"] = float(dv.iloc[:5].sum() / d.sum()) if d.sum() != 0 else None
            r["settimane_lunghe"] = int((q != 0).sum())
        r["clima"] = {g: {"settimane": int(mm.sum()), "media": float(s[mm].mean()), "positive": float((s[mm] > 0).mean())}
                      for g, mm in {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "laterale": mov.abs() <= 0.05}.items()}
        out[n] = r
    salva("concentrazione", out)
    log(json.dumps(out)[:2000])


def parte_margine():
    """Perdita peggiore possibile dentro la settimana: limite prudente giorno per giorno (comprati al minimo, venduti al massimo dello
    stesso giorno, rispetto all'apertura del lunedi') per F5 al 200% e al 300% (pesi del motore della 186 sul pannello di sviluppo) e
    per la quota di Bitcoin; la miscela con F5 su 80% del capitale. Esposizione lorda."""
    from research.programma6 import ottava as ot, sesta as se, ventiquattresima as vq
    f5, p = base()
    t0 = int(p["t0"])
    ps = te.pannello_settimane(p, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - t0
    sig = ot.sigma_30(p, lun)
    S7 = se.funding_7(p, lun)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    righe = {int(d): k for k, d in enumerate(ps["lunedi"])}
    O, H, L = p["open"], p["high"], p["low"]
    col = list(p["simboli"]).index("BTCUSDT")
    peggio = []
    for d in f5.index:
        k = righe[int(d)]
        i = int(d) - t0
        w = W[k]
        nz = np.flatnonzero(w != 0)
        o = O[i, nz]
        f5_g, btc_g = [], []
        for j in range(7):
            lo, hi = L[i + j, nz], H[i + j, nz]
            avv = np.where(w[nz] > 0, lo, hi)
            avv = np.where(np.isfinite(avv), avv, o)
            f5_g.append(float(np.sum(w[nz] * (avv / o - 1))))
            btc_g.append(float(L[i + j, col] / O[i, col] - 1))
        peggio.append((int(d), min(f5_g), min(btc_g), min(0.8 * a + 0.2 * b_ for a, b_ in zip(f5_g, btc_g)),
                       min(0.8 * 1.5 * a + 0.2 * b_ for a, b_ in zip(f5_g, btc_g)), float(np.abs(w).sum()), float(w[col]) if col in nz else 0.0))
    df = pd.DataFrame(peggio, columns=["lunedi", "f5_200", "btc", "mix_200", "mix_300", "lordo_f5", "peso_btc_in_f5"]).set_index("lunedi")
    out = {"controllo_pesi_lordo_medio": float(df["lordo_f5"].mean()),
           "f5_200_peggiore": float(df["f5_200"].min()), "f5_200_peggiore_lunedi": sc.data(int(df["f5_200"].idxmin())),
           "f5_300_peggiore": float(1.5 * df["f5_200"].min()),
           "btc_peggiore": float(df["btc"].min()), "btc_peggiore_lunedi": sc.data(int(df["btc"].idxmin())),
           "mix_200_peggiore": float(df["mix_200"].min()), "mix_200_peggiore_lunedi": sc.data(int(df["mix_200"].idxmin())),
           "mix_300_peggiore": float(df["mix_300"].min()), "mix_300_peggiore_lunedi": sc.data(int(df["mix_300"].idxmin())),
           "lordo_mix_200": 0.8 * 2 + 0.2, "lordo_mix_300": 0.8 * 3 + 0.2,
           "settimane_btc_in_f5": int((df["peso_btc_in_f5"] != 0).sum()),
           "peso_btc_in_f5_min_max": [float(df["peso_btc_in_f5"].min()), float(df["peso_btc_in_f5"].max())],
           "settimane_f5_vende_btc": int((df["peso_btc_in_f5"] < 0).sum()),
           "nota": "limite prudente: ogni moneta al suo peggio dello stesso giorno insieme (piu' severo del reale); serie settimanale "
                   "e liquidazione non modellate nella prova"}
    # la serie di F5 della 186 rifatta da questi pesi? solo il controllo del lordo (2,0 = 200%)
    salva("margine", out)
    log(json.dumps(out)[:1500])


PARTI = {k[6:]: v for k, v in globals().items() if k.startswith("parte_")}

if __name__ == "__main__":
    for a in sys.argv[1:]:
        PARTI[a]()
