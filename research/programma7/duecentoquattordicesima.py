"""Prova 214 (DUECENTOQUATTORDICESIMA.md, regole 0894470): il momento dei fattori. 24 regole semplici fra monete, il segno di ciascuna
deciso dal suo andamento delle ultime L settimane. A (L=8), B (L=26), C (solo la parte lunga di A). Solo sviluppo (research/VAULT.md).
Tutte le varianti, F5 ricalcolata e la miscela si giudicano sulle STESSE settimane: dal primo lunedi' in cui B ha 26 settimane valide.
Uso: python3 -m research.programma7.duecentoquattordicesima [cancello|prova]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquattordicesima"
SEME = 214
ID = "duecentoquattordicesima"
N_GIRI = 200
MIN_UNIV = 30
NF = 24
NOMI_F = ["rend1", "rend7", "rend28", "rend90", "rend28_meno7", "su_max90", "su_min90", "su_media50", "vol30", "vol90", "asimm90", "escurs7", "escurs30",
          "logvol30", "vol7_su_30", "acq7", "acq30", "beta90", "volprop90", "corr90", "disc30", "giorni_pos28", "illiq30", "logeta"]


def anni_di(idx):
    return pd.to_datetime(np.asarray(idx) * 86400, unit="s").year


def prepara():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    ct = np.where(np.isfinite(sig), -S7, np.nan)
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    return pan, ps, ctx, sig, S7, lun, se, sc, te


def _std(x):
    n = np.isfinite(x).sum(axis=0)
    with np.errstate(all="ignore"):
        s = np.nanstd(x, axis=0, ddof=1)
    return s, n


def fattori_lunedi(pan, m, jb, r, primo):
    """Matrice (24, S) dei fattori del lunedi' di indice m: solo dati fino alla domenica m-1. Dato mancante = NaN."""
    C, H, L, V, TB = pan["close"], pan["high"], pan["low"], pan["quote_volume"], pan["taker_buy_quote_volume"]
    S = C.shape[1]
    out = np.full((NF, S), np.nan)
    c1 = C[m - 1]
    with np.errstate(all="ignore"):
        out[0] = C[m - 1] / C[m - 2] - 1
        out[1] = C[m - 1] / C[m - 8] - 1
        out[2] = C[m - 1] / C[m - 29] - 1
        out[3] = C[m - 1] / C[m - 91] - 1
        out[4] = out[2] - out[1]
        out[5] = c1 / np.nanmax(np.where(np.isfinite(H[m - 90:m]), H[m - 90:m], -np.inf), axis=0)
        out[6] = c1 / np.nanmin(np.where(np.isfinite(L[m - 90:m]), L[m - 90:m], np.inf), axis=0)
        out[7] = c1 / np.nanmean(C[m - 50:m], axis=0)
        for fi, n in ((8, 30), (9, 90)):
            s, k = _std(r[m - n:m])
            out[fi] = np.where(k >= 0.8 * n, s, np.nan)
        r90 = r[m - 90:m]
        k90 = np.isfinite(r90).sum(axis=0)
        mu = np.nanmean(r90, axis=0)
        s2 = np.nanmean((r90 - mu) ** 2, axis=0)
        m3 = np.nanmean((r90 - mu) ** 3, axis=0)
        out[10] = np.where(k90 >= 72, m3 / s2 ** 1.5, np.nan)
        esc = (H - L) / C
        for fi, n in ((11, 7), (12, 30)):
            k = np.isfinite(esc[m - n:m]).sum(axis=0)
            out[fi] = np.where(k >= 0.8 * n, np.nanmean(esc[m - n:m], axis=0), np.nan)
        v30 = V[m - 30:m]
        k = np.isfinite(v30).sum(axis=0)
        vm30 = np.nanmean(v30, axis=0)
        out[13] = np.where((k >= 24) & (vm30 > 0), np.log(vm30), np.nan)
        vm7 = np.nanmean(V[m - 7:m], axis=0)
        out[14] = np.where((k >= 24) & (np.isfinite(V[m - 7:m]).sum(axis=0) >= 6), vm7 / vm30, np.nan)
        for fi, n in ((15, 7), (16, 30)):
            vs = np.nansum(V[m - n:m], axis=0)
            kk = np.isfinite(V[m - n:m]).sum(axis=0)
            out[fi] = np.where((kk >= 0.8 * n) & (vs > 0), np.nansum(TB[m - n:m], axis=0) / vs, np.nan)
        rb = r[m - 90:m, jb][:, None]
        ok = np.isfinite(r90) & np.isfinite(rb)
        nn = ok.sum(axis=0)
        x = np.where(ok, rb, np.nan)
        y = np.where(ok, r90, np.nan)
        mx, my = np.nanmean(x, axis=0), np.nanmean(y, axis=0)
        cov = np.nanmean((x - mx) * (y - my), axis=0)
        vx, vy = np.nanmean((x - mx) ** 2, axis=0), np.nanmean((y - my) ** 2, axis=0)
        beta = cov / vx
        res = y - my - beta * (x - mx)
        sres = np.sqrt(np.nansum(res ** 2, axis=0) / (nn - 1))
        g = nn >= 72
        out[17] = np.where(g, beta, np.nan)
        out[18] = np.where(g, sres, np.nan)
        out[19] = np.where(g, cov / np.sqrt(vx * vy), np.nan)
        cc = C[m - 30:m]
        cm = np.maximum.accumulate(np.where(np.isfinite(cc), cc, -np.inf), axis=0)
        dd = np.where(np.isfinite(cc), cc / cm - 1, np.nan)
        out[20] = np.where(np.isfinite(cc).sum(axis=0) >= 24, np.nanmin(dd, axis=0), np.nan)
        r28 = r[m - 28:m]
        k = np.isfinite(r28).sum(axis=0)
        out[21] = np.where(k >= 22, np.nansum(r28 > 0, axis=0) / k, np.nan)
        ill = np.abs(r[m - 30:m]) / V[m - 30:m]
        k = np.isfinite(ill).sum(axis=0)
        out[22] = np.where(k >= 24, np.nanmean(ill, axis=0), np.nan)
        et = np.minimum(m - primo, 1095)
        out[23] = np.where(m - primo >= 1, np.log(np.maximum(et, 1)), np.nan)
    out[~np.isfinite(out)] = np.nan
    return out


