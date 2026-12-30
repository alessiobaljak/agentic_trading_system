"""Prova 320 — la febbre dei compratori turchi. Regole: `TRECENTOVENTESIMA.md` (con «Chiuso prima del calcolo»).
Solo periodo di sviluppo (fino al 31 dicembre 2024). Nessun caso: stesso risultato a ogni giro.
Uso: python3 -m research.programma7.trecentoventesima [conteggi|tutto]"""
import hashlib
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import prove, vault

warnings.filterwarnings("ignore", category=RuntimeWarning)
QUI = Path(__file__).resolve().parent
ESITI = QUI / "risultati_trecentoventesima"
DATI = QUI.parent / "data" / "p320"
CAPITALE, COMMISSIONE = 1000.0, 0.0005
VARIANTI = {"A": {"W": 7, "ogni": 7, "fette": 1, "tutte": False}, "B": {"W": 1, "ogni": 1, "fette": 3, "tutte": False},
            "C": {"W": 7, "ogni": 7, "fette": 1, "tutte": True}}
ATTESI = {"AC": {2021: (30, 7, 20, 30, 723), 2022: (52, 26, 51, 58, 2428), 2023: (52, 41, 65, 108, 3519), 2024: (52, 93, 131, 188, 6860)},
          "B": {2021: (217, 5266), 2022: (365, 17237), 2023: (365, 25269), 2024: (364, 48930)}}
SPECIALI = {"LUNA": ["LUNAUSDT", "LUNA2USDT"], "NEIRO": ["NEIROUSDT"], "RONIN": ["RONINUSDT"], "BEAMX": ["BEAMXUSDT"]}
GIORNI_CROLLO = ["2021-05-19", "2022-05-09", "2022-05-10", "2022-05-11", "2022-05-12", "2022-05-13", "2022-11-08", "2022-11-09",
                 "2024-08-05"]


