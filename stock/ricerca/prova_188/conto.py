"""Conto, esame e letture della prova 188 (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_188.prova conto"""
import datetime as dt, gzip, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_188 import prova as P
from stock.ricerca.vault import FINE_SVILUPPO, controlla_serie

N, PESO, BASSO, ALTO = 25, .02, .01, .03
SCARTO_100, SCARTO_ALTRI = 2e-4, 5e-4
VERSIONI = {"V0": ("H1", 100), "V1": ("H3", 100), "V2": ("H5", 100), "V3": ("H1", 25)}
GRUPPI_SEMI = [f"H1g{i}" for i in range(1, 6)]
QUI = Path(__file__).parent
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta", "scala", "commit", "seme", "giorni", "annuo", "discesa", "anni_positivi", "t_robusto", "sharpe_oltre", "prob_battere_spy", "prob_differenza_con_sconto", "annuo_spese15", "annuo_spese0", "esito", "note"]


# ------------------------------------------------------------------ dati
def fusioni(cols, cal, ultimo):
    """Per ogni colonna uscita: True se l'uscita e' una fusione in contanti riconoscibile o un cambio di nome (AMBIGUITA 8)."""
    j = json.loads(gzip.open(P.QUI.parent / "prova_134" / "dati" / "azioni_societarie.json.gz", "rt").read()); M, C = {}, {}
    for x in j["cash_mergers"]:
        if x.get("acquiree_symbol") and x["effective_date"] <= "2024-12-31": M.setdefault(x["acquiree_symbol"], []).append(pd.Timestamp(x["effective_date"]))
    for x in j["name_changes"]:
        if x.get("old_symbol") and x["process_date"] <= "2024-12-31": C.setdefault(x["old_symbol"], []).append(pd.Timestamp(x["process_date"]))
    tipo = np.zeros(len(cols), int)          # 0 = uscita penalizzata, 1 = fusione in contanti, 2 = cambio di nome
    for k, c in enumerate(cols):
        if ultimo[k] >= len(cal) - 1 or ultimo[k] < 0: continue
        g = cal[ultimo[k]]; b = c.split("~")[0]
        vicino = lambda L: any(-10 <= (d - g).days <= 15 for d in L)
        tipo[k] = 1 if vicino(M.get(b, [])) else 2 if vicino(C.get(b, [])) else 0
    return tipo


class Mercato:
    def __init__(self):
        Z = pd.read_parquet(P.D / "righe_completo.parquet", columns=["g", "sim", "gr", "giu", "ch", "P1", "y", "yb"]); Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0; self.Z = Z
        tc = pd.read_parquet(P.D / "tc.parquet"); ta = pd.read_parquet(P.D / "ta.parquet"); grezzo = pd.read_parquet(P.D / "tc_grezzo.parquet"); sc = pd.read_parquet(P.D / "scambi.parquet")
        self.cal = cal = tc.index; assert cal.max() <= FINE_SVILUPPO; self.cols = cols = tc.columns
        self.T, self.To = tc.to_numpy("float64"), ta.reindex(columns=cols).to_numpy("float64")
        fin = np.isfinite(self.T); self.ultimo = np.where(fin.any(0), len(cal) - 1 - np.argmax(fin[::-1], axis=0), -1); self.tipo = fusioni(cols, cal, self.ultimo)
        self.i = cal.get_indexer(Z.g); self.j = cols.get_indexer(Z.sim); assert (self.i >= 0).all() and (self.j >= 0).all()
        self.da = int(self.i.min())
        def mat(v, vuoto=np.nan):
            m = np.full(self.T.shape, vuoto, "float64"); m[self.i, self.j] = v; return m
        self.giu = mat(Z.giu.to_numpy()); self.ch = mat(Z.ch.to_numpy()); self.P1 = mat(Z.P1.to_numpy())
        rs = pd.Series(sc.reindex(columns=cols).to_numpy()[self.i, self.j]).groupby(self.i).rank(ascending=False, method="first"); self.tasso = mat(np.where(rs <= 100, SCARTO_100, SCARTO_ALTRI), SCARTO_ALTRI)
        self.giorni = cal[self.da + 1:]; self.cont = contanti_giornalieri(self.giorni)
        spy = P.spy_barre().Close; self.spy = spy.pct_change().reindex(self.giorni)
        self.diff_barra = mat((np.abs(Z.y - Z.yb) > .05).astype(float).to_numpy(), 0)
        self.nvietati = I.vietati()

    def matrice(self, p):
        m = np.full(self.T.shape, np.nan); m[self.i, self.j] = p; return m


