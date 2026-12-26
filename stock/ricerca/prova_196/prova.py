"""Prova 196 (REGOLE.md, AMBIGUITA.md): le 4 versioni, l'esame, le 5 condizioni, i 200 rimescolati e le voci «Si riportano».
Uso: python3 -m stock.ricerca.prova_196.prova"""
import csv, hashlib, json, traceback
from datetime import datetime, timezone
from pathlib import Path
import joblib, numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_196 import dati as P
from stock.ricerca.prova_196 import modello as M

Q = Path("/home/user/agentic_trading_system/stock/ricerca/prova_196"); D = P.D
CAPITALE, SEC, C_SPY, C_ALTE, C_BASSE, C_ALTA = 10_000.0, 0.0000206, 0.0001, 0.0002, 0.0005, 0.0015
VERSIONI = {"V0": dict(modello="tutto", n=100, uscita=200, w=0.5), "V1": dict(modello="tutto", n=50, uscita=100, w=0.5),
            "V2": dict(modello="tutto", n=100, uscita=200, w=1.0), "V3": dict(modello="prezzi", n=100, uscita=200, w=0.5)}
GIRI, SEME = 200, 196


def simula(giorni, ret, ultimo, spy_r, dec, punti, n=100, uscita=200, w=0.5, alta=False, base=False, spese=True):
    """giorni: sedute dalla prima decisione; ret[t, j] rendimento del titolo; ultimo[j] ultima seduta con prezzo (posizione in `giorni`);
    dec[t] = dict(col, top, grandi) per i giorni di decisione; punti[t] punteggi nello stesso ordine."""
    pos = np.zeros(ret.shape[1]); grande = np.zeros(ret.shape[1], bool); spy = 0.0; cassa = CAPITALE
    V = np.empty(len(giorni)); contrib = np.zeros((len(giorni), 2)); nuovi = []; usciti = 0; quanti = np.zeros(len(giorni))
    prima = CAPITALE
    for t in range(len(giorni)):
        if t:
            g = pos * ret[t]
            contrib[t] = g[grande].sum() / prima, g[~grande].sum() / prima
            pos += g; spy *= 1 + spy_r[t]
            morti = np.flatnonzero((pos > 0) & (ultimo < t))
            if len(morti):                                          # uscito dalla borsa: venduto all'ultimo prezzo
                c = (C_ALTA if alta else C_BASSE) if spese else 0.0
                cassa += pos[morti].sum() * (1 - c - (SEC if spese else 0.0)); pos[morti] = 0; usciti += len(morti)
        if t in dec:
            d = dec[t]; col = d["col"]; tot = cassa + pos.sum() + spy
            tenuti = np.flatnonzero(pos > 0)
            obiettivo = np.zeros_like(pos)
            if base:
                obiettivo[col] = w * tot / len(col)
            else:
                ordine = col[np.argsort(-punti[t], kind="stable")]
                primi = set(ordine[:uscita].tolist())
                resta = [j for j in tenuti.tolist() if j in primi]
                gia = set(resta); entra = []
                for j in ordine.tolist():
                    if len(resta) + len(entra) >= n:
                        break
                    if j not in gia:
                        entra.append(j)
                quota = w * tot / n
                obiettivo[entra] = quota
                if resta:                                            # i tenuti scalati tutti dello stesso fattore
                    obiettivo[resta] = pos[resta] * (w * tot - quota * len(entra)) / pos[resta].sum()
                nuovi.append(len(entra))
            costo_t = np.full(len(pos), C_BASSE); costo_t[col[d["top"]]] = C_ALTE
            if alta:
                costo_t[:] = C_ALTA
            delta = obiettivo - pos; spy_obiettivo = (1 - w) * tot; ds = spy_obiettivo - spy
            costo = 0.0
            if spese:
                costo = float((np.abs(delta) * costo_t).sum() + np.clip(-delta, 0, None).sum() * SEC + abs(ds) * C_SPY + max(-ds, 0) * SEC)
            f = (tot - costo) / tot
            pos = obiettivo * f; spy = spy_obiettivo * f
            cassa = max(tot - costo - pos.sum() - spy, 0.0)          # solo se non ci sono abbastanza titoli
            grande = np.zeros(len(pos), bool); grande[col[d["grandi"]]] = True
        V[t] = cassa + pos.sum() + spy
        quanti[t] = int((pos > 0).sum())
        prima = V[t]
    x = V[1:] / np.r_[CAPITALE, V[1:-1]] - 1
    idx = giorni[1:]
    return dict(x=pd.Series(x, index=idx), contrib=pd.DataFrame(contrib[1:], index=idx, columns=["grandi", "medi"]), nuovi=nuovi, usciti=usciti, quanti=quanti, finale=float(V[-1]))