class Dati:
    def __init__(self):
        el = json.loads((QUI / "trecentoventesima_scarico.json").read_text())["320"]["coppie"]
        p = vault.pannello_sviluppo()
        self.t0, self.T, S = int(p["t0"]), p["close"].shape[0], p["simboli"]
        spot = {}
        for c, m in el.items():
            f = DATI / f"{c}.csv"
            assert hashlib.sha256(f.read_bytes()).hexdigest() == m["sha256"], c
            d = pd.read_csv(f)
            d.index = d["open_time"] // 86_400_000
            assert d.index.is_unique and d.index.max() <= vault.GIORNO_FINE, c
            spot[c] = d["quote_volume"]
        self.basi = sorted(c[:-3] for c in el if c.endswith("TRY") and c[:-3] + "USDT" in el)
        griglia = np.arange(self.T) + self.t0
        self.TR = np.column_stack([spot[b + "TRY"].reindex(griglia).to_numpy(float) for b in self.basi])
        self.US = np.column_stack([spot[b + "USDT"].reindex(griglia).to_numpy(float) for b in self.basi])
        col, base_di = [], []
        for k, b in enumerate(self.basi):
            nomi = SPECIALI.get(b, [b + "USDT", "1000" + b + "USDT", "1000000" + b + "USDT"])
            for j, s in enumerate(S):
                if s.split("_prima")[0] in nomi:
                    col.append(j)
                    base_di.append(k)
        self.simboli, self.base_di = [S[j] for j in col], np.array(base_di)
        self.O, self.H, self.L, self.C, V, F = (p[k][:, col].astype(float) for k in ("open", "high", "low", "close", "quote_volume", "funding"))
        self.F, self.stim = np.nan_to_num(F), p["funding_stimato"][:, col]
        self.ok = np.isfinite(self.C) & (np.nan_to_num(V) > 0)
        self.ultimo = np.array([np.flatnonzero(x)[-1] if x.any() else -1 for x in self.ok.T])
        self.segno_C = pd.DataFrame(np.where(self.ok, self.C, np.nan)).ffill().to_numpy()
        nb = len(self.basi)
        self.PV = np.full((self.T, nb), np.nan)
        self.ha = np.zeros((self.T, nb), bool)
        self.strumento = np.full((self.T, nb), -1)
        for i, k in enumerate(self.base_di):
            m = self.ok[:, i]
            assert not (m & self.ha[:, k]).any(), self.basi[k]
            self.PV[m, k], self.ha[m, k], self.strumento[m, k] = V[m, i], True, i
        self.tutti = (np.nan_to_num(self.TR) > 0) & (np.nan_to_num(self.US) > 0)
        self.scarto = np.array([0.0001 if s in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for s in self.simboli])
        self.minimo = np.array([100.0 if s == "BTCUSDT" else 20.0 if s == "ETHUSDT" else 5.0 for s in self.simboli])

    def g(self, testo):
        return int(np.datetime64(testo).astype(int)) - self.t0

    def data(self, i):
        return str(np.datetime64(int(i) + self.t0, "D"))

    def anno(self, i):
        return int(self.data(i)[:4])

    def universo(self, d, W):
        win = self.tutti[d - W:d].all(0)
        prima = self.tutti[d - W - 30:d - W].sum(0) >= 28
        med = np.nan_to_num(np.nanmedian(self.PV[d - 30:d], axis=0))
        perp = (self.ha[d - 30:d].sum(0) >= 28) & (med >= 1e7) & self.ha[d - 1] & self.ha[d]
        return np.flatnonzero(win & prima & perp)

    def segnale(self, d, W, u, tipo):
        """Il punteggio di ogni moneta ammessa: piu' alto = da vendere."""
        if tipo == "prezzo":
            i = self.strumento[d - 1, u]
            r = self.C[d - 1, i] / self.segno_C[d - 1 - W, i] - 1
            assert np.isfinite(r).all(), self.data(d)
            return r
        if tipo == "lire":
            q, m = self.TR[d - W - 30:d][:, u] / self.US[d - W - 30:d][:, u], self.tutti[d - W - 30:d][:, u]
        else:
            q, m = self.US[d - W - 30:d][:, u], np.nan_to_num(self.US[d - W - 30:d][:, u]) > 0
        x = np.log(q[30:].mean(0) / np.nanmedian(np.where(m[:30], q[:30], np.nan), axis=0))
        assert np.isfinite(x).all(), self.data(d)
        return x


def decisioni(D, v):
    return list(range(D.g("2021-01-04"), D.g("2024-12-23" if v["ogni"] == 7 else "2024-12-29") + 1, v["ogni"]))


def conteggi(D):
    out = {}
    for nome, W, ogni in (("AC", 7, 7), ("B", 1, 1)):
        n = {d: len(D.universo(d, W)) for d in decisioni(D, {"ogni": ogni})}
        for y in range(2021, 2025):
            t = np.array([c for d, c in n.items() if D.anno(d) == y])
            a = t[t >= 20]
            visto = (len(a), int(t.min()), int(np.median(t)), int(t.max()), int(a.sum())) if nome == "AC" else (len(a), int(a.sum()))
            out[f"{nome} {y}"] = visto
            assert visto == ATTESI[nome][y], f"cancello dei conteggi: {nome} {y} {visto} invece di {ATTESI[nome][y]}"
    return out


def liste(D, v, tipo="lire"):
    """Per ogni giorno di decisione: (pesi della fetta per strumento, strumenti ammessi, monete ammesse)."""
    out = {}
    for d in decisioni(D, v):
        u = D.universo(d, v["W"])
        w = np.zeros(len(D.simboli))
        if len(u) >= 20:
            x = D.segnale(d, v["W"], u, tipo)
            n = len(u) // 5
            corte = np.lexsort((u, -x))[:n]                       # parita': ordine alfabetico (le basi sono ordinate)
            resto = np.array([k for k in np.lexsort((u, x)) if k not in set(corte)])
            lunghe = resto if v["tutte"] else resto[:n]
            lato = n * 0.5 / max(n, 5)
            w[D.strumento[d, u[corte]]] = -lato / n / v["fette"]
            w[D.strumento[d, u[lunghe]]] = lato / len(lunghe) / v["fette"]
        out[d] = (w, set(D.strumento[d, u].tolist()), len(u))
    return out