# ------------------------------------------------------------------ portafoglio
def simula(M, pred, soglia=100, mult=1.0, intero=0.0, registro=False):
    """Serie giornaliera del conto (interessi compresi). intero = capitale in dollari per le azioni intere (0 = frazioni, conto composto)."""
    T, To, cal = M.T, M.To, M.cal; nc = T.shape[1]; val = np.zeros(nc); lato = np.zeros(nc, int); ultimo_px = np.full(nc, np.nan); entrata = np.zeros(nc, int)
    conto = intero if intero else 1.0; base = intero; ret = []; sospeso = 0.0
    cont = M.cont.to_numpy(); c_i = dict(zip(range(M.da + 1, len(cal)), cont))
    D = {k: 0.0 for k in ("lordo_L", "lordo_S", "notte_L", "notte_S", "spese_L", "spese_S", "prestito", "tenute_L", "tenute_S", "r_L", "r_S", "scambiato", "entrate", "durate", "chiuse", "investito_L", "investito_S", "barra_lontana", "guadagno_barra_lontana", "penalizzate_L", "penalizzate_S", "fusioni_contanti", "cambi_nome", "senza_prezzo")}; peso_min, peso_max = 1.0, 0.0; uscite = []
    for i in range(M.da, len(cal)):
        rit = 0.0
        if i > M.da:
            h = np.flatnonzero(lato)
            px = T[i, h]; ok = np.isfinite(px); r = np.where(ok, px / ultimo_px[h] - 1, 0.0); via = ~ok & (i > M.ultimo[h])
            r = np.where(via & (M.tipo[h] == 0) & (lato[h] > 0), -.30, r)
            g = lato[h] * val[h] * r; pnl = g.sum()
            g_cal = (cal[i] - cal[i - 1]).days; corti = val[h][lato[h] < 0].sum(); borrow = corti * Q.PRESTITO / 360 * g_cal * mult
            notte = np.where(ok & np.isfinite(To[i, h]), To[i, h] / ultimo_px[h] - 1, 0.0)
            prima = conto; inter = c_i[i] * .5 * (base if base else conto)
            rit = (pnl - borrow + inter) / (base if base else prima); conto = prima + pnl - borrow + inter
            if registro:
                for s, k in ((1, "L"), (-1, "S")):
                    z = lato[h] == s; D["lordo_" + k] += g[z].sum() / (base or prima); D["notte_" + k] += (s * val[h] * notte)[z].sum() / (base or prima); D["tenute_" + k] += z.sum(); D["r_" + k] += (s * r[z]).sum(); D["investito_" + k] += val[h][z].sum() / (base or prima)
                D["prestito"] += borrow / (base or prima); z = M.diff_barra[i - 1, h] > 0; D["barra_lontana"] += z.sum(); D["guadagno_barra_lontana"] += g[z].sum() / (base or prima)
                D["penalizzate_L"] += (via & (M.tipo[h] == 0) & (lato[h] > 0)).sum(); D["penalizzate_S"] += (via & (M.tipo[h] == 0) & (lato[h] < 0)).sum(); D["fusioni_contanti"] += (via & (M.tipo[h] == 1)).sum(); D["cambi_nome"] += (via & (M.tipo[h] == 2)).sum(); D["senza_prezzo"] += (~ok & ~via).sum()
                for j, rr in zip(h[via], r[via]): uscite.append((cal[i].date().isoformat(), M.cols[j], int(lato[j]), int(M.tipo[j]), float(rr)))
            val[h] *= 1 + r; ultimo_px[h[ok]] = px[ok]
            if via.any():
                z = h[via]; D["durate"] += (i - entrata[z]).sum(); D["chiuse"] += len(z); lato[z] = 0; val[z] = 0
        # scambi alla chiusura di i
        p = pred[i]; vivo = np.isfinite(T[i]); cand = np.isfinite(p) & vivo
        if intero: cand &= M.P1[i] * 1.01 <= intero * PESO
        idx = np.flatnonzero(cand); ordine = idx[np.argsort(-p[idx], kind="stable")]; n = len(ordine); posto = np.full(nc, 10**9); posto[ordine] = np.arange(1, n + 1)
        vend = ~(M.giu[i] < Q.SSR)
        if soglia == N:                                   # V3: come la 176, i 25 peggiori fra i vendibili e i corti gia' in mano
            fondo = ordine[::-1]; fondo = fondo[vend[fondo] | (lato[fondo] < 0)]
        else: fondo = ordine[::-1]
        posto_giu = np.full(nc, 10**9); posto_giu[fondo] = np.arange(1, len(fondo) + 1)
        h = np.flatnonzero(lato); tieni = ~vivo[h] | (cand[h] & np.where(lato[h] > 0, posto[h] <= soglia, posto_giu[h] <= soglia))
        esce = h[~tieni]; nuovo_lato = lato.copy(); nuovo_lato[esce] = 0
        liberoL = N - int((nuovo_lato > 0).sum()); liberoS = N - int((nuovo_lato < 0).sum())
        nuoviL = ordine[nuovo_lato[ordine] == 0][:max(liberoL, 0)]; nuovo_lato[nuoviL] = 1
        giu_ord = ordine[::-1]; nuoviS = giu_ord[(nuovo_lato[giu_ord] == 0) & vend[giu_ord]][:max(liberoS, 0)]; nuovo_lato[nuoviS] = -1
        nozionale = base if base else conto
        nv = val.copy(); nv[esce] = 0.0
        tenuti = h[tieni]; tenuti = tenuti[vivo[tenuti]]
        w = val[tenuti] / nozionale; fuori = tenuti[(w < BASSO) | (w > ALTO)]
        nuovi = np.concatenate([nuoviL, nuoviS]).astype(int)
        for js in (fuori, nuovi):
            if intero:
                q = np.floor(intero * PESO / (M.P1[i, js] * 1.01)); px_vero = np.where(np.isfinite(M.ch[i, js]), M.ch[i, js], M.P1[i, js]); v = q * px_vero; v = np.where(np.isfinite(v), v, val[js])
            else: v = np.full(len(js), PESO * nozionale)
            nv[js] = v
        # spese: vecchio e nuovo nozionale, per lato (un passaggio da comprato a venduto conta due scambi)
        cambia = lato != nuovo_lato
        venduto_vecchio = np.where(cambia, val, 0.0); comprato_nuovo = np.where(cambia, nv, 0.0); stesso = np.where(~cambia, nv - val, 0.0)
        scambi = venduto_vecchio + comprato_nuovo + np.abs(stesso)
        vendite = np.where(cambia & (lato > 0), val, 0) + np.where(cambia & (nuovo_lato < 0), nv, 0) + np.where(~cambia & (lato > 0), np.maximum(-stesso, 0), 0) + np.where(~cambia & (lato < 0), np.maximum(stesso, 0), 0)
        costo = (scambi * M.tasso[i] + vendite * Q.SEC) * mult
        tot = costo.sum(); conto -= tot
        if i > M.da:
            ret.append(rit - tot / (base if base else prima) - sospeso); sospeso = 0.0
        else: sospeso = tot / nozionale
        if registro:
            D["scambiato"] += scambi.sum() / nozionale; D["entrate"] += len(nuovi); usciti = np.flatnonzero((lato != 0) & cambia); D["durate"] += (i - entrata[usciti]).sum(); D["chiuse"] += len(usciti)
            zl = (nuovo_lato > 0) | ((nuovo_lato == 0) & (lato > 0)); D["spese_L"] += costo[zl].sum() / nozionale; D["spese_S"] += costo[~zl].sum() / nozionale
            a = np.flatnonzero((nuovo_lato != 0) & vivo)
            if len(a): peso_min = min(peso_min, float((nv[a] / nozionale).min())); peso_max = max(peso_max, float((nv[a] / nozionale).max()))
        entrata[nuovi] = i; ultimo_px[nuovi] = T[i, nuovi]; val = nv; lato = nuovo_lato; lato[val <= 0] = 0
    x = pd.Series(ret, index=M.giorni); assert np.isfinite(x).all()
    if registro:
        D["giorni"] = len(x); D["peso_min"] = peso_min; D["peso_max"] = peso_max; return x, D, uscite
    return x


