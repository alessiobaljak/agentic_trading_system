"""Prova 347: prezzi, casi (uscita per recupero o 10 sedute) e conto giorno per giorno. Le letture delle regole sono in `AMBIGUITA.md`."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_347 import dati as D
from stock.ricerca.contanti import contanti_giornalieri

P = D.P
COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30                    # AMBIGUITA 15
DEBITO = 0.0675
GAMBA, MASSIMO, SEDUTE = 0.25, 4, 10


class Mondo:
    def __init__(self):
        s = D.spy()
        s = s[s.index >= "2016-01-04"]
        self.K = s.index
        self.n = len(self.K)
        o = pd.read_parquet(P / "giorni.parquet")
        S = json.loads((P / "societa.json").read_text())
        self.fuori = {int(c) for c, v in S.items() if (v["sic"] and 6000 <= int(v["sic"]) <= 6299) or v["fondo"]}      # AMBIGUITA 4 e 5
        o = o[~o.madre.isin(self.fuori) & ~o.figlia.isin(self.fuori)]
        seg = o[(o.z.abs() >= 2) & (o.e5.abs() >= 0.03)]
        o = o.merge(seg[["madre", "figlia"]].drop_duplicates(), on=["madre", "figlia"])
        o["i"] = self.K.get_indexer(o.data)
        self.giorni = o[o.i >= 0].sort_values(["madre", "figlia", "i"]).reset_index(drop=True)
        aste = pd.concat([pd.read_parquet(f) for f in (P / "aste").glob("*.parquet")]).drop_duplicates(["sim", "g"])
        barre = pd.concat([pd.read_parquet(f) for f in (P / "barre").glob("*.parquet")]).drop_duplicates(["sim", "g"])
        for t in (aste, barre):
            t["g"] = pd.to_datetime(t.g)
        aste, barre = aste.set_index(["sim", "g"]), barre.set_index(["sim", "g"])
        B = D.barre(set(self.giorni.cm) | set(self.giorni.cf))
        self.x, self.controllo = {}, dict(barre=0, senza_asta=0, asta_lontana=0, chiusura_lontana=0)
        for col, g in B.groupby("col"):
            sim = g.simbolo.iloc[0]
            g = g.set_index("data").reindex(self.K)
            vivi = g.c_a.notna().to_numpy()
            nessuno = pd.DataFrame(columns=["o", "l", "c"], index=self.K, dtype=float)
            bb = barre.loc[sim].reindex(self.K) if sim in barre.index.get_level_values(0) else nessuno
            aa = aste.loc[sim].ap.reindex(self.K) if sim in aste.index.get_level_values(0) else pd.Series(np.nan, index=self.K)
            fix = P / "correzioni" / f"{col}.parquet"                                   # simbolo riusato: dati chiesti con asof
            if fix.exists():
                z = pd.read_parquet(fix)
                z.index = pd.to_datetime(z.g)
                bb, aa = z.reindex(self.K)[["o", "l", "c"]], z.ap.reindex(self.K)
            storta = (bb.c / g.c_r - 1).abs() > 0.10                                    # la serie di Alpaca non torna: niente asta ne' minimo
            aa, bb = aa.where(~storta), bb.where(~storta)
            f = g.c_a / g.c_r                                                        # corretto / grezzo dello stesso giorno
            ap_barra = g.o_a / f
            asta = aa.where(aa > 0)
            self.controllo["barre"] += int(vivi.sum())
            self.controllo["senza_asta"] += int((vivi & asta.isna().to_numpy()).sum())
            self.controllo["asta_lontana"] += int(((asta / ap_barra - 1).abs() > 0.10).sum())
            self.controllo["chiusura_lontana"] += int(storta.sum())
            ap = asta.fillna(ap_barra).where(g.c_a.notna())
            low = (bb.l / bb.c * g.c_a).astype(float)                                # minimo corretto, dalla barra grezza di Alpaca
            self.x[col] = dict(ca=g.c_a.to_numpy(float), cr=g.c_r.to_numpy(float), caf=g.c_a.ffill().to_numpy(float), crf=g.c_r.ffill().to_numpy(float),
                               apg=ap.to_numpy(float), apa=(ap * f).to_numpy(float), low=low.to_numpy(float), fine=int(np.flatnonzero(vivi).max()), sim=sim)
        f = s["Adj Close"] / s["Close"]
        aa = aste.loc["SPY"].ap.reindex(self.K)
        ap = aa.where(aa > 0).fillna(s.Open)
        bb = barre.loc["SPY"].reindex(self.K)
        self.x["SPY"] = dict(ca=s["Adj Close"].to_numpy(float), cr=s.Close.to_numpy(float), caf=s["Adj Close"].to_numpy(float), crf=s.Close.to_numpy(float),
                             apg=ap.to_numpy(float), apa=(ap * f).to_numpy(float), low=(bb.l / bb.c * s["Adj Close"]).to_numpy(float), fine=self.n - 1, sim="SPY")
        self.cont = contanti_giornalieri(self.K).to_numpy()
        self.spy_r = s["Adj Close"].pct_change().fillna(0.0)

    # ---------------------------------------------------------------- casi
    def calo(self, col, t):
        """Regola 201: minimo di t 10% sotto la chiusura di t-1, o asta di t+1 10% sotto la chiusura di t (AMBIGUITA 14)."""
        a = self.x[col]
        return bool((t > 0 and a["low"][t] <= 0.9 * a["caf"][t - 1]) or a["apa"][t + 1] <= 0.9 * a["caf"][t])

    def apri(self, r, s, durata=None):
        """Un caso dal giorno valido r, verso s (+1 compra la madre). Rende il caso o il motivo per cui si salta."""
        t = r.i
        if t + 1 >= self.n:
            return "fine dei dati"
        gambe = [r.cm, r.cf, "SPY"]
        if any(not (self.x[c]["apa"][t + 1] > 0 and self.x[c]["cr"][t] > 0) for c in gambe):
            return "senza prezzo"
        v = min(r.w, 1.0)
        venduti = ([r.cf] if v > 0 else []) + (["SPY"] if v < 1 else []) if s > 0 else [r.cm]
        if any(self.calo(c, t) for c in venduti):
            return "regola 201"
        fine = min(self.x[c]["fine"] for c in gambe)
        e0 = {c: self.x[c]["apa"][t + 1] for c in gambe}
        esce, al_close, recuperato = None, False, False
        for k in range(t + 1, self.n):
            if k > fine:
                esce, al_close = fine, True
                break
            acc = (self.x[r.cm]["caf"][k] / e0[r.cm] - 1) - (v * (self.x[r.cf]["caf"][k] / e0[r.cf] - 1) + (1 - v) * (self.x["SPY"]["caf"][k] / e0["SPY"] - 1))
            rec = durata is None and acc * np.sign(r.e5) <= -abs(r.e5) / 2
            if rec or k - t >= (SEDUTE if durata is None else durata):
                recuperato = bool(rec)
                j = k + 1
                while j <= fine and any(not self.x[c]["apa"][j] > 0 for c in gambe):
                    j += 1
                esce, al_close = (j, False) if j <= fine else (fine, True)
                break
        if esce is None:
            esce, al_close = self.n - 1, True
        return dict(t=t, data=self.K[t], madre=r.madre, figlia=r.figlia, cm=r.cm, cf=r.cf, w=r.w, v=v, e5=r.e5, z=r.z, s=s,
                    esce=esce, al_close=al_close, recuperato=recuperato, durata=esce - t - (0 if al_close else 1))

    def casi(self, filtro=None):
        """filtro(riga) = False toglie il segnale prima di vedere se la coppia è libera. Rende (casi, conteggio dei salti)."""
        o = self.giorni
        seg = o[(o.z.abs() >= 2) & (o.e5.abs() >= 0.03)]
        out, salti, libero = [], {}, {}
        for r in seg.itertuples():
            k = (r.madre, r.figlia)
            if r.i < libero.get(k, -1) or (filtro is not None and not filtro(r)):
                continue
            c = self.apri(r, -1 if r.e5 > 0 else 1)
            if isinstance(c, str):
                salti[c] = salti.get(c, 0) + 1
                continue
            libero[k] = c["esce"]
            out.append(c)
        return out, salti

    # ---------------------------------------------------------------- conto
    def gira(self, casi, prestito=0.03, scarto=0.0, compensa=False, conto=10000.0):
        per_t = {}
        for c in casi:
            per_t.setdefault(c["t"] + 1, []).append(c)
        cassa, prima, lungo, corto = conto, conto, 0.0, 0.0
        aperte, out = [], np.zeros(self.n)
        d = dict(aperte=0, senza_posto=0, ridotte=0, figlia_su_spy=0, forzate=0, spese=0.0, debito=0.0, prestito=0.0, interessi=0.0,
                 lordo_max=0.0, venduto=[], pnl=[])

        def costo(valore, quote):                                                     # valore con segno: positivo compra
            z = COMM * quote + scarto * abs(valore)
            return z + (SEC * abs(valore) + min(FINRA * quote, FINRA_MAX) if valore < 0 else 0.0)

        def chiudi(p, i, al_close):
            nonlocal cassa
            for g in p["gambe"]:
                a = self.x[g["col"]]
                prezzo = a["caf"][i] if al_close else a["apa"][i]
                grezzo = a["crf"][i] if al_close else a["apg"][i]
                val = g["val"] * prezzo / g["e0"]
                z = costo(-val, abs(val) / grezzo)
                cassa += val - z
                d["spese"] += z
                p["pnl"] += val - g["val"] - z
            d["pnl"].append(dict(data=self.K[p["c"]["t"]], r=p["pnl"] / p["base"], c=p["c"]))

        for i in range(1, self.n):
            nd = (self.K[i] - self.K[i - 1]).days
            ii = max(0.0, lungo - prima - (corto if compensa else 0.0)) * DEBITO * nd / 360
            pp = corto * prestito * nd / 360
            cr = max(0.0, prima - lungo) * self.cont[i]
            cassa += cr - ii - pp
            d["debito"] += ii
            d["prestito"] += pp
            d["interessi"] += cr
            for p in [p for p in aperte if p["c"]["esce"] == i and not p["c"]["al_close"]]:
                chiudi(p, i, False)
                aperte.remove(p)
            lordo = sum(abs(g["val"] * self.x[g["col"]]["caf"][i - 1] / g["e0"]) for p in aperte for g in p["gambe"])
            for c in sorted(per_t.get(i, []), key=lambda c: -abs(c["z"])):
                if len(aperte) >= MASSIMO:
                    d["senza_posto"] += 1
                    continue
                t, E = c["t"], prima
                qm = np.floor(GAMBA * E / self.x[c["cm"]]["cr"][t])
                qf = np.floor(c["v"] * GAMBA * E / self.x[c["cf"]]["cr"][t])
                resto = GAMBA * E * (1 - c["v"]) if qf > 0 else GAMBA * E
                qs = np.floor(resto / self.x["SPY"]["cr"][t])
                d["figlia_su_spy"] += int(qf == 0)
                gambe = [(c["cm"], c["s"], qm), (c["cf"], -c["s"], qf), ("SPY", -c["s"], qs)]
                nuovo = sum(q * self.x[col]["cr"][t] for col, _, q in gambe)
                libero = max(0.0, 2 * E - lordo)
                if nuovo > libero + 1e-6:
                    d["ridotte"] += 1
                    gambe = [(col, s, np.floor(q * libero / nuovo)) for col, s, q in gambe]
                if gambe[0][2] <= 0:
                    continue
                p = dict(c=c, gambe=[], pnl=0.0, base=GAMBA * E)
                for col, s, q in gambe:
                    if q <= 0:
                        continue
                    a = self.x[col]
                    val = s * q * a["apg"][i]
                    z = costo(val, q)
                    cassa -= val + z
                    d["spese"] += z
                    p["pnl"] -= z
                    p["gambe"].append(dict(col=col, val=val, e0=a["apa"][i]))
                lordo += sum(abs(g["val"]) for g in p["gambe"])
                d["venduto"].append(sum(-g["val"] for g in p["gambe"] if g["val"] < 0) / (GAMBA * E))
                aperte.append(p)
                d["aperte"] += 1
            for p in [p for p in aperte if p["c"]["esce"] <= i and p["c"]["al_close"]]:
                chiudi(p, i, True)
                aperte.remove(p)
            netto, lungo, corto, req = 0.0, 0.0, 0.0, 0.0
            for p in aperte:
                for g in p["gambe"]:
                    a = self.x[g["col"]]
                    val = g["val"] * a["caf"][i] / g["e0"]
                    netto += val
                    if val > 0:
                        lungo += val
                        req += (0.30 if g["col"] == "SPY" else 0.25) * val
                    else:
                        v, prezzo = -val, a["crf"][i]
                        corto += v
                        q = v / prezzo
                        req += max(2.5 * q, v) if prezzo < 5 else max(5 * q, 0.30 * v)
            eq = cassa + netto
            if eq < req:                                                              # chiusura forzata alla chiusura del giorno
                d["forzate"] += len(aperte)
                for p in aperte:
                    chiudi(p, i, True)
                aperte, lungo, corto = [], 0.0, 0.0
                eq = cassa
            d["lordo_max"] = max(d["lordo_max"], (lungo + corto) / eq)
            out[i] = eq / prima - 1
            prima = eq
        d["finale"] = prima
        return pd.Series(out[1:], index=self.K[1:]), d