def correlazione(D, v):
    r = []
    for d in decisioni(D, v):
        u = D.universo(d, v["W"])
        if len(u) >= 20:
            a, b = pd.Series(D.segnale(d, v["W"], u, "lire")), pd.Series(D.segnale(d, v["W"], u, "prezzo"))
            r.append(a.rank().corr(b.rank()))
    return float(np.mean(r))


def simula(D, v, L, ritardo=0, tipo_C=False):
    N = len(D.simboli)
    d0, fine = D.g("2021-01-04"), D.g("2024-12-30") + ritardo
    q = np.zeros(N)
    cassa, voluto, in_attesa = CAPITALE, np.zeros(N), np.zeros(N, bool)
    motivo = ["quinto"] * N
    aperte, chiuse = {}, []
    giorno = {k: np.zeros((D.T, N)) for k in ("prezzo", "spese", "funding")}
    lato_pnl = {s: {k: 0.0 for k in ("prezzo", "spese", "funding")} for s in ("comprato", "venduto")}
    segno_prec = np.full(N, np.nan)                               # ultimo prezzo a cui la posizione e' stata valutata
    eq, peggio, lordo_esp = np.full(D.T, np.nan), np.full(D.T, np.nan), np.full(D.T, np.nan)
    conta = dict(sotto_minimo=0, sotto_minimo_btc=0, comprate_C_sotto_minimo=0, ordini=0, funding_stimato=0, giorni_posizione=0,
                 ordini_rimandati=0, tolte_dal_listino=0)
    toccate_buco = set()

    def lato(x):
        return "comprato" if x > 0 else "venduto"

    def valuta(d, i, prezzo):
        nonlocal cassa
        if q[i] != 0:
            pnl = q[i] * (prezzo - segno_prec[i])
            giorno["prezzo"][d, i] += pnl
            aperte[i]["prezzo"] += pnl
            lato_pnl[lato(q[i])]["prezzo"] += pnl
        segno_prec[i] = prezzo

    def scambia(d, i, nuovo_valore, prezzo, capitale, tipo):
        nonlocal cassa
        vecchio = q[i] * prezzo
        delta = nuovo_valore - vecchio
        if delta == 0:
            return
        costo = abs(delta) * (COMMISSIONE + D.scarto[i])
        conta["ordini"] += 1
        cassa -= delta + costo
        giorno["spese"][d, i] += costo
        cambia = vecchio != 0 and (nuovo_valore == 0 or (nuovo_valore > 0) != (vecchio > 0))
        parte_chiusa = abs(vecchio) / abs(delta) if cambia else 0.0
        if cambia:
            t = aperte.pop(i)
            c = costo * parte_chiusa
            t["spese"] += c
            lato_pnl[t["lato"]]["spese"] += c
            chiuse.append(dict(t, uscita=d + D.t0, tipo=tipo))
        q[i] = nuovo_valore / prezzo
        resto = costo * (1 - parte_chiusa)
        if nuovo_valore != 0:
            if i not in aperte:
                aperte[i] = dict(moneta=D.simboli[i], lato=lato(nuovo_valore), entrata=d + D.t0, capitale_entrata=capitale,
                                 prezzo=0.0, spese=0.0, funding=0.0)
            aperte[i]["spese"] += resto
            lato_pnl[aperte[i]["lato"]]["spese"] += resto
        elif not cambia:
            raise AssertionError("ordine senza posizione")

    decise = sorted(L)
    fette = []
    for d in range(d0, fine + 1):
        # 1. valore all'apertura (dove non c'e' la candela resta l'ultima chiusura)
        for i in np.flatnonzero(q):
            if D.ok[d, i]:
                valuta(d - 1, i, D.O[d, i])                      # il movimento e' del giorno prima
            else:
                toccate_buco.add((i, aperte[i]["entrata"]))
        capitale = cassa + float(np.nansum(np.where(q != 0, q * segno_prec, 0.0)))
        assert capitale > 0, "conto azzerato"
        eq[d] = capitale
        # 2. la decisione (o quella di `ritardo` giorni prima)
        nuovo = np.zeros(N, bool)
        if d == fine:
            voluto = np.zeros(N)
            nuovo = (q != 0)
            motivo = ["fine"] * N
        elif d - ritardo in L:
            w, ammessi, n_monete = L[d - ritardo]
            fette = (fette + [w])[-v["fette"]:]
            voluto = np.sum(fette, axis=0)
            voluto[np.abs(voluto) < 1e-12] = 0.0
            nuovo = (voluto != 0) | (q != 0)
            motivo = ["fermo" if n_monete < 20 else ("quinto" if i in ammessi else "universo") for i in range(N)]
        in_attesa = np.where(nuovo, True, in_attesa)
        # 3. ordini: prima le riduzioni, poi le aperture
        da_fare = [i for i in np.flatnonzero(in_attesa) if D.ok[d, i]]
        conta["ordini_rimandati"] += int((nuovo & ~D.ok[d]).sum())
        for i in sorted(da_fare, key=lambda i: abs(voluto[i] * capitale) > abs(q[i] * D.O[d, i])):
            in_attesa[i] = False
            prezzo = D.O[d, i]
            bersaglio = voluto[i] * capitale
            delta = bersaglio - q[i] * prezzo
            if delta == 0:
                continue
            if bersaglio != 0 and abs(delta) < D.minimo[i]:
                if tipo_C and bersaglio > 0:
                    conta["comprate_C_sotto_minimo"] += 1
                else:
                    conta["sotto_minimo"] += 1
                    conta["sotto_minimo_btc"] += D.simboli[i] == "BTCUSDT"
                    continue
            if q[i] == 0:
                segno_prec[i] = prezzo
            scambia(d, i, bersaglio, prezzo, capitale, motivo[i])
        if d == fine:
            assert not q.any(), "posizioni rimaste aperte alla fine"
            eq_fine = cassa
            break
        # 4. funding, prezzi peggiori, monete tolte dal listino
        dopo = cassa + float(np.nansum(np.where(q != 0, q * segno_prec, 0.0)))
        peggiore, esposto = dopo, 0.0
        for i in np.flatnonzero(q):
            base = D.O[d, i] if D.ok[d, i] else segno_prec[i]
            f = q[i] * base * D.F[d, i]
            cassa -= f
            giorno["funding"][d, i] += f
            aperte[i]["funding"] += f
            lato_pnl[lato(q[i])]["funding"] += f
            conta["funding_stimato"] += bool(D.stim[d, i])
            conta["giorni_posizione"] += 1
            esposto += abs(q[i] * base)
            if D.ok[d, i]:
                peggiore += q[i] * ((D.L[d, i] if q[i] > 0 else D.H[d, i]) - base)
        peggio[d], lordo_esp[d] = peggiore, esposto / capitale
        for i in np.flatnonzero(q):
            if D.ultimo[i] == d:
                valuta(d, i, D.C[d, i])
                conta["tolte_dal_listino"] += 1
                scambia(d, i, 0.0, D.C[d, i], capitale, "tolta dal listino")
                in_attesa[i] = False
    # settimane: valore del conto da lunedi' a lunedi' (l'ultima comprende l'uscita finale)
    lun = [D.g("2021-01-04") + 7 * k for k in range(208)]
    fin = [eq[m + 7] for m in lun[:-1]] + [eq_fine]
    righe = []
    contributi = np.zeros((208, N))
    for k, m in enumerate(lun):
        z = lun[k + 1] if k < 207 else fine + 1
        s = {c: giorno[c][m:z].sum(0) / eq[m] for c in giorno}
        contributi[k] = s["prezzo"] - s["spese"] - s["funding"]
        r = dict(netto=fin[k] / eq[m] - 1, lordo=s["prezzo"].sum(), spese=s["spese"].sum(), funding=s["funding"].sum())
        assert abs(r["netto"] - (r["lordo"] - r["spese"] - r["funding"])) < 1e-9, D.data(m)
        righe.append(r)
    sett = pd.DataFrame(righe, index=pd.Index([m + D.t0 for m in lun], name="lunedi"))
    colonne = ["uscita", "entrata", "moneta", "lato", "tipo", "durata", "netto", "netto_su_capitale", "prezzo", "funding", "spese",
               "capitale_entrata"]
    op = pd.DataFrame(chiuse)
    op["durata"] = op["uscita"] - op["entrata"]
    op["netto"] = op["prezzo"] - op["funding"] - op["spese"]
    op["netto_su_capitale"] = op["netto"] / op["capitale_entrata"]
    conta["posizioni_con_buco"] = len(toccate_buco)
    conta = {k: int(x) for k, x in conta.items()}
    giorni = pd.Series(np.append(eq[d0:fine + 1], eq_fine))
    peggiori = pd.Series(peggio[d0:fine])
    cima = pd.Series(eq[d0:fine]).cummax()
    disc = dict(discesa=float((giorni / giorni.cummax() - 1).min()), discesa_prezzi_peggiori=float((peggiori / cima - 1).min()))
    crolli = {g: float(eq[D.g(g) + 1] / eq[D.g(g)] - 1) for g in GIORNI_CROLLO}
    return dict(sett=sett, op=op[colonne], conta=conta, finale=float(eq_fine / CAPITALE - 1), crolli=crolli, lati=lato_pnl,
                contributi=contributi, lordo_medio=float(np.nanmean(lordo_esp[d0:fine])), **disc)