# ------------------------------------------------------------------ lettura
def annuo(x): return 100 * ((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x): return 100 * E.misure(x)["discesa_max"]


def per_anno(x): return {int(a): 100 * ((1 + v).prod() - 1) for a, v in x.groupby(x.index.year)}


def oltre(x, M): return x - M.cont


def valuta(M, x, x15, sharpe_altri):
    """Le sei condizioni per la serie x (totale). sharpe_altri: {nome: serie} delle altre tre versioni."""
    con, spy = M.cont, M.spy; serie = [x] + list(sharpe_altri.values())
    sh = [E.sharpe(s - con) for s in serie]; dif = [s - spy for s in serie]; shd = [E.sharpe(d) for d in dif]
    es = E.esame(x, confronto=spy, contanti=con, sharpe_versioni=sh, n_versioni=4); ed = E.esame(dif[0], sharpe_versioni=shd, n_versioni=4)
    anni = per_anno(x); s20 = x[x.index.year != 2020]
    r = dict(annuo=annuo(x), annuo_spy=annuo(spy), discesa=discesa(x), discesa_spy=discesa(spy), anni_positivi=sum(v > 0 for v in anni.values()), anno_peggiore=min(anni.values()),
             t_robusto=es["in_vigore"]["t_robusto"], t_robusto_65=es["controllo_65_ritardi"]["t_robusto"], sharpe_oltre=sh[0], sharpe_spy=E.sharpe(spy - con), prob_battere_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"],
             prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], prob_assoluta_con_sconto=es["esame"]["sconto"]["probabilita"], annuo_spese15=annuo(x15), annuo_contanti=annuo(con), annuo_senza2020=annuo(s20), annuo_spy_senza2020=annuo(spy[spy.index.year != 2020]))
    r["c1"] = bool(r["annuo"] > r["annuo_spy"] and r["discesa"] >= r["discesa_spy"] - 1e-9)
    r["c2"] = bool(r["anni_positivi"] >= 5 and r["anno_peggiore"] >= -10)
    r["c3"] = bool(r["t_robusto"] >= 3)
    r["c4"] = bool(r["prob_battere_spy"] >= .8 and r["prob_differenza_con_sconto"] >= .8)
    r["c5"] = bool(r["annuo_spese15"] - r["annuo_contanti"] >= 5)
    r["c6"] = bool(r["annuo_senza2020"] >= .5 * r["annuo"] and r["annuo"] > 0)
    r["tutte"] = all(r[f"c{k}"] for k in range(1, 7)); r["motivi_esame"] = "; ".join(es["esame"]["motivi"]) or "nessuno"
    return r