def portafogli_fattori(pan, ps, sig, lun, valido):
    """WF (NF, K, S) pesi con segno di ogni fattore; FR (NF, K) rendimento settimanale (lungo-corto, prezzo meno funding, senza costi)."""
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = np.vstack([np.full((1, C.shape[1]), np.nan), C[1:] / C[:-1] - 1])
    ok = np.isfinite(C)
    primo = np.where(ok.any(axis=0), ok.argmax(axis=0), C.shape[0])
    jb = ps["simboli"].index("BTCUSDT")
    K, S = len(lun), C.shape[1]
    WF = np.zeros((NF, K, S))
    FR = np.full((NF, K), np.nan)
    R0, F0 = np.nan_to_num(ps["R"]), np.nan_to_num(ps["F"])
    ordine_simboli = np.argsort(np.array(ps["simboli"]), kind="stable")
    rango_simbolo = np.empty(S, int)
    rango_simbolo[ordine_simboli] = np.arange(S)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for k in range(K):
            if not valido[k]:
                continue
            m = int(lun[k])
            X = fattori_lunedi(pan, m, jb, r, primo)
            base = ps["U"][k] & np.isfinite(sig[k]) & (sig[k] > 0)
            for f in range(NF):
                idx = np.flatnonzero(base & np.isfinite(X[f]))
                n = len(idx)
                q = int(np.floor(0.2 * n))
                if q < 1:
                    continue
                o = idx[np.lexsort((rango_simbolo[idx], X[f, idx]))]     # valore crescente, a parita' l'ordine dei simboli
                corti, lunghi = o[:q], o[-q:]
                for lato, sg in ((lunghi, 1.0), (corti, -1.0)):
                    inv = 1.0 / sig[k, lato]
                    WF[f, k, lato] = sg * inv / inv.sum()
                FR[f, k] = float((WF[f, k] * (R0[k] - F0[k])).sum())
    return WF, FR