def per_anno(D, R):
    s, op = R["sett"], R["op"]
    anni = pd.to_datetime(s.index.to_numpy() * 86400, unit="s").year
    anni_op = pd.to_datetime(op["entrata"].to_numpy() * 86400, unit="s").year
    out = {}
    for y in (2021, 2022, 2023, 2024, "tutto"):
        x = s if y == "tutto" else s[anni == y]
        o = op if y == "tutto" else op[anni_op == y]
        v, p = o[o["netto"] > 0], o[o["netto"] <= 0]
        out[str(y)] = dict(
            netto=float(x["netto"].sum()), composto=float((1 + x["netto"]).prod() - 1), lordo=float(x["lordo"].sum()),
            spese=float(x["spese"].sum()), funding=float(x["funding"].sum()), entrate=len(o),
            durata_media=float(o["durata"].mean()), quota_vinte=float(len(v) / len(o)),
            vincita_media_usdt=float(v["netto"].mean()), perdita_media_usdt=float(p["netto"].mean()),
            vincita_media_pct=float(v["netto_su_capitale"].mean()), perdita_media_pct=float(p["netto_su_capitale"].mean()),
            uscite={k: int(n) for k, n in o["tipo"].value_counts().items()},
            perdite_peggiori=[(r.moneta, r.lato, D.data(r.entrata - D.t0), round(r.netto, 2)) for r in o.nsmallest(3, "netto").itertuples()])
    return out