def comp(x): return float((1 + x).prod() - 1)


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def valuta(x, xa, spy_r, base, cont, sh) -> dict:
    ex = E.esame(x, spy_r, contanti=cont, sharpe_versioni=sh, n_versioni=4)
    d = x - spy_r
    ed = E.esame(d, sharpe_versioni=SH_DIFF, n_versioni=4)
    eb = E.esame(x, base, contanti=cont, sharpe_versioni=sh, n_versioni=4)
    m, iv = ex["misure"], ex["in_vigore"]
    dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]; dentro = dentro if len(dentro) >= 2 else sh
    sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
    p_a = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C.soglia_sharpe(dentro, 4))
    anni = x.groupby(x.index.year).apply(comp) - spy_r.groupby(spy_r.index.year).apply(comp)
    no20 = x.index.year != 2020
    r = dict(annuo=annuo(x), annuo_spy=annuo(spy_r), annuo_base=annuo(base), discesa=discesa(x), discesa_spy=discesa(spy_r), discesa_base=discesa(base),
             in_piu_spy=annuo(x) - annuo(spy_r), in_piu_base=annuo(x) - annuo(base), in_piu_base_media=float((x - base).mean() * 252),
             anni_sopra=int((anni > 0).sum()), in_piu_senza_2020=annuo(x[no20]) - annuo(spy_r[no20]),
             sharpe_oltre_contanti=m["sharpe"], sharpe_spy=sh_spy, sharpe_base=eb["confronto_spy"]["misure"]["sharpe"],
             prob_sharpe_con_sconto=p_a, prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
             prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], prob_battere_base_senza_sconto=eb["confronto_spy"]["probabilita_di_battere_lo_spy"],
             prob_differenza_base=E.esame(x - base, sharpe_versioni=SH_DIFF_B, n_versioni=4)["esame"]["sconto"]["probabilita"],
             t_robusto=iv["t_robusto"], t_differenza=ed["in_vigore"]["t_robusto"], beta=float(np.cov(x, spy_r)[0, 1] / spy_r.var()),
             annuo_015=annuo(xa), discesa_015=discesa(xa), giorni=len(x),
             esame_intero_spy=ex["esame"]["passa_esame_e_confronto"], motivi_spy="; ".join(ex["esame"]["motivi"]),
             esame_intero_base=eb["esame"]["passa_esame_e_confronto"], motivi_base="; ".join(eb["esame"]["motivi"]))
    r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]) + 1e-9)
    r["c2"] = bool(r["anni_sopra"] >= 4 and r["in_piu_senza_2020"] > 0)
    r["c3"] = bool(min(r["prob_sharpe_con_sconto"], r["prob_differenza_con_sconto"]) >= 0.80)
    r["c4"] = bool(r["in_piu_base"] >= 0.02 and r["in_piu_base_media"] >= 0.02)
    r["c5"] = bool(r["annuo_015"] > r["annuo_spy"] and abs(r["discesa_015"]) <= abs(r["discesa_spy"]) + 1e-9)
    r["passa"] = all(r[f"c{i}"] for i in range(1, 6))
    return r


def registra(v, mis, esito, note, giorni="", operazioni=""):
    f = Q / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((Q / n).read_bytes() for n in ("scarica.py", "dati.py", "modello.py", "prova.py"))).hexdigest()[:10]
    regole = hashlib.sha1((Q / "REGOLE.md").read_bytes()).hexdigest()[:10]
    par = {**VERSIONI.get(v, VERSIONI["V0"]), "spese": [C_ALTE, C_BASSE, C_SPY, SEC]}
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "196", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "1 mese",
                    regole, codice, f"semi modello 1-5; rimescolati {SEME}" , giorni, operazioni,
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items() if not k.startswith("motivi")}), esito, note])