def segni(FR, valido, L):
    """SG[k, f] in {-1,0,+1}: segno della media del rendimento del fattore sulle L settimane finite prima di k (tutte valide). Altrimenti NaN."""
    K = FR.shape[1]
    SG = np.full((K, NF), np.nan)
    for k in range(L, K):
        if not valido[k] or not valido[k - L:k].all():
            continue
        mu = np.nanmean(FR[:, k - L:k], axis=1)
        SG[k] = np.sign(mu)
    return SG


def pesi_da_segni(WF, SG, righe_ok):
    """Portafoglio finale: media sui fattori in gioco di s_f x w_f, lordo riportato a 2 con scala al massimo 3. Zero fuori da righe_ok."""
    K, S = SG.shape[0], WF.shape[2]
    W = np.zeros((K, S))
    for k in np.flatnonzero(righe_ok):
        s = SG[k]
        if not np.isfinite(s).all():
            continue
        gioco = s != 0
        if not gioco.any():
            continue
        raw = (s[gioco, None] * WF[gioco, k]).sum(axis=0) / gioco.sum()
        lordo = np.abs(raw).sum()
        if lordo > 0:
            W[k] = raw * min(2.0 / lordo, 3.0)
    return W


def parte_lunga(W):
    out = np.where(W > 0, W, 0.0)
    tot = out.sum(axis=1, keepdims=True)
    return np.where(tot > 0, out / np.where(tot > 0, tot, 1), 0.0)