def registra(righe):
    f = QUI / "varianti.csv"
    d = pd.DataFrame(righe).reindex(columns=COLONNE); d.to_csv(f, mode="a", header=not f.exists(), index=False, float_format="%.4f")


def impronta(d): return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12]


def rimescola(Z, p, seme):
    rng = np.random.default_rng(seme); chiave = Z.g.to_numpy().astype("int64"); gr = Z.gr.to_numpy()
    a = np.lexsort((rng.random(len(Z)), gr, chiave)); b = np.lexsort((gr, chiave)); out = np.empty_like(p); out[b] = p[a]; return out


def conto():
    pd.set_option("display.width", 250, "display.max_columns", 60); M = Mercato(); Z = M.Z; n = len(Z); R = P.RIS
    pred = {v: P.previsioni(h, 1, n) for v, (h, _) in VERSIONI.items()}
    for v in pred: assert np.isfinite(pred[v]).all()
    mp = {v: M.matrice(pred[v]) for v in VERSIONI}
    S, S15, S0, D, U = {}, {}, {}, {}, []
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    for v, (h, soglia) in VERSIONI.items():
        try:
            S[v], D[v], u = simula(M, mp[v], soglia, registro=True); U += [(v, *x) for x in u]
            S15[v] = simula(M, mp[v], soglia, mult=1.5); S0[v] = simula(M, mp[v], soglia, mult=0.0); controlla_serie(S[v], prova=188)
        except Exception as e:
            registra([dict(ora_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), prova=188, variante=v, parametri=f"bersaglio {h}, cuscinetto {soglia}", commit=commit, esito="errore", note=repr(e)[:200])]); raise
        print(v, round(annuo(S[v]), 1), flush=True)
    V = pd.DataFrame({v: valuta(M, S[v], S15[v], {k: S[k] for k in S if k != v}) | {"annuo_spese0": annuo(S0[v])} for v in VERSIONI}).T
    V.to_csv(R / "versioni.csv", float_format="%.4f")
    registra([dict(ora_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), prova=188, variante=v, parametri=f"bersaglio {VERSIONI[v][0]}, cuscinetto {VERSIONI[v][1]}, 25+25, leva 1", impronta=impronta(VERSIONI[v]), scala="1 giorno", commit=commit, seme="1-5", giorni=len(S[v]),
                   **{k: V.loc[v, k] for k in ("annuo", "discesa", "anni_positivi", "t_robusto", "sharpe_oltre", "prob_battere_spy", "prob_differenza_con_sconto", "annuo_spese15", "annuo_spese0")},
                   esito=("passa" if V.loc[v, "tutte"] else "non passa") if v == "V0" else "solo riportata", note="condizioni " + "".join(str(int(V.loc[v, f"c{k}"])) for k in range(1, 7))) for v in VERSIONI])
    pd.DataFrame({**{v: S[v] for v in S}, **{v + "_spese15": S15[v] for v in S}, **{v + "_spese0": S0[v] for v in S}, "SPY": M.spy, "contanti": M.cont}).to_csv(R / "serie.csv.gz", float_format="%.8f")
    pd.DataFrame(U, columns=["versione", "giorno", "sim", "lato", "tipo", "r"]).to_csv(R / "uscite.csv", index=False)
    pd.DataFrame({k: per_anno(s) for k, s in {**S, "SPY": M.spy, "contanti": M.cont}.items()}).to_csv(R / "per_anno.csv", float_format="%.2f")
    # ---- misure da riportare
    B = []
    for v, d in D.items():
        x = S[v]; g = d["giorni"]; r = dict(versione=v, rotazione_pct=100 * d["entrate"] / g / (2 * N), scambiato_al_giorno_pct=100 * d["scambiato"] / g, giorni_medi_in_mano=d["durate"] / d["chiuse"], giorni_buoni=100 * (x > 0).mean(), mesi_buoni=100 * (x.groupby(x.index.to_period("M")).apply(lambda s: (1 + s).prod() - 1) > 0).mean(),
                                  peso_min=100 * d["peso_min"], peso_max=100 * d["peso_max"], investito_L=100 * d["investito_L"] / g, investito_S=100 * d["investito_S"] / g, spy_corr=x.corr(M.spy), beta=x.cov(M.spy) / M.spy.var())
        for k in "LS":
            borsa = d["prestito"] if k == "S" else 0
            r[f"pb_lordi_{k}"] = 1e4 * d["r_" + k] / d["tenute_" + k]; r[f"pb_netti_{k}"] = 1e4 * (d["r_" + k] - (d["spese_" + k] + borsa) / (d["investito_" + k] / d["tenute_" + k])) / d["tenute_" + k]
            r[f"notte_{k}_punti"] = 100 * d["notte_" + k] * 252 / g; r[f"giorno_{k}_punti"] = 100 * (d["lordo_" + k] - d["notte_" + k]) * 252 / g; r[f"spese_{k}_punti"] = 100 * d["spese_" + k] * 252 / g
        r["prestito_punti"] = 100 * d["prestito"] * 252 / g
        for k in ("barra_lontana", "guadagno_barra_lontana", "penalizzate_L", "penalizzate_S", "fusioni_contanti", "cambi_nome", "senza_prezzo"): r[k] = d[k]
        B.append(r)
    B = pd.DataFrame(B).set_index("versione").T; B.to_csv(R / "misure.csv", float_format="%.4f")
    # correlazione con la 176 V2 (conto finale, 10 mila $, leva 1, +1 pb; rendimento della notte del giorno di entrata)
    b = pd.read_csv(P.QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz", parse_dates=[2]); b.columns = ["et", "caso", "g", "r"]; b = b[(b.et == "sviluppo") & (b.caso == "10 mila $, leva 1, +1 pb per lato")].set_index("g").r
    succ = pd.Series(M.cal, index=M.cal).shift(-1); b.index = succ.reindex(b.index).to_numpy(); b = b[b.index.notna()].reindex(M.giorni)
    corr = {v: float(S[v].corr(b)) for v in S}; pd.Series(corr).to_csv(R / "corr_176.csv")
    # azioni intere con 10.000 $
    xi, di, _ = simula(M, mp["V0"], 100, intero=1e4, registro=True); inte = dict(annuo=annuo(xi), discesa=discesa(xi), investito_L=100 * di["investito_L"] / di["giorni"], investito_S=100 * di["investito_S"] / di["giorni"], correlazione_con_frazioni=float(xi.corr(S["V0"])), **{str(a): v for a, v in per_anno(xi).items()}); pd.Series(inte).to_csv(R / "azioni_intere.csv")
    # rimescolati
    Rm = []
    for k in range(20):
        mr = M.matrice(rimescola(Z, pred["V0"], 1000 + k + 1)); x = simula(M, mr, 100); x15 = simula(M, mr, 100, mult=1.5)
        Rm.append({"seme": 1000 + k + 1, **valuta(M, x, x15, {v: S[v] for v in ("V1", "V2", "V3")}), "annuo_spese0": annuo(simula(M, mr, 100, mult=0.0))}); pd.DataFrame(Rm).to_csv(R / "rimescolati.csv", index=False, float_format="%.4f")
    Rm = pd.DataFrame(Rm)
    # altri semi
    Se = [dict(semi="1-5", annuo=annuo(S["V0"]), discesa=discesa(S["V0"]))]
    for i, nome in enumerate(GRUPPI_SEMI, 1):
        x = simula(M, M.matrice(P.previsioni(nome, 1, n)), 100); Se.append(dict(semi=f"{1+5*i}-{5+5*i}", annuo=annuo(x), discesa=discesa(x)))
    Se = pd.DataFrame(Se); Se.to_csv(R / "semi.csv", index=False, float_format="%.3f")
    registra([dict(ora_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), prova=188, variante=f"V0 semi {s.semi}", parametri="controllo di fragilita'", commit=commit, seme=s.semi, giorni=len(S["V0"]), annuo=s.annuo, discesa=s.discesa, esito="solo riportata") for s in Se.iloc[1:].itertuples()])
    print(V.T.to_string()); print("corr176", {k: round(v, 3) for k, v in corr.items()}); print("intere", {k: round(v, 2) for k, v in inte.items()}); print("rimescolati che passano tutte", int(Rm.tutte.sum()), "su 20; annuo medio", round(Rm.annuo.mean(), 1), "massimo", round(Rm.annuo.max(), 1)); print(Se.to_string(index=False))