def prepara():
    u = pd.read_parquet(D / "tavola.parquet", columns=["g", "sim", "grandi", "scambi", "y"])
    pz = pd.read_parquet(D / "punteggi.parquet")
    C0 = pd.read_parquet(D / "barre_C.parquet")
    s = P.spy()
    cal = s.index
    dec_g = M.decisioni(cal)
    inizio = cal.get_loc(dec_g[0])
    giorni = cal[inizio:]
    Cf = C0.ffill()
    ret = np.nan_to_num((Cf / Cf.shift(1) - 1).to_numpy()[inizio:])
    valido = C0.notna().to_numpy()
    ultimo = len(cal) - 1 - np.argmax(valido[::-1], axis=0) - inizio
    spy_r = np.nan_to_num(s.Close.pct_change().to_numpy()[inizio:])
    pz = pz.merge(u[["g", "sim", "scambi", "y"]], on=["g", "sim"], how="left")
    dec, punti = {}, {"tutto": {}, "prezzi": {}}
    for g in dec_g:
        r = pz[pz.g == g].sort_values("sim")
        t = giorni.get_loc(g)
        col = C0.columns.get_indexer(r.sim)
        assert (col >= 0).all() and len(r) > 1000
        top = np.zeros(len(r), bool); top[np.argsort(-np.nan_to_num(r.scambi.to_numpy(), nan=-1), kind="stable")[:100]] = True
        dec[t] = dict(col=col, top=top, grandi=r.grandi.to_numpy(), g=g)
        for k in punti:
            punti[k][t] = r[k].to_numpy()
    assert giorni.max() <= vault.FINE_SVILUPPO
    return dict(giorni=giorni, ret=ret, ultimo=ultimo, spy_r=spy_r, dec=dec), punti, C0


def correlazioni(m, punti, C0):
    Cf = C0.ffill(); R = []
    t = sorted(m["dec"])
    fine = [m["dec"][x]["g"] for x in t[1:]] + [m["giorni"][-1]]
    for k, a in enumerate(t):
        d = m["dec"][a]; g1 = d["g"]
        r = Cf.loc[fine[k]].to_numpy()[d["col"]] / Cf.loc[g1].to_numpy()[d["col"]] - 1
        for nome in ("tutto", "prezzi"):
            R.append(dict(g=g1, anno=fine[k].year, modello=nome, rho=pd.Series(punti[nome][a]).corr(pd.Series(r), method="spearman")))
    return pd.DataFrame(R)


def pesi_dati():
    out = {}
    for nome, col in M.INSIEMI.items():
        P_ = {}
        for a in M.ANNI:
            v = np.zeros(len(col))
            for m in joblib.load(D / f"modelli_{nome}_{a}.joblib"):
                for p in m._predictors:
                    n = p[0].nodes; n = n[n["is_leaf"] == 0]
                    np.add.at(v, n["feature_idx"].astype(int), n["gain"])
            P_[a] = pd.Series(v / v.sum(), index=col)
        out[nome] = pd.DataFrame(P_)
    return out


SH_DIFF, SH_DIFF_B = [], []