def main(modo: str) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    K, S = len(lun_all), len(ps["simboli"])
    nmon = (ps["U"] & np.isfinite(sig) & (sig > 0)).sum(axis=1)
    valido = nmon >= MIN_UNIV
    saltati = [int(lun_all[k]) for k in range(K) if (not valido[k]) and lun_all[k] >= se.INIZIO]
    ultimo_k = int(np.flatnonzero(lun_all + 6 <= vault.GIORNO_FINE)[-1])
    kj = next(k for k in range(26, K) if valido[k] and valido[k - 26:k].all())
    righe = np.arange(kj, ultimo_k + 1)
    assert int(lun_all[righe[-1]]) + 6 <= vault.GIORNO_FINE and valido[righe].all()
    righe_ok = np.zeros(K, bool)
    righe_ok[righe] = True
    lg = lun_all[righe]
    anni_tot = len(righe) * 7 / 365.25
    an = anni_di(lg)
    WF, FR = portafogli_fattori(pan, ps, sig, lun, valido)
    log(f"[fattori] {time.time()-t0:.0f}s; lunedi' saltati dal 4 gen 2021 (meno di {MIN_UNIV} monete): {saltati}; prima settimana giudicata riga {kj} giorno {int(lun_all[kj])}, settimane {len(righe)}")
    SA, SB = segni(FR, valido, 8), segni(FR, valido, 26)
    WA = pesi_da_segni(WF, SA, righe_ok)
    WB = pesi_da_segni(WF, SB, righe_ok)
    WC = parte_lunga(WA)
    W5 = np.where(righe_ok[:, None], ctx["W5"], 0.0)
    Wpiu = pesi_da_segni(WF, np.where(righe_ok[:, None], 1.0, np.nan) * np.ones((K, NF)), righe_ok)
    Wmeno = pesi_da_segni(WF, np.where(righe_ok[:, None], -1.0, np.nan) * np.ones((K, NF)), righe_ok)
    W = {"F5": W5, "A": WA, "B": WB, "C": WC}
    # ---------- cancello 0 ----------
    U_ = ps["U"]
    canc = {"settimane_giudicate": len(righe), "prima_riga": int(kj), "primo_lunedi_giorni": int(lun_all[kj]), "lunedi_saltati_dal_2021": saltati,
            "settimane_con_pesi": {n: int(((W[n][righe] != 0).any(axis=1)).sum()) for n in ("A", "B", "C")}}
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    canc["F5"] = {"giro_medio_peso": float(giro(W5).mean()), "monete_lungo": float((W5[righe] > 0).sum(axis=1).mean()), "monete_corto": float((W5[righe] < 0).sum(axis=1).mean())}
    for n, SG in (("A", SA), ("B", SB)):
        d = np.array([(SG[k] != SG[k - 1]).sum() for k in righe])      # i segni di k-1 esistono perche' k-1 >= kj-1 e kj-1 ha L settimane
        ok_prev = np.array([np.isfinite(SG[k - 1]).all() for k in righe])
        canc[n] = {"cambi_di_segno_a_settimana_su_24": float(d[ok_prev].mean()) if ok_prev.any() else None,
                   "settimane_con_segni_precedenti": int(ok_prev.sum()),
                   "quota_segni_positivi": float((SG[righe] > 0).mean())}
    for n in ("A", "B", "C"):
        Wn = W[n]
        stesso, comune, rho, rho_nz = [], [], [], []
        for k in righe:
            v = Wn[k] != 0
            if not v.any():
                continue
            f = W5[k] != 0
            stesso.append(float((np.sign(Wn[k, v]) == np.sign(W5[k, v]))[f[v]].sum() / v.sum()))
            both = v & f
            if both.any():
                comune.append(float((np.sign(Wn[k, both]) == np.sign(W5[k, both])).mean()))
            u = np.flatnonzero(U_[k] & np.isfinite(S7[k]))
            rho.append(float(pd.Series(Wn[k, u]).corr(pd.Series(-S7[k, u]), method="spearman")))
            un = np.flatnonzero(v & np.isfinite(S7[k]))
            if len(un) > 3:
                rho_nz.append(float(pd.Series(Wn[k, un]).corr(pd.Series(-S7[k, un]), method="spearman")))
        canc.setdefault(n, {})
        canc[n] |= {"quota_stesso_lato_di_F5": float(np.nanmean(stesso)), "quota_stesso_lato_fra_monete_in_comune": float(np.nanmean(comune)) if comune else None,
                    "corr_rango_con_segnale_F5_universo": float(np.nanmean(rho)), "corr_rango_con_segnale_F5_solo_monete_tenute": float(np.nanmean(rho_nz)) if rho_nz else None,
                    "monete_lungo": float((Wn[righe] > 0).sum(axis=1).mean()), "monete_corto": float((Wn[righe] < 0).sum(axis=1).mean()),
                    "giro_medio_peso": float(giro(Wn).mean()), "lordo_medio": float(np.abs(Wn[righe]).sum(axis=1).mean())}
        c = canc[n]
        ferma = []
        if c["quota_stesso_lato_di_F5"] > 0.35:
            ferma.append("stesso lato sopra 35%")
        if c["corr_rango_con_segnale_F5_universo"] < -0.3 or c["corr_rango_con_segnale_F5_universo"] > 0.5:
            ferma.append("correlazione di rango fuori da -0,3..+0,5")
        if n in ("A", "B") and c["cambi_di_segno_a_settimana_su_24"] is not None and c["cambi_di_segno_a_settimana_su_24"] < 1:
            ferma.append("meno di 1 cambio di segno su 24 a settimana: portafoglio fisso (si scrive)")
        c["motivi_di_stop"] = ferma
        c["passa"] = not any(m_ for m_ in ferma if not m_.startswith("meno di 1"))
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    np.savez_compressed(RIS / "segni_fattori_A_B.npz", giorno=lg, A=SA[righe].astype(np.int8), B=SB[righe].astype(np.int8), nomi=np.array(NOMI_F))
    log("[cancello 0] " + json.dumps({n: {k_: (round(v_, 3) if isinstance(v_, float) else v_) for k_, v_ in canc[n].items()} for n in ("A", "B", "C")}, default=b.conv)[:1500])
    if modo == "cancello":
        return 0
    # ---------- conto ----------
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    pc = {"esposizione": "200% (ogni lato 100%)", "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": f"giudicato dal giorno {int(lg[0])} (sviluppo)"}
    par = {"F5": pc | {"pesi": "F5 inverso volatilita 30 giorni"},
           "A": pc | {"fattori": NF, "L": 8, "quantile": 0.2}, "B": pc | {"fattori": NF, "L": 26, "quantile": 0.2},
           "C": {"esposizione": "100% solo acquisto", "pesi": "parte lunga di A a somma 1", "periodo": pc["periodo"]},
           "sempre_piu": pc | {"nota": "24 fattori sempre col segno +"}, "sempre_meno": pc | {"nota": "24 fattori sempre col segno -"}}
    Wtutti = {"F5": W5, "A": WA, "B": WB, "C": WC, "sempre_piu": Wpiu, "sempre_meno": Wmeno}
    ser, info, contod = {}, {}, {}
    for nome, Wm in Wtutti.items():
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            d = d.loc[d.index.isin(lg)].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{'riferimento' if nome == 'F5' else nome}.csv.gz")
            ser[nome], contod[nome] = x, d
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- controlli contro il caso: segni a caso ogni lunedi' ----------
    sh_full, sh_lung = [], []
    tv = time.time()
    tutte = np.ones(K, bool)
    for i in range(N_GIRI):
        rng = np.random.default_rng(SEME + i)
        SGr = np.where(righe_ok[:, None], rng.choice([-1.0, 1.0], size=(K, NF)), np.nan)
        Wr = pesi_da_segni(WF, SGr, righe_ok)
        for lista, Wm in ((sh_full, Wr), (sh_lung, parte_lunga(Wr))):
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            lista.append(float(te.numeri_settimana(d.loc[d.index.isin(lg)]["netto"])["sharpe"]))
        if i % 20 == 19:
            log(f"[controlli] {i + 1}/{N_GIRI} {time.time() - tv:.0f}s")
    mesc = {}
    for nome, sh, rif in (("A", sh_full, "A"), ("B", sh_full, "B"), ("C", sh_lung, "C")):
        a = np.array(sh)
        s = info[rif]["sharpe_52"]
        mesc[nome] = {"media": float(a.mean()), "p50": float(np.percentile(a, 50)), "p95": float(np.percentile(a, 95)), "massimo": float(a.max()),
                      "percentile_della_variante": float((a < s).mean() * 100), "sharpe_variante": s, "sharpe_controlli": a.tolist()}
    (RIS / "controlli.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    nomi_es = ("A", "B", "C", "F5")
    ex = ast.esame({f"214 {n}": ser[n] for n in nomi_es}, {f"214 {n}": mis(n) for n in nomi_es}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    iv = {n: ex["candidate"][f"214 {n}"]["in_vigore"] for n in nomi_es}
    # ---------- confronti ----------
    rif = ser["F5"]
    btc = ps["R"][righe, ps["simboli"].index("BTCUSDT")]
    altre = {}
    for p, f in (("184A", "risultati_centottantaquattresima/settimane_A.csv.gz"), ("184B", "risultati_centottantaquattresima/settimane_B.csv.gz"),
                 ("207A", "risultati_duecentosettesima/settimane_A.csv.gz"), ("207B", "risultati_duecentosettesima/settimane_B.csv.gz")):
        z = pd.read_csv(QUI / f, index_col=0)["netto"]
        altre[p] = z
    conf, esiti = {}, {}
    for nome in ("A", "B", "C"):
        v = ser[nome]
        mix = 0.75 * rif + 0.25 * v
        mm = misure(mix, anni_tot)
        corr_f5 = float(np.corrcoef(v.to_numpy(), rif.to_numpy())[0, 1])
        corr_alt = {p: float(pd.concat([v, z], axis=1, join="inner").corr().iloc[0, 1]) for p, z in altre.items()}
        mi, mr = info[nome], info["F5"]
        sh_ok = bool(mi["sharpe_52"] >= 0.80)
        ivn = iv[nome]
        esame_ok = bool(str(ivn["esito"]).upper().startswith("PROMETTENTE"))
        c1 = sh_ok and esame_ok
        c2 = bool(mm["sharpe_52"] >= mr["sharpe_52"] + 0.10 and mm["discesa_max"] >= mr["discesa_max"] - 0.03)
        c4 = bool(mesc[nome]["sharpe_variante"] > mesc[nome]["p95"])
        c5 = bool(canc[nome]["passa"])
        cond = {"1_sharpe_0,80_e_esame_in_vigore": c1, "2_miscela_75_25": c2, "4_sopra_p95_controlli": c4, "5_cancello0": c5}
        extra = {}
        if nome in ("A", "B"):
            cond["3_correlazione_con_F5_max_0,3"] = bool(corr_f5 <= 0.3)
        else:
            dif = (v - btc).to_numpy()
            X = np.column_stack([np.ones(len(btc)), btc])
            y = v.to_numpy()
            beta = np.linalg.lstsq(X, y, rcond=None)[0]
            u = y - X @ beta
            # t robusto (Newey-West 4 ritardi) del termine costante
            n_ = len(y)
            XtXi = np.linalg.inv(X.T @ X)
            Sg = (X * u[:, None]).T @ (X * u[:, None])
            for l in range(1, 5):
                G = (X[l:] * u[l:, None]).T @ (X[:-l] * u[:-l, None])
                Sg += (1 - l / 5) * (G + G.T)
            cov = XtXi @ Sg @ XtXi
            t_alfa = float(beta[0] / np.sqrt(cov[0, 0]))
            t_dif = nw_t(dif)
            extra = {"media_settimanale_C_meno_BTC": float(dif.mean()), "t_robusto_C_meno_BTC": t_dif, "alfa_settimanale": float(beta[0]), "beta_su_BTC": float(beta[1]),
                     "t_robusto_alfa": t_alfa}
            cond["mercato_fermo_media_positiva_t_2"] = bool(dif.mean() > 0 and t_dif >= 2)
            cond["mercato_fermo_alfa_positivo_t_2"] = bool(beta[0] > 0 and t_alfa >= 2)
        conf[nome] = {"condizioni": cond, "promettente": bool(all(cond.values())), "sharpe_da_sola_ok": sh_ok, "esame_in_vigore": {k: ivn[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
                      "miscela_75_25": {k: mm[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")},
                      "correlazione_con_F5": corr_f5, "correlazione_con_184_207": corr_alt, "percentile_controlli": mesc[nome]["percentile_della_variante"], **extra}
        esiti[nome] = "promettente" if conf[nome]["promettente"] else "non promettente"
    conf["F5"] = {"esame_in_vigore": {k: iv["F5"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}}
    for nome in ("sempre_piu", "sempre_meno"):
        conf[nome] = {"correlazione_con_F5": float(np.corrcoef(ser[nome], rif)[0, 1])}
    for nome in Wtutti:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome in ("A", "B", "C"):
            mreg |= {"esame_in_vigore": {k: iv[nome][k] for k in ("esito", "probabilita", "t")}, "condizioni": conf[nome]["condizioni"], "percentile_controlli": mesc[nome]["percentile_della_variante"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo; settimane giudicate uguali per tutte", seme=SEME, commit=cm)
    prove.registra(ID, "controlli_segni_a_caso", {"giri": N_GIRI, "semi": f"{SEME}+i"}, scala, len(righe),
                   {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}, "riferimento", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": conf, "esiti": esiti,
                                                     "controlli": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}}, indent=1, default=b.conv))
    for nome in ("A", "B", "C"):
        c = conf[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} perc {c['percentile_controlli']:.0f} corrF5 {c['correlazione_con_F5']:.2f} esame p {c['esame_in_vigore']['probabilita']:.2f} t {c['esame_in_vigore']['t']:.2f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
