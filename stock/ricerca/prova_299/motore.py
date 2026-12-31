"""Prova 299: conto giorno per giorno. Letture in AMBIGUITA.md. Niente dopo il 31/12/2024."""
import contextlib, io, math
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_299 import casi as Z

ASTA, PRESTITO, DEBITO, SEC, FINRA, FINRA_MAX = 0.0043, 0.03, 0.0675, 20.60e-6, 0.000166, 8.30
CAPITALE, QUOTA, POSTI = 10_000.0, 0.07, 10
MODULI_ACQUISTO = {"DEFM14A", "PREM14A", "DEFM14C", "SC 14D9", "SC TO-T"}


class Mercato:
    def __init__(self):
        self.K = Z.calendario(); n = len(self.K); self.pos = {d: i for i, d in enumerate(self.K)}
        b = Z.misure(Z.carica()); b["i"] = b.data.map(self.pos)
        self.b = b
        self.serie = {}                                            # col -> (sedute, o_a, c_a, c_r)
        for col, x in b.groupby("col", sort=False):
            self.serie[col] = [x.i.to_numpy(), x.o_a.to_numpy(float).copy(), x.c_a.to_numpy(float).copy(), x.c_r.to_numpy(float)]
        self.simbolo = b.groupby("col").simbolo.first()
        self._rettifica(); self._raggruppamenti()
        r = pd.read_csv(Z.D / "iwm_raw.csv", parse_dates=["data"]).set_index("data").c.reindex(self.K)
        a = pd.read_csv(Z.D / "iwm_all.csv", parse_dates=["data"]).set_index("data").c.reindex(self.K)
        assert r.notna().all() and a.notna().all()
        self.iwm_r, self.iwm_a = r.to_numpy(), a.to_numpy()
        self.cont = contanti_giornalieri(self.K).to_numpy()
        s = pd.read_csv(Z.R / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"].reindex(self.K)
        self.spy = s.pct_change(fill_method=None)
        self.fine_viva = self.pos[self.K[self.K >= "2024-12-20"][0]]

    def _rettifica(self):
        """correggi() sui titoli con giorni corretti nel verso sbagliato (per simbolo, di oggi o di allora)."""
        C = Z.cambi(); R = pd.read_csv(ELENCO, keep_default_na=False); per = {}
        for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
            for nome in Z.nomi_serie(C, s, pd.Timestamp(g)): per.setdefault(nome, set()).add(g)
        self.rettificate = 0
        for col, s in self.simbolo.items():
            if s not in per: continue
            i, o, c, _ = self.serie[col]; idx = self.K[i]
            # correggi() cerca i giorni col simbolo dell'elenco: si passa la serie sotto ciascuno di quei simboli
            nomi = {nome for nome, g in R[["simbolo", "giorno"]].itertuples(index=False) if s in Z.nomi_serie(C, nome, pd.Timestamp(g)) and pd.Timestamp(g) in idx}
            for nome in sorted(nomi):
                with contextlib.redirect_stdout(io.StringIO()):
                    Cn, On = correggi(pd.DataFrame({nome: self.serie[col][2]}, index=idx), pd.DataFrame({nome: self.serie[col][1]}, index=idx))
                if not np.allclose(Cn[nome].to_numpy(), self.serie[col][2]):
                    self.serie[col][2] = Cn[nome].to_numpy().copy(); self.serie[col][1] = On[nome].to_numpy().copy(); self.rettificate += 1

    def _raggruppamenti(self):
        """Segna i raggruppamenti per serie; se il prezzo corretto salta del rapporto (non applicato) annulla il salto."""
        F = Z.frazionamenti(); F = F[F.k < 1]; per = {s: x for s, x in F.groupby("simbolo")}
        self.ragg, self.ragg_annullati = {}, []
        for col, s in self.simbolo.items():
            if s not in per: continue
            i, o, c, r = self.serie[col]; d = self.K[i]
            for g, k in per[s][["g", "k"]].drop_duplicates("g").itertuples(index=False):
                j = int(d.searchsorted(g))
                if j <= 0 or j >= len(d) or (d[j] - g).days > 7: continue
                self.ragg.setdefault(col, []).append(int(i[j]))
                salto = math.log(c[j] / c[j - 1]); atteso = -math.log(k)
                if atteso > math.log(1.8) and abs(salto - atteso) < 0.25 * atteso:
                    f = c[j] / c[j - 1]; c[:j] *= f; o[:j] *= f; self.ragg_annullati.append((col, str(g.date()), round(f, 2)))

    def barra(self, col, i):
        x = self.serie[col][0]; j = int(np.searchsorted(x, i))
        return j if j < len(x) and x[j] == i else None


def spese_vendita(valore, quote):
    return valore * SEC + min(quote * FINRA, FINRA_MAX)


def simula(M, segnali, n, h, acquisto, scarto=0.0, soglia_margine=True, dettaglio=False):
    """segnali: tabella (col, data, dv). Rende la serie giornaliera del conto e i conteggi."""
    K = M.K; start = 120; N = len(K)
    da_entrare = {}
    for r in segnali.itertuples():
        i = M.pos[r.data] + n
        if i < N and i > start: da_entrare.setdefault(i, []).append((-r.dv, r.col, r.data))
    E = CAPITALE; aperte = []; iwm_n = 0; out = np.zeros(N); T = []
    conta = dict(operazioni=0, posto_pieno=0, senza_barra=0, zero_quote=0, finite=0, finite_senza_accordo=0, margine=0, ragg_in_tenuta=0, iwm_zero=0, max_posizioni=0, spese=0.0, spese_iwm_prestito=0.0, interessi=0.0, debito=0.0)
    for i in range(start + 1, N):
        E0 = E
        lunghi0 = sum(p["val"] for p in aperte); corto0 = iwm_n * M.iwm_r[i - 1]
        # prezzi del giorno
        for p in aperte:
            j = M.barra(p["col"], i)
            if j is not None:
                c = M.serie[p["col"]][2][j]; v = p["val"] * c / p["c_a"]; E += v - p["val"]; p["val"] = v; p["c_a"] = c; p["c_r"] = M.serie[p["col"]][3][j]
        giorni = (K[i] - K[i - 1]).days
        E -= corto0 * (M.iwm_a[i] / M.iwm_a[i - 1] - 1)
        interesse = max(0.0, E0 - lunghi0) * M.cont[i]; prest = corto0 * PRESTITO * giorni / 360; deb = max(0.0, lunghi0 - E0) * DEBITO * giorni / 360
        E += interesse - prest - deb; conta["interessi"] += interesse; conta["spese_iwm_prestito"] += prest; conta["debito"] += deb
        mosso = False

        def paga(x):
            nonlocal E
            E -= x; conta["spese"] += x

        def chiudi(p, sconto=0.0, motivo="scadenza"):
            nonlocal E, mosso
            valore = p["val"]
            if sconto: E -= valore * sconto; valore *= 1 - sconto
            quote = valore / p["c_r"]
            paga(spese_vendita(valore, quote) + ASTA * quote + scarto * valore)
            aperte.remove(p); mosso = True
            if dettaglio: T.append(dict(col=p["col"], t=p["t"], entrata=K[p["i0"]], uscita=K[i], valore0=p["val0"], valore1=valore, resa=valore / p["val0"] - 1, motivo=motivo))

        for p in list(aperte):
            if i < p["esce"]: continue
            x = M.serie[p["col"]][0]
            if M.barra(p["col"], i) is not None: chiudi(p)
            elif x[-1] < i and x[-1] < M.fine_viva:
                ok = acquisto(p["col"], int(x[-1])); conta["finite"] += 1; conta["finite_senza_accordo"] += not ok
                chiudi(p, 0.0 if ok else 0.30, "finita, accordo" if ok else "finita, -30%")
        for _, col, t in sorted(da_entrare.get(i, [])):
            j = M.barra(col, i)
            if j is None: conta["senza_barra"] += 1; continue
            if len(aperte) >= POSTI: conta["posto_pieno"] += 1; continue
            c_r = M.serie[col][3][j]; q = math.floor(QUOTA * E / c_r)
            if q <= 0: conta["zero_quote"] += 1; continue
            v = q * c_r
            paga(ASTA * q + scarto * v)
            esce = i + h
            aperte.append(dict(col=col, t=t, i0=i, esce=esce, val=v, val0=v, c_a=M.serie[col][2][j], c_r=c_r)); mosso = True; conta["operazioni"] += 1
            conta["ragg_in_tenuta"] += any(i < g <= esce for g in M.ragg.get(col, []))

        def copri():
            nonlocal iwm_n
            L = sum(p["val"] for p in aperte); px = M.iwm_r[i]; nuovo = int(round(L / px)); d = nuovo - iwm_n
            if d:
                v = abs(d) * px
                paga(ASTA * abs(d) + scarto * v + (spese_vendita(v, d) if d > 0 else 0.0))
            if L > 0 and nuovo == 0: conta["iwm_zero"] += 1
            iwm_n = nuovo

        if mosso: copri()
        while soglia_margine and aperte:
            rich = sum(p["val"] * (1.0 if p["c_r"] < 5 else 0.25) for p in aperte) + 0.30 * iwm_n * M.iwm_r[i]
            if E >= rich: break
            buone = [p for p in aperte if M.barra(p["col"], i) is not None]
            if not buone: break
            chiudi(max(buone, key=lambda p: p["val"]), motivo="margine"); conta["margine"] += 1; copri()
        conta["max_posizioni"] = max(conta["max_posizioni"], len(aperte))
        out[i] = E / E0 - 1
    r = pd.Series(out[start + 1:], index=K[start + 1:])
    conta["aperte_a_fine"] = len(aperte); conta["capitale_finale"] = E
    return r, conta, T
