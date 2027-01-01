"""Prova 322: prezzi, segnale e motore del conto. Le letture delle regole e dove sta ogni spesa: AMBIGUITA.md."""
import contextlib, io
from pathlib import Path
import numpy as np, pandas as pd
from scipy import sparse
from stock.ricerca.prova_322 import dati as D
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_288.universo import conti

QUI = D.QUI; P = D.P; N = P / "nasdaq"; ASTE = P / "aste"
CONTO, QUOTA, NOMI, TIENE = 10_000.0, 0.045, 20, 60
PER_AZIONE, SEC, FINRA, FINRA_MAX, REGISTRO_SCAMBI = 0.0043, 20.60e-6, 0.000166, 8.30, 0.000003
PRESTITO, DEBITO = 0.03, 0.0675


class Mercato:
    def __init__(self):
        cp = pd.read_parquet(N / "coppie.parquet", columns=["a", "b", "n", "mese"])
        u = pd.read_parquet(D.P / "universo.parquet", columns=["data", "col"])
        cols = sorted(set(cp.a) | set(cp.b) | set(u.col))
        b = D.barre(); self.K = pd.DatetimeIndex(sorted(b.data.unique()))
        b = b[b.col.isin(cols)]
        self.cols = np.array(cols); J = {c: i for i, c in enumerate(cols)}; self.J = J
        T = lambda v: b.pivot(index="data", columns="col", values=v).reindex(index=self.K, columns=cols)
        O, C, RC = T("o_a"), T("c_a"), T("c_r")
        RO = O * RC / C                                   # apertura grezza, dai prezzi prima delle rettifiche
        self.simbolo = b.groupby("col").simbolo.first().reindex(cols).to_numpy()
        # rettifiche degli scorpori sbagliati: correggi() riconosce il simbolo, le serie qui hanno un altro nome: una alla volta
        sbagliati = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo); self.corrette = 0
        for i, (c, s) in enumerate(zip(cols, self.simbolo)):
            if s in sbagliati:
                with contextlib.redirect_stdout(io.StringIO()):
                    cc, oo = correggi(C[[c]].rename(columns={c: s}), O[[c]].rename(columns={c: s}))
                self.corrette += int(not np.allclose(cc[s].fillna(0), C[c].fillna(0)))
                C[c], O[c] = cc[s].to_numpy(), oo[s].to_numpy()
        self.O, self.C, self.RO, self.RC = (x.to_numpy(float) for x in (O, C, RO, RC))
        self.Cff = C.ffill().to_numpy(float); self.RCff = RC.ffill().to_numpy(float)
        self.contanti = contanti_giornalieri(self.K).to_numpy()
        self.salto = np.r_[1, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]          # giorni di calendario dalla seduta prima
        t = pd.read_csv(D.D / "titoli_alpaca.csv", keep_default_na=False)
        facili = set(t.simbolo[t.facile_prestito.astype(str) == "True"])
        self.facile = np.array([s in facili for s in self.simbolo])
        # giorni di segnale
        u = pd.read_parquet(D.P / "universo.parquet", columns=["data", "col"])
        self.universo = {self.K.get_loc(g): np.sort(x.col.map(J).to_numpy()) for g, x in u.groupby("data")}
        w, m = self.K.to_period("W"), self.K.to_period("M")
        self.fine_sett = [i for i in sorted(self.universo) if i + 1 < len(self.K) and w[i] != w[i + 1]]
        self.fine_mese = [i for i in sorted(self.universo) if i + 1 < len(self.K) and m[i] != m[i + 1]]
        self._legami(cp)

    def _legami(self, cp):
        """Per ogni mese: matrice titolo x collegato con gli articoli in comune, senza le serie della stessa societa'. V2: solo prime due cifre SIC diverse."""
        J, n = self.J, len(self.cols)
        cp = cp.assign(a=cp.a.map(J), b=cp.b.map(J))
        x = pd.concat([cp, cp.rename(columns={"a": "b", "b": "a"})])[["a", "b", "n", "mese"]]
        L = pd.read_parquet(D.D / "legame_tutte.parquet")
        A, _ = conti()
        a = A[["cik", "sic", "accettato"]].dropna(subset=["sic"]).copy(); a["cik"] = a.cik.astype("int64")
        a["accettato"] = a.accettato.astype("datetime64[ns]"); a = a.sort_values("accettato")
        self.W, self.W2, self.cik = {}, {}, {}; self.senza_sic = []
        for mese, y in x.groupby("mese"):
            giorni = self.K[self.K.to_period("M") == pd.Period(mese, "M")]
            g = giorni[-1]                                 # societa' e settore come a fine mese del legame
            nodi = np.unique(np.r_[y.a.to_numpy(), y.b.to_numpy()])
            d = attacca_serie(pd.DataFrame(dict(data=g, col=self.cols[nodi])), L=L)
            cik = np.full(n, -1.0); sic = np.full(n, -1.0)
            z = pd.Series(d.cik.to_numpy(float), index=d.col.map(J).to_numpy()).dropna(); cik[z.index.to_numpy()] = z.to_numpy()
            prima = a[a.accettato <= giorni[0]].drop_duplicates("cik", keep="last").set_index("cik").sic          # noto a inizio mese
            s = pd.to_numeric(prima.reindex(cik[nodi]), errors="coerce").to_numpy(); sic[nodi] = np.where(np.isfinite(s), s // 100, -1)
            i, j, v = y.a.to_numpy(), y.b.to_numpy(), y.n.to_numpy(float)
            k = (i != j) & ~((cik[i] >= 0) & (cik[i] == cik[j]))
            self.cik[mese] = cik
            self.W[mese] = sparse.csr_matrix((v[k], (i[k], j[k])), shape=(n, n))
            k2 = k & (sic[i] >= 0) & (sic[j] >= 0) & (sic[i] != sic[j])
            self.W2[mese] = sparse.csr_matrix((v[k2], (i[k2], j[k2])), shape=(n, n))
            self.senza_sic.append(float((sic[nodi] < 0).mean()))

    def segnali(self, giorni, indietro, W):
        """{giorno di segnale: vettore del segnale (nan dove non c'e')}."""
        S = {}
        for i in giorni:
            if i < indietro: continue
            r = self.C[i] / self.C[i - indietro] - 1; ok = np.isfinite(r)
            M = W[str(self.K[i].to_period("M"))]
            num = M @ np.where(ok, r, 0.0); den = M @ ok.astype(float)
            S[i] = np.divide(num, den, out=np.full(len(num), np.nan), where=den > 0)
        return S

    def aste(self):
        """Prezzo grezzo d'apertura dell'asta dove c'e' e torna con la serie (entro 5% in apertura e, se c'e', in chiusura); altrimenti la barra."""
        A = self.RO.copy(); vera = np.zeros(A.shape, bool); chiesta = np.zeros(A.shape, bool)
        f = sorted(ASTE.glob("*.parquet"))
        if f:
            d = pd.concat([pd.read_parquet(x) for x in f])
            i = self.K.get_indexer(d.g); j = d.col.map(self.J).to_numpy()
            chiesta[i, j] = True
            ap, ch = d.ap.to_numpy(float), d.ch.to_numpy(float)
            with np.errstate(invalid="ignore"):
                ok = (np.abs(ap / self.RO[i, j] - 1) <= 0.05) & ~(np.abs(ch / self.RC[i, j] - 1) > 0.05)
            A[i[ok], j[ok]] = ap[ok]; vera[i[ok], j[ok]] = True
        return A, vera, chiesta


def simula(m, S, prezzo_grezzo, prestito=PRESTITO, spese=True, interessi=True, solo_facili=False, registra=None):
    """S = {giorno di segnale: segnale}. Si esegue all'apertura della seduta dopo al prezzo grezzo `prezzo_grezzo`."""
    n = len(m.cols); q = np.zeros(n); cassa = CONTO; E = np.empty(len(m.K))
    conta = dict(operazioni=0, comm=0.0, sec=0.0, finra=0.0, prestito=0.0, debito=0.0, interessi=0.0, sec201=0, senza_prezzo=0, uscite_senza_prezzo=0, chiusure_margine=0,
                 lordo_max=0.0, giorni_sopra_200=0, corta=[], lunga=[], nomi_corti=[], nomi_lunghi=[], saltati_prezzo=0)
    AP = prezzo_grezzo
    with np.errstate(invalid="ignore", divide="ignore"):
        APadj = AP * m.O / m.RO

    def paga(delta, grezzo):
        azioni = np.abs(delta) / grezzo; vend = delta < 0
        c = (PER_AZIONE + REGISTRO_SCAMBI) * azioni.sum(); s = SEC * -delta[vend].sum(); f = np.minimum(FINRA * azioni[vend], FINRA_MAX).sum()
        conta["operazioni"] += int((np.abs(delta) > 0.005).sum())
        if not spese: return 0.0
        conta["comm"] += c; conta["sec"] += s; conta["finra"] += f
        return c + s + f

    corto_prima = 0.0
    for t in range(len(m.K)):
        s = t - 1
        if s in S:
            sig = S[s]; E_s = E[s]
            U = m.universo[s]; U = U[np.isfinite(sig[U])]
            held = np.flatnonzero(q)
            quota = QUOTA * E_s
            with np.errstate(invalid="ignore"):
                azioni = np.floor(quota / m.RC[s]); azioni[~np.isfinite(azioni)] = 0
                calo_prima = (m.C[s] / m.Cff[s - 1] - 1) <= -0.10 if s else np.zeros(n, bool)
            nuovo = {}
            for lato in (1, -1):
                ordine = U[np.lexsort((U, -lato * sig[U]))]; primi = set(ordine[:TIENE].tolist())
                mie = [j for j in held if np.sign(q[j]) == lato]
                tengo = [j for j in mie if j in primi and azioni[j] >= 1 and (lato == 1 or not solo_facili or m.facile[j])]
                scelti = list(tengo)
                for j in ordine:
                    if len(scelti) >= NOMI: break
                    if j in scelti or j in nuovo: continue
                    if azioni[j] < 1: conta["saltati_prezzo"] += 1; continue
                    if lato == -1:
                        if solo_facili and not m.facile[j]: continue
                        if calo_prima[j]: conta["sec201"] += 1; continue
                    scelti.append(int(j))
                for j in scelti: nuovo[int(j)] = lato
            tocca = np.array(sorted(set(held.tolist()) | set(nuovo)), int)
            if registra is not None: registra.update((t, int(j)) for j in tocca)
            if len(tocca):
                g = AP[t, tocca]; ha = np.isfinite(APadj[t, tocca])
                # senza prezzo: chi e' dentro esce all'ultima chiusura, chi e' nuovo non entra
                padj = np.where(ha, APadj[t, tocca], m.Cff[s, tocca]); grezzo = np.where(ha, g, m.RCff[s, tocca])
                cur = q[tocca] * padj; cur = np.where(q[tocca] == 0, 0.0, cur)
                vuole = np.array([nuovo.get(int(j), 0) for j in tocca]) * azioni[tocca] * np.where(ha, grezzo, 0.0)
                vuole = np.where(ha, vuole, 0.0)
                with np.errstate(invalid="ignore"):
                    ristretto = calo_prima[tocca] | ((m.O[t, tocca] / m.Cff[s, tocca] - 1) <= -0.10)
                blocca = ristretto & (vuole < np.minimum(cur, 0.0))
                conta["sec201"] += int(blocca.sum())
                vuole = np.where(blocca, np.minimum(cur, 0.0), vuole)
                conta["uscite_senza_prezzo"] += int((~ha & (q[tocca] != 0)).sum()); conta["senza_prezzo"] += int((~ha & (q[tocca] == 0)).sum())
                delta = vuole - cur; fai = np.abs(delta) > 1e-9
                cassa -= delta.sum() + paga(delta[fai], grezzo[fai])
                q[tocca] = np.divide(vuole, padj, out=np.zeros(len(tocca)), where=vuole != 0)
                Ea = cassa + vuole.sum()
                conta["lunga"].append(vuole[vuole > 0].sum() / Ea); conta["corta"].append(-vuole[vuole < 0].sum() / Ea)
                conta["nomi_lunghi"].append(int((vuole > 0).sum())); conta["nomi_corti"].append(int((vuole < 0).sum()))
        idx = np.flatnonzero(q); v = q[idx] * m.Cff[t, idx]
        lunghi, corti = v[v > 0].sum(), -v[v < 0].sum()
        # prestito sul valore della seduta prima per i giorni di calendario; interessi sui contanti non impiegati; debito oltre il 100%
        if spese:
            b = prestito * corto_prima * m.salto[t] / 360; cassa -= b; conta["prestito"] += b
        E_ora = cassa + v.sum()
        libero = E_ora - lunghi
        if libero > 0:
            if interessi: i_ = libero * m.contanti[t]; cassa += i_; conta["interessi"] += i_
        elif spese:
            d_ = -libero * DEBITO * m.salto[t] / 360; cassa -= d_; conta["debito"] += d_
        E[t] = cassa + v.sum()
        # margine minimo alla chiusura
        if len(idx):
            az = np.abs(v) / m.RCff[t, idx]; pr = m.RCff[t, idx]
            rich = np.where(v > 0, 0.25 * v, np.where(pr < 5, np.maximum(2.5 * az, -v), np.maximum(5 * az, -0.30 * v))).sum()
            lordo = (lunghi + corti) / E[t]; conta["lordo_max"] = max(conta["lordo_max"], lordo); conta["giorni_sopra_200"] += int(lordo > 2.0)
            if E[t] < rich:
                conta["chiusure_margine"] += 1
                cassa += v.sum() - paga(-v, pr); q[:] = 0; E[t] = cassa; corti = 0.0
        corto_prima = corti
    r = pd.Series(np.diff(np.r_[CONTO, E]) / np.r_[CONTO, E[:-1]], index=m.K)
    return r, conta
