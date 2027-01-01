"""Prova 355: la prima giornata in calo dopo una salita verticale, venduta contro il Bitcoin. Regole: TRECENTOCINQUANTACINQUESIMA.md (congelate).

Uso: PYTHONPATH=. python3 research/programma7/trecentocinquantacinquesima.py [--registra]
Per il periodo chiuso (solo a prova aperta): aggiungere --apri N --dal 2025-01-01 --al AAAA-MM-GG.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le
from research.src import vault
from research.src.prove import registra

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentocinquantacinquesima"
SEME, ESTRAZIONI, POSTI, QUOTA, CONTO = 355, 200, 5, 0.10, 1000.0
VERSIONI = {"A": dict(S=0.50, coperta=True), "B": dict(S=0.30, coperta=True), "C": dict(S=0.50, coperta=False)}
BTC = "BTCUSDT"
EPOCA = dt.date(1970, 1, 1)


def giorno(testo):
    return (dt.date.fromisoformat(testo) - EPOCA).days


def anno(g):
    return (EPOCA + dt.timedelta(int(g))).year


class Dati:
    def __init__(self):
        p = le.giornaliere()
        self.o, self.h, self.lo, self.c, self.v, self.stim = (p[k] for k in ("open", "high", "low", "close", "quote_volume", "funding_stimato"))
        self.t0, self.nomi = int(p["t0"]), p["simboli"]
        self.T, self.N = self.c.shape
        self.vivo = np.isfinite(self.c) & (self.v > 0)
        self.btc = self.nomi.index(BTC)
        self.ultimo = [int(np.flatnonzero(self.vivo[:, j])[-1]) if self.vivo[:, j].any() else -1 for j in range(self.N)]
        self.filtri = json.loads((QUI.parent / "src" / "minimi_binance.json").read_text())["filtri"]
        self._f, self._u, self.senza_funding = {}, {}, set()

    def regole(self, j):
        f = self.filtri.get(self.nomi[j].split("_prima_del_")[0])
        return (f["passo"], f["valore_minimo"]) if f else (0.0, 5.0)

    def scarto(self, j):
        return 0.0001 if self.nomi[j] in (BTC, "ETHUSDT", "SOLUSDT") else 0.0002

    def funding(self, j):
        """{giorno: (somma dei tassi dentro il giorno, tasso della mezzanotte che apre il giorno dopo)}."""
        if j not in self._f:
            out = {}
            try:
                f = le.funding(self.nomi[j])
                minuti = np.rint(f["ts"].to_numpy() / 60000).astype(np.int64)
                for m, t in zip(minuti, f["tasso"].to_numpy(float)):
                    g = int((m - 1) // 1440) - self.t0
                    dentro, notte = out.get(g, (0.0, 0.0))
                    out[g] = (dentro, notte + t) if m % 1440 == 0 else (dentro + t, notte)
            except le.DatoMancante:
                self.senza_funding.add(self.nomi[j])
            self._f[j] = out
        return self._f[j]

    def universo(self, fino):
        """Le 100 con la mediana del volume più alta nei 30 giorni che finiscono in ``fino - 1`` (tutti con scambi)."""
        if fino not in self._u:
            j = np.flatnonzero(self.vivo[fino - 30:fino].all(0))
            med = np.round(np.median(self.v[fino - 30:fino][:, j], axis=0), 12)
            ordine = sorted(range(len(j)), key=lambda i: (-med[i], self.nomi[j[i]]))[:100]
            self._u[fino] = {int(j[i]): float(med[i]) for i in ordine}
        return self._u[fino]

    def inizio_serie(self, j, k, limite):
        """Il primo giorno che chiude sopra il giorno prima, risalendo da ``k``, senza andare oltre ``limite``."""
        while k - 1 >= limite and self.c[k - 1, j] > self.c[k - 2, j]:
            k -= 1
        return k


def segnali(D, S, dal, al, attesa=True):
    """{riga d'entrata: [(moneta, H, salita, mediana)] in ordine di precedenza}. ``attesa=False``: il controllo senza la giornata in calo."""
    out = {}
    c = D.c
    for e in range(max(dal - D.t0, 31), al - D.t0 + 1):
        d = e - 1
        f = d if attesa else d + 1                     # il giorno del fatto: d; nel controllo le chiusure arrivano a f-1 = d
        lista = []
        for j, med in D.universo(d).items():
            if j == D.btc or not D.vivo[d - 14:d + 1, j].all():
                continue
            a = f - 1                                   # ultimo giorno della salita
            if not (c[a, j] > c[a - 1, j] > c[a - 2, j] > c[a - 3, j]):
                continue
            salita = c[a, j] / c[a - 3, j] - 1
            if salita < S or (attesa and not c[d, j] < c[d - 1, j]):
                continue
            k = D.inizio_serie(j, a, f - 14)
            H = float(np.nanmax(D.h[k:d + 1, j]))
            lista.append((j, H, round(float(salita), 12), med))
        if lista:
            out[e] = sorted(lista, key=lambda x: (-x[2], -x[3], D.nomi[x[0]]))
    return out


def gira(D, coperta, dal, al, entrate, scarto_fisso=None, posti=POSTI, una_per_moneta=True, estrai=None):
    """Il conto giorno per giorno. ``entrate``: {riga: [(moneta, H, ...)]}; ``estrai(e, aperte)`` le sostituisce (controllo a caso)."""
    primo, ultima = dal - D.t0, al - D.t0
    o, h, lo, c, vivo, b = D.o, D.h, D.lo, D.c, D.vivo, D.btc
    cassa, bq, prezzo_b = CONTO, 0.0, None
    aperte, chiuse_ieri, operazioni, righe = [], [], [], []
    conta = dict.fromkeys(("saltate_apertura_H", "saltate_senza_scambi", "saltate_posti", "saltate_in_posizione", "saltate_minimo", "saltate_btc_sotto_passo",
                           "ridotte_tetto", "aumenti_copertura_saltati", "funding_stimato"), 0)
    scoperto, ultimo_prezzo = [], {}
    prezzo_ora = lambda j, e: o[e, j] if vivo[e, j] else ultimo_prezzo[j]
    sc = lambda j: D.scarto(j) if scarto_fisso is None else scarto_fisso
    prima = CONTO

    for e in range(primo, ultima + 1):
        lordo = spese = fund = 0.0
        # --- 00:00: valore del conto prima degli ordini
        E = cassa + sum(-p["q"] * (prezzo_ora(p["j"], e) - p["segno"]) for p in aperte)
        if bq:
            E += bq * (o[e, b] - prezzo_b)
        E_dec = E
        # il passaggio dall'ultima chiusura all'apertura
        for p in aperte:
            px = prezzo_ora(p["j"], e)
            g = -p["q"] * (px - p["segno"])
            cassa += g
            lordo += g
            p["netto"] += g
            p["segno"] = px
        tutte = aperte + chiuse_ieri
        if bq:
            g = bq * (o[e, b] - prezzo_b)
            cassa += g
            lordo += g
            tot = sum(p["hb"] for p in tutte)
            for p in tutte:
                p["netto"] += g * p["hb"] / tot if tot else 0.0
            prezzo_b = o[e, b]

        def chiudi(p, px, tipo, riga):
            nonlocal cassa, lordo, spese
            g = -p["q"] * (px - p["segno"])
            costo = p["q"] * px * (0.0005 + sc(p["j"]))
            cassa += g - costo
            lordo += g
            spese += costo
            p["netto"] += g - costo
            p["spese"] += costo
            p.update(uscita=riga, px_uscita=px, tipo=tipo)
            aperte.remove(p)

        # --- uscite all'apertura
        mosse = list(chiuse_ieri)
        for p in list(aperte):
            j = p["j"]
            if not vivo[e, j]:
                if D.ultimo[j] < e:
                    chiudi(p, ultimo_prezzo[j], "sparita", e)
                    mosse.append(p)
                continue
            tipo = p["ordine"] or ("tempo" if e >= p["entrata"] + 10 else None)
            if tipo:
                chiudi(p, o[e, j], tipo, e)
                mosse.append(p)
        usciti_ora = {p["j"] for p in mosse if p["uscita"] == e}
        chiuse_ieri = []
        # --- entrate
        nuove = []
        cand = estrai(e, {p["j"] for p in aperte} | usciti_ora) if estrai else entrate.get(e, [])
        for x in cand:
            j, H = x[0], x[1]
            if una_per_moneta and (j in {p["j"] for p in aperte} or j in usciti_ora):
                conta["saltate_in_posizione"] += 1
                continue
            if not vivo[e, j]:
                conta["saltate_senza_scambi"] += 1
                continue
            px = o[e, j]
            if px >= H:
                conta["saltate_apertura_H"] += 1
                continue
            if posti and len(aperte) >= posti:
                conta["saltate_posti"] += 1
                continue
            lati = 2 if coperta else 1
            resta = sum(p["hb"] for p in aperte)          # il Bitcoin che resta dopo le uscite, non arrotondato: così il tetto non si supera
            esposto = sum(p["q"] * prezzo_ora(p["j"], e) for p in aperte) + resta * o[e, b]
            nom = QUOTA * E_dec
            ridotta = False
            if lati * nom > E_dec - esposto + 1e-9:
                nom, ridotta = max(0.0, E_dec - esposto) / lati, True
            passo, minimo = D.regole(j)
            q = math.floor(nom / px / passo + 1e-9) * passo if passo else nom / px
            if q * px < minimo:
                conta["saltate_minimo"] += 1
                continue
            hb = nom / o[e, b] if coperta else 0.0
            if coperta and math.floor((sum(p["hb"] for p in aperte) + hb) * 1000 + 1e-9) < 1:
                conta["saltate_btc_sotto_passo"] += 1
                continue
            conta["ridotte_tetto"] += ridotta
            costo = q * px * (0.0005 + sc(j))
            cassa -= costo
            spese += costo
            p = dict(j=j, q=q, H=H, entrata=e, px_entrata=px, segno=px, hb=hb, netto=-costo, spese=costo, fund=0.0, ordine=None, nominale=q * px)
            ultimo_prezzo[j] = px
            aperte.append(p)
            nuove.append(p)
            mosse.append(p)
        # --- il Bitcoin si porta alla somma delle posizioni aperte (un ordine solo), solo se qualcosa è cambiato
        if coperta and mosse:
            voluto = math.floor(sum(p["hb"] for p in aperte) * 1000 + 1e-9) / 1000
            if voluto > bq + 1e-12 and (voluto - bq) * o[e, b] < 50:
                conta["aumenti_copertura_saltati"] += 1
                voluto = bq
            if abs(voluto - bq) > 1e-12:
                costo = abs(voluto - bq) * o[e, b] * (0.0005 + sc(b))
                cassa -= costo
                spese += costo
                tot = sum(p["hb"] for p in mosse)
                for p in mosse:
                    p["netto"] -= costo * p["hb"] / tot
                    p["spese"] += costo * p["hb"] / tot
                bq, prezzo_b = voluto, o[e, b]
        attive = list(aperte)
        n_aperte = len(aperte)
        esp_corta = sum(p["q"] * prezzo_ora(p["j"], e) for p in aperte)
        if coperta and aperte:
            scoperto.append((esp_corta - bq * o[e, b]) / E_dec)
        peso_max = max((p["q"] * prezzo_ora(p["j"], e) / E_dec for p in aperte), default=0.0)
        esposizione = (esp_corta + bq * o[e, b]) / E_dec
        # --- dentro il giorno: stop, funding, prezzi peggiori
        notte_px = lambda j: o[e + 1, j] if e < ultima and vivo[e + 1, j] else c[e, j]
        for p in list(aperte):
            j = p["j"]
            if not vivo[e, j]:
                continue
            dentro, notte = D.funding(j).get(e, (0.0, 0.0))
            if D.stim[e, j]:
                dentro, notte = dentro - 0.0015, notte          # dato che non esiste: tre regolamenti da 0,05% a sfavore
                conta["funding_stimato"] += 1
            stop = h[e, j] >= p["H"]
            costo_f = -p["q"] * o[e, j] * dentro
            if not stop:
                costo_f += -p["q"] * notte_px(j) * notte if e < ultima else 0.0
            cassa -= costo_f
            fund += costo_f
            p["fund"] += costo_f
            p["netto"] -= costo_f
            ultimo_prezzo[j] = c[e, j]
            if stop:
                px = p["H"] if e == p["entrata"] else max(p["H"], o[e, j])
                chiudi(p, px, "stop", e)
                chiuse_ieri.append(p)
        # prezzi peggiori: le fermate sono già in cassa al prezzo di stop, le altre vendute si valutano al massimo
        peggio = cassa + sum(-p["q"] * (h[e, p["j"]] - p["segno"]) for p in aperte if vivo[e, p["j"]])
        if bq:
            dentro, notte = D.funding(b).get(e, (0.0, 0.0))
            costo_f = bq * (o[e, b] * dentro + (notte_px(b) * notte if e < ultima else 0.0))
            cassa -= costo_f
            fund += costo_f
            tutte = aperte + chiuse_ieri
            tot = sum(p["hb"] for p in tutte)
            for p in tutte:
                p["fund"] += costo_f * p["hb"] / tot if tot else 0.0
                p["netto"] -= costo_f * p["hb"] / tot if tot else 0.0
            peggio += -costo_f + bq * (lo[e, b] - prezzo_b)
        # --- chiusura del giorno: tutto alla chiusura
        for p in aperte:
            j = p["j"]
            px = c[e, j] if vivo[e, j] else ultimo_prezzo[j]
            g = -p["q"] * (px - p["segno"])
            cassa += g
            lordo += g
            p["netto"] += g
            p["segno"] = px
            # obiettivo: si decide sulla chiusura, si esce all'apertura dopo
            if vivo[e - 9:e + 1, j].all() and c[e, j] <= c[e - 9:e + 1, j].mean():
                p["ordine"] = p["ordine"] or "obiettivo"
        if bq:
            g = bq * (c[e, b] - prezzo_b)
            cassa += g
            lordo += g
            tutte = aperte + chiuse_ieri
            tot = sum(p["hb"] for p in tutte)
            for p in tutte:
                p["netto"] += g * p["hb"] / tot if tot else 0.0
            prezzo_b = c[e, b]
        # --- ultimo giorno: si chiude tutto
        if e == ultima:
            tutte = aperte + chiuse_ieri
            if bq:
                costo = bq * c[e, b] * (0.0005 + sc(b))
                cassa -= costo
                spese += costo
                tot = sum(p["hb"] for p in tutte)
                for p in tutte:
                    p["netto"] -= costo * p["hb"] / tot
                    p["spese"] += costo * p["hb"] / tot
                bq = 0.0
            for p in list(aperte):
                chiudi(p, c[e, p["j"]] if vivo[e, p["j"]] else ultimo_prezzo[p["j"]], "fine", e)
        operazioni += [p for p in nuove]
        righe.append((D.t0 + e, cassa / prima - 1, lordo / prima, spese / prima, fund / prima, min(peggio, cassa), cassa, n_aperte, len(nuove), peso_max, esposizione))
        prima = cassa
        if cassa <= 0:
            conta["conto_a_zero"] = D.t0 + e
            break
    giorni = pd.DataFrame(righe, columns=["giorno", "netto", "lordo", "spese", "funding", "peggiore", "conto", "posizioni", "entrate", "peso_max", "esposizione"]).set_index("giorno")
    conta["scoperto_medio"] = float(np.mean(scoperto)) if scoperto else 0.0
    conta["scoperto_max"] = float(np.max(np.abs(scoperto))) if scoperto else 0.0
    return giorni, operazioni, conta


def discesa(conto, basso=None):
    picco = np.maximum.accumulate(np.concatenate([[CONTO], conto]))[:-1]
    picco = np.maximum(picco, CONTO)
    return float(np.min((conto if basso is None else basso) / picco - 1))


def settimane(x, dal, al):
    lun = ((x.index.to_numpy() + 3) // 7) * 7 - 3
    s = (1 + x).groupby(lun).prod() - 1
    return s[(s.index >= dal) & (s.index + 6 <= al)]


def sharpe(x, n):
    return float(x.mean() / x.std(ddof=1) * math.sqrt(n)) if x.std(ddof=1) > 0 else 0.0


def misure(D, giorni, op, dal, al):
    x = giorni["netto"]
    w = settimane(x, dal, al)
    anni = np.array([anno(g) for g in giorni.index])
    anni_w = np.array([anno(g) for g in w.index])
    netti = np.array([p["netto"] for p in op])
    anni_op = np.array([anno(D.t0 + p["entrata"]) for p in op])

    def blocco(m, mo, mw):
        d, q = giorni[m], [p for p, s in zip(op, mo) if s]
        v = netti[mo]
        tipi = {}
        for p in q:
            tipi[p["tipo"]] = tipi.get(p["tipo"], 0) + 1
        return dict(netto_composto=float((1 + d["netto"]).prod() - 1), netto_somma=float(d["netto"].sum()), somma_settimane=float(w[mw].sum()),
                    lordo=float(d["lordo"].sum()), spese=float(d["spese"].sum()), funding=float(d["funding"].sum()), entrate=len(q),
                    durata_media=float(np.mean([p["uscita"] - p["entrata"] for p in q])) if q else None,
                    vinte=float((v > 0).mean()) if q else None, vincita_media_usdt=float(v[v > 0].mean()) if (v > 0).any() else None,
                    perdita_media_usdt=float(v[v <= 0].mean()) if (v <= 0).any() else None, uscite=tipi,
                    netto_operazioni_usdt=float(v.sum()), spese_op_usdt=float(sum(p["spese"] for p in q)), funding_op_usdt=float(sum(p["fund"] for p in q)),
                    costo_medio_su_nominale=float(np.mean([(p["spese"] + p["fund"]) / p["nominale"] for p in q])) if q else None)

    tutto = blocco(np.ones(len(x), bool), np.ones(len(op), bool), np.ones(len(w), bool))
    tutto.update(sharpe_365=sharpe(x, 365), sharpe_52=sharpe(w, 52), discesa=discesa(giorni["conto"].to_numpy()),
                 discesa_prezzi_peggiori=discesa(giorni["conto"].to_numpy(), giorni["peggiore"].to_numpy()), conto_finale=float(giorni["conto"].iloc[-1]),
                 settimane=len(w), giorni_con_posizioni=int((giorni["posizioni"] > 0).sum()), max_posizioni=int(giorni["posizioni"].max()),
                 peso_max=float(giorni["peso_max"].max()), esposizione_max=float(giorni["esposizione"].max()))
    return tutto, {int(a): blocco(anni == a, anni_op == a, anni_w == a) for a in sorted(set(anni))}


def composto(x):
    return float((1 + x).prod() - 1)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--registra", action="store_true")
    ap.add_argument("--apri", type=int)
    ap.add_argument("--dal", default="2021-01-01")
    ap.add_argument("--al", default="2024-12-31")
    a = ap.parse_args(argv)
    if a.apri:
        le.apri(a.apri)
    RIS.mkdir(exist_ok=True)
    D = Dati()
    dal, al = giorno(a.dal), giorno(a.al)
    out, serie = {}, {}
    for v, par in VERSIONI.items():
        parametri = dict(par, salite=3, media=10, tempo=10, posti=POSTI, quota=QUOTA, dal=a.dal, al=a.al)
        try:
            sig = segnali(D, par["S"], dal, al)
            giorni, op, conta = gira(D, par["coperta"], dal, al, sig)
            tot, per_anno = misure(D, giorni, op, dal, al)
            r = out[v] = dict(segnali=sum(map(len, sig.values())), tutto=tot, anni=per_anno, conta=conta, controlli={})
            serie["355 " + v] = settimane(giorni["netto"], dal, al)
            if not a.apri:
                vault.controlla_serie(giorni["netto"])
            giorni.to_csv(RIS / f"giorni_{v}.csv", float_format="%.10g")
            tab = pd.DataFrame([dict(giorno_uscita=D.t0 + p["uscita"], moneta=D.nomi[p["j"]], giorno_entrata=D.t0 + p["entrata"], prezzo_entrata=p["px_entrata"],
                                     prezzo_uscita=p["px_uscita"], stop=p["H"], tipo=p["tipo"], nominale=p["nominale"], netto=p["netto"], spese=p["spese"], funding=p["fund"]) for p in op])
            tab.sort_values(["giorno_uscita", "moneta"]).to_csv(RIS / f"operazioni_{v}.csv", index=False, float_format="%.10g")
            r["peggiori_operazioni"] = tab.nsmallest(5, "netto")[["moneta", "giorno_entrata", "netto", "nominale", "tipo"]].to_dict("records")
            C = r["controlli"]

            def riassunto(g, o_):
                t, y = misure(D, g, o_, dal, al)
                return dict(netto_composto=t["netto_composto"], netto_somma=t["netto_somma"], sharpe_52=t["sharpe_52"], discesa=t["discesa"], entrate=t["entrate"],
                            anni={k: z["netto_composto"] for k, z in y.items()})
            # 1. ritardo di un giorno: stesse operazioni
            rit = {}
            for p in op:
                e = p["entrata"] + 1
                if e <= al - D.t0:
                    rit.setdefault(e, []).append((p["j"], p["H"]))
            C["ritardo_un_giorno"] = riassunto(*gira(D, par["coperta"], dal, al, rit, posti=None, una_per_moneta=False)[:2])
            # 2. monete a caso
            quante = giorni["entrate"][giorni["entrate"] > 0]
            rng = np.random.default_rng(SEME)
            buone = {}
            for g_, n in quante.items():
                e = int(g_) - D.t0
                d = e - 1
                lista = []
                for j in D.universo(d):
                    if j != D.btc and D.vivo[d - 14:d + 1, j].all() and D.vivo[e, j]:
                        H = float(np.nanmax(D.h[d - 3:d + 1, j]))
                        if D.o[e, j] < H:
                            lista.append((j, H))
                buone[e] = (lista, int(n))
            netti, sh, ent = [], [], []
            for _ in range(ESTRAZIONI):
                def estrai(e, occupate):
                    if e not in buone:
                        return []
                    lista, n = buone[e]
                    libere = [x for x in lista if x[0] not in occupate]
                    return [libere[i] for i in rng.choice(len(libere), min(n, len(libere)), replace=False)]
                g2, o2, _c = gira(D, par["coperta"], dal, al, None, estrai=estrai)
                netti.append(composto(g2["netto"]))
                sh.append(sharpe(settimane(g2["netto"], dal, al), 52))
                ent.append(len(o2))
            C["monete_a_caso"] = dict(estrazioni=ESTRAZIONI, netto_mediano=float(np.median(netti)), netto_p05=float(np.quantile(netti, .05)), netto_p95=float(np.quantile(netti, .95)),
                                      quota_sotto_la_versione=float(np.mean(np.array(netti) < tot["netto_composto"])), sharpe_mediano=float(np.median(sh)),
                                      quota_sharpe_sotto=float(np.mean(np.array(sh) < tot["sharpe_52"])), entrate_medie=float(np.mean(ent)))
            # 3. senza i cinque giorni migliori; conto severo
            x = giorni["netto"].copy()
            x[x.nlargest(5).index] = 0.0
            C["senza_5_giorni_migliori"] = dict(netto_composto=composto(x), netto_somma=float(x.sum()))
            C["conto_severo"] = riassunto(*gira(D, par["coperta"], dal, al, sig, scarto_fisso=0.001)[:2])
            # 4. senza aspettare la giornata in calo
            sig2 = segnali(D, par["S"], dal, al, attesa=False)
            C["senza_attesa"] = riassunto(*gira(D, par["coperta"], dal, al, sig2)[:2])
            C["senza_attesa"]["segnali"] = sum(map(len, sig2.values()))
        except Exception as errore:
            if a.registra:
                registra("355", v, parametri, "1g", 0, {}, "errore", str(errore)[:200], seme=SEME)
            raise
    esame = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for v, par in VERSIONI.items():
        x = esame["355 " + v]
        out[v]["esame"] = x["in_vigore"]
        out[v]["esame_misure"] = x["misure"]
        t = out[v]["tutto"]
        if a.registra:
            registra("355", v, dict(par, salite=3, media=10, tempo=10, posti=POSTI, quota=QUOTA, dal=a.dal, al=a.al), "1g", t["entrate"],
                     {k: round(t[k], 6) for k in ("netto_composto", "netto_somma", "sharpe_365", "sharpe_52", "discesa")}
                     | {"t_robusto": round(x["in_vigore"]["t"], 4), "probabilita": round(x["in_vigore"]["probabilita"], 4)},
                     x["in_vigore"]["esito"], seme=SEME)
    pd.DataFrame(serie).to_csv(RIS / "settimane.csv", index_label="settimana", float_format="%.10g")
    (RIS / "esito.json").write_text(json.dumps(dict(versioni=out, senza_funding=sorted(D.senza_funding)), indent=1, default=float), encoding="utf-8")
    for v, r in out.items():
        t = r["tutto"]
        print(v, "segn", r["segnali"], "entr", t["entrate"], "netto %.4f somma %.4f" % (t["netto_composto"], t["netto_somma"]), "sh52 %.2f dd %.4f" % (t["sharpe_52"], t["discesa"]),
              "anni", {k: round(z["netto_composto"], 4) for k, z in r["anni"].items()})
        print(" ", r["esame"]["esito"], "| t %.2f p %.2f" % (r["esame"]["t"], r["esame"]["probabilita"]))


if __name__ == "__main__":
    main()