def monete(D, R):
    tot = R["contributi"].sum(0)
    ordine = np.argsort(-np.abs(tot))[:5]
    best = int(np.argmax(tot))
    senza = R["sett"]["netto"].to_numpy() - R["contributi"][:, best]
    return dict(cinque=[(D.simboli[i], float(tot[i])) for i in ordine], migliore=(D.simboli[best], float(tot[best])),
                senza_migliore_somma=float(senza.sum()), senza_migliore_composto=float(np.prod(1 + senza) - 1))


def riassunto(D, R):
    s = R["sett"]["netto"]
    return dict(finale=R["finale"], discesa=R["discesa"], discesa_prezzi_peggiori=R["discesa_prezzi_peggiori"],
                sharpe=float(s.mean() / s.std() * np.sqrt(52)), anni=per_anno(D, R), conta=R["conta"], crolli=R["crolli"],
                lati={k: {a: float(b) for a, b in x.items()} for k, x in R["lati"].items()}, monete=monete(D, R),
                lordo_medio=R["lordo_medio"],
                peggiori_settimane=[(D.data(i - D.t0), float(x)) for i, x in s.nsmallest(5).items()],
                settimane_a_zero=int((s == 0).sum()), costo_medio_annuo=float((R["sett"]["spese"]).mean() * 52))