def corri():
    global SH_DIFF, SH_DIFF_B
    try:
        m, punti, C0 = prepara()
        kw = {k: m[k] for k in ("giorni", "ret", "ultimo", "spy_r", "dec")}
        sims = {v: simula(punti=punti[p["modello"]], n=p["n"], uscita=p["uscita"], w=p["w"], **kw) for v, p in VERSIONI.items()}
        alte = {v: simula(punti=punti[p["modello"]], n=p["n"], uscita=p["uscita"], w=p["w"], alta=True, **kw) for v, p in VERSIONI.items()}
        base = simula(punti=punti["tutto"], base=True, spese=False, **kw)["x"]
        base_spese = simula(punti=punti["tutto"], base=True, **kw)["x"]
        idx = sims["V0"]["x"].index
        spy_r = pd.Series(m["spy_r"][1:], index=idx)
        cont = contanti_giornalieri(idx)
        for s in sims.values():
            vault.controlla_serie(s["x"])
        assert idx.min() >= pd.Timestamp("2020-01-01")
        sh = [E.sharpe(s["x"] - cont) for s in sims.values()]
        SH_DIFF = [E.sharpe(s["x"] - spy_r) for s in sims.values()]
        SH_DIFF_B = [E.sharpe(s["x"] - base) for s in sims.values()]
        R = {v: valuta(sims[v]["x"], alte[v]["x"], spy_r, base, cont, sh) for v in VERSIONI}
    except Exception:
        for v in VERSIONI:
            registra(v, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    for v, r in R.items():
        s = sims[v]
        r.update(cambi_al_mese=float(np.mean(s["nuovi"][1:])), usciti_dalla_borsa=s["usciti"], finale=s["finale"], titoli_medi=float(s["quanti"].mean()),
                 quota_guadagno_500=float(s["contrib"].grandi.sum() / s["contrib"].to_numpy().sum()), somma_contributo_500=float(s["contrib"].grandi.sum()), somma_contributo_medi=float(s["contrib"].medi.sum()))
        registra(v, r, ("passa 1-5" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni " + "".join(str(int(r[f"c{i}"])) for i in range(1, 6)), r["giorni"], int(sum(s["nuovi"])))
    spyq = dict(annuo=annuo(spy_r), discesa=discesa(spy_r), annuo_base=annuo(base), annuo_base_con_spese=annuo(base_spese))
    anni = pd.DataFrame({v: s["x"].groupby(idx.year).apply(comp) for v, s in sims.items()} | {"SPY": spy_r.groupby(idx.year).apply(comp), "base": base.groupby(idx.year).apply(comp)})
    anni.to_csv(Q / "anni.csv")
    serie = pd.DataFrame({v: s["x"] for v, s in sims.items()} | {f"{v}_015": s["x"] for v, s in alte.items()} | {"SPY": spy_r, "base": base, "base_con_spese": base_spese, "contanti": cont})
    vault.controlla_serie(serie)
    serie.to_csv(D / "serie.csv.gz")
    cor = correlazioni(m, punti, C0)
    cor.to_csv(Q / "correlazioni.csv", index=False)
    pesi = pesi_dati()
    pd.concat(pesi, axis=1).to_csv(Q / "pesi_dei_dati.csv")

    # rimescolati
    rng = np.random.default_rng(SEME); G = []
    for k in range(1, GIRI + 1):
        p = {t: rng.permutation(punti["tutto"][t]) for t in sorted(punti["tutto"])}
        x = simula(punti=p, **kw)["x"]; xa = simula(punti=p, alta=True, **kw)["x"]
        sh_k = [E.sharpe(x - cont)] + sh[1:]
        SH_DIFF, vero_d = [E.sharpe(x - spy_r)] + SH_DIFF[1:], SH_DIFF
        SH_DIFF_B, vero_b = [E.sharpe(x - base)] + SH_DIFF_B[1:], SH_DIFF_B
        r = valuta(x, xa, spy_r, base, cont, sh_k)
        SH_DIFF, SH_DIFF_B = vero_d, vero_b
        G.append(dict(giro=k, **{c: r[c] for c in ("annuo", "discesa", "in_piu_spy", "in_piu_base", "anni_sopra", "sharpe_oltre_contanti", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "c1", "c2", "c3", "c4", "c5", "passa")}))
    G = pd.DataFrame(G); G.to_csv(Q / "rimescolati.csv", index=False)
    v0 = R["V0"]
    rim = dict(passano=int(G.passa.sum()), giri=GIRI, annuo_95=float(G.annuo.quantile(.95)), sharpe_95=float(G.sharpe_oltre_contanti.quantile(.95)),
               annuo_medio=float(G.annuo.mean()), sharpe_medio=float(G.sharpe_oltre_contanti.mean()),
               v0_supera_95=bool(v0["annuo"] > G.annuo.quantile(.95) and v0["sharpe_oltre_contanti"] > G.sharpe_oltre_contanti.quantile(.95)),
               quanti_sopra_v0_annuo=int((G.annuo >= v0["annuo"]).sum()), passano_per_condizione={f"c{i}": int(G[f"c{i}"].sum()) for i in range(1, 6)})
    rim["lettura_valida"] = bool(rim["passano"] <= 10 and rim["v0_supera_95"])
    registra("rimescolati_200", rim, "controllo", "non è una versione", GIRI)
    json.dump(dict(versioni=R, spy_e_base=spyq, rimescolati=rim, correlazione_per_anno=cor.groupby(["modello", "anno"]).rho.mean().unstack(0).to_dict()), open(Q / "misure.json", "w"), indent=1, default=float)
    T = pd.DataFrame(R).T
    print(T[["annuo", "annuo_spy", "annuo_base", "discesa", "discesa_spy", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_015", "c1", "c2", "c3", "c4", "c5"]].T.to_string())
    print("rimescolati", rim)


if __name__ == "__main__":
    corri()