def main():
    D = Dati()
    cont = conteggi(D)
    print("cancello dei conteggi: superato")
    if sys.argv[1:] == ["conteggi"]:
        return
    ESITI.mkdir(exist_ok=True)
    tutto, serie, ctrl = {"conteggi": cont, "varianti": {}}, {}, {}
    for nome, v in VARIANTI.items():
        C = v["tutte"]
        L = liste(D, v)
        R = simula(D, v, L, tipo_C=C)
        vault.controlla_serie(R["sett"]["netto"], "settimane")
        vault.controlla_serie(R["op"].set_index("uscita"), "giorni")
        R["sett"][["netto", "lordo", "spese", "funding"]].to_csv(ESITI / f"settimane_{nome}.csv.gz")
        R["op"].to_csv(ESITI / f"operazioni_{nome}.csv.gz", index=False)
        serie[f"320 {nome}"] = pd.Series(R["sett"]["netto"].to_numpy(), index=R["sett"].index.to_numpy())
        t = riassunto(D, R)
        t["correlazione_rango_con_prezzo"] = correlazione(D, v)
        for c, args in (("ritardo", dict(L=L, ritardo=1)), ("dollari", dict(L=liste(D, v, "dollari"))),
                        ("prezzo", dict(L=liste(D, v, "prezzo")))):
            X = simula(D, v, tipo_C=C, **args)
            vault.controlla_serie(X["sett"]["netto"], "settimane")
            ctrl[f"{nome}_{c}"] = X["sett"]["netto"]
            t[c] = riassunto(D, X)
        t["cancello_motivo_superato"] = bool(t["dollari"]["finale"] < t["finale"] and t["prezzo"]["finale"] < t["finale"])
        tutto["varianti"][nome] = t
    pd.DataFrame(ctrl).to_csv(ESITI / "controlli_serie.csv.gz")
    esame = asticella.esame(serie, list(serie))["candidate"]
    for nome in VARIANTI:
        tutto["varianti"][nome]["esame"] = esame[f"320 {nome}"]["in_vigore"]
    (ESITI / "riepilogo.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float) + "\n")
    for nome, v in VARIANTI.items():
        t, e = tutto["varianti"][nome], tutto["varianti"][nome]["esame"]
        prove.registra("trecentoventesima", nome, dict(v, capitale=CAPITALE), "1 giorno", len(serie[f"320 {nome}"]),
                       {"netto_composto": round(t["finale"], 4), "discesa": round(t["discesa"], 4), "sharpe_52": round(t["sharpe"], 3),
                        "t_robusto": round(e["t"], 3), "probabilita": round(e["probabilita"], 4),
                        "costo_annuo": round(t["costo_medio_annuo"], 4)}, e["esito"],
                       note="settimane; codice non ancora committato al momento del calcolo")
        print(nome, "netto", round(t["finale"], 3), "disc", round(t["discesa"], 3), "sharpe", round(t["sharpe"], 2),
              "t", round(e["t"], 2), "p", round(e["probabilita"], 3), e["esito"], "| anni",
              {a: round(x["netto"], 3) for a, x in t["anni"].items()}, "| rit", round(t["ritardo"]["finale"], 3),
              "doll", round(t["dollari"]["finale"], 3), "prez", round(t["prezzo"]["finale"], 3))


if __name__ == "__main__":
    main()
