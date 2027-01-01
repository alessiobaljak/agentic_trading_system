"""Prova 041, motore: candele, attesa, entrata, uscite e conto. Le regole in REGOLE.md, le letture in AMBIGUITA.md."""
from __future__ import annotations
import heapq
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

NY = "America/New_York"
G28 = PRINCIPALI + INCROCI
VERSIONI = {"A": 4, "B": 2, "C": 1}
EP = pd.Timestamp("1970-01-01")


def minuti_epoca(i) -> np.ndarray:
    return np.asarray(i).astype("datetime64[m]").astype(np.int64)


def giorno_num(d) -> int:
    return int((pd.Timestamp(d) - EP).days)


def finestre_notizie(anni) -> np.ndarray:
    """Istanti (minuti da 1970, Greenwich) dei dati fissi e delle riunioni delle banche centrali."""
    giorni = pd.date_range(f"{anni[0]}-01-01", f"{anni[-1]}-12-31")
    out = []

    def agg(g, ora, fuso):
        if len(g):
            t = (g + pd.Timedelta(ora + ":00")).tz_localize(fuso, ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
            out.append(minuti_epoca(t))
    for ora in ("08:30", "10:00", "14:00"):
        agg(giorni, ora, NY)
    agg(giorni[giorni.year >= 2020], "07:00", "Europe/London")
    agg(giorni[giorni.year < 2020], "09:30", "Europe/London")
    agg(giorni, "12:00", "Europe/London")
    agg(giorni[giorni < "2022-07-01"], "13:45", "Europe/Berlin")
    agg(giorni[giorni >= "2022-07-01"], "14:15", "Europe/Berlin")
    fusi = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
            "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    b = pd.read_csv(spese.QUI / "banche_centrali.csv")
    for (banca, ora), g in b.groupby(["banca", "ora_locale"]):
        agg(pd.DatetimeIndex(g["data"]), ora, fusi[banca])
    return np.unique(np.concatenate(out))


class Mercato:
    """Calendario, tabella dei giorni e le coppie caricate."""

    def __init__(self, coppie, anni, cal, inizio, fine):
        self.cal = pd.DatetimeIndex(cal)
        self.calnum = np.array([giorno_num(d) for d in self.cal])
        self.inizio = giorno_num(inizio)
        self.d0 = giorno_num(f"{anni[0]}-01-01") - 5
        self.d1 = giorno_num(f"{anni[-1]}-12-31") + 10
        etichette = pd.to_datetime(np.arange(self.d0, self.d1), unit="D")
        sera = etichette + pd.to_timedelta(np.where(etichette.dayofweek == 4, 2, 0), unit="D") + pd.Timedelta(hours=18)
        self.sera = minuti_epoca(sera.tz_localize(NY, ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None))
        self.feriale = np.asarray(etichette.dayofweek < 5)
        self.fine = int(minuti_epoca(pd.DatetimeIndex([pd.Timestamp(fine) + pd.Timedelta(hours=17)]).tz_localize(NY).tz_convert("UTC").tz_localize(None))[0])
        self.notizie = finestre_notizie(anni)
        self.coppie = {c: Coppia(self, c, anni) for c in coppie}
        self.cambi = {}

    def cambio(self, valuta: str) -> np.ndarray:
        """Dollari per un'unità della valuta, per indice di calendario; la posizione 0 è il giorno PRIMA del primo."""
        if valuta not in self.cambi:
            if valuta == "USD":
                self.cambi[valuta] = np.ones(len(self.cal) + 1)
            else:
                diretta = valuta + "USD" in TUTTE
                p = self.coppie[valuta + "USD" if diretta else "USD" + valuta]
                giorni = np.concatenate([[self.calnum[0] - 1], self.calnum])
                k = np.clip(np.searchsorted(p.vg, giorni, "right") - 1, 0, None)
                self.cambi[valuta] = p.vc[k] if diretta else 1 / p.vc[k]
        return self.cambi[valuta]


class Coppia:
    def __init__(self, M: Mercato, nome: str, anni):
        self.nome, self.M = nome, M
        m = dati.minuti(nome, anni)
        idx = m.index
        t = minuti_epoca(idx)
        s = minuti_epoca(idx.tz_localize("UTC").tz_convert(NY).tz_localize(None)) + 420      # ora di New York + 7
        self.t = t
        self.o, self.h, self.l = (m[k].to_numpy(np.float32) for k in ("o", "h", "l"))
        self.d = spese.differenza(nome, idx).astype(np.float32)
        k = np.searchsorted(M.notizie, t)
        dopo = M.notizie[np.minimum(k, len(M.notizie) - 1)] - t
        prima = t - M.notizie[np.maximum(k - 1, 0)]
        self.news = (np.abs(dopo) <= 5) | (np.abs(prima) <= 5)
        mg = (s - 420) % 1440
        self.vietato = (mg >= 16 * 60 + 55) & (mg < 18 * 60)
        self.s = spese.scarto(nome)
        self.iend = int(np.searchsorted(t, M.fine))
        c = m["c"].to_numpy(float)
        # giorni
        g = s // 1440
        primo = np.flatnonzero(np.r_[True, np.diff(g) != 0])
        conta = np.diff(np.r_[primo, len(g)])
        ultimo = primo + conta - 1
        gg = g[primo]
        valido = (conta >= 60) & ((gg + 3) % 7 < 5)
        self.vg, self.vc = gg[valido], c[ultimo][valido]
        x = pd.Series(self.vc)
        macd = x.ewm(span=12, adjust=False).mean() - x.ewm(span=26, adjust=False).mean()
        ist = (macd - macd.ewm(span=9, adjust=False).mean()).to_numpy()
        kk = np.searchsorted(self.vg, np.arange(M.d0, M.d1), "left") - 1
        self.trend = np.where(kk >= 1, np.sign(ist[np.maximum(kk, 1)] - ist[np.maximum(kk, 1) - 1]), 0).astype(np.int8)
        # prossimo giorno feriale alle cui 17:00 la tendenza di domani non è più quella del lato
        n = len(self.trend)
        self.gira = {}
        for lato in (1, -1):
            nx = np.full(n, n - 1, np.int64)
            for i in range(n - 2, -1, -1):
                nx[i] = i if (M.feriale[i] and self.trend[i + 1] != lato) else nx[i + 1]
            self.gira[lato] = nx
        # chiusura di fine giornata per il calendario (ultimo prezzo prima delle 17:00)
        k = np.clip(np.searchsorted(g, M.calnum, "right") - 1, 0, None)
        self.chiusura = c[k]
        self._s, self._c = s, c
        self.candele = {}
        for ore in VERSIONI.values():
            self.prepara(ore)
        del self._s, self._c

    def prepara(self, ore: int):
        if ore in self.candele:
            return self.candele[ore]
        s, t, M = self._s, self.t, self.M
        key = s // (60 * ore)
        a = np.flatnonzero(np.r_[True, np.diff(key) != 0])
        b = np.r_[a[1:], len(key)]
        hk = s // 60
        ph = np.flatnonzero(np.r_[True, np.diff(hk) != 0])
        buona = np.diff(np.r_[ph, len(hk)]) >= 15
        quante = np.bincount(np.searchsorted(a, ph, "right") - 1, weights=buona.astype(float), minlength=len(a))
        ok = quante >= ore
        hi = np.maximum.reduceat(self.h.astype(float), a)
        lo = np.minimum.reduceat(self.l.astype(float), a)
        cl = self._c[b - 1]
        H, L, C = hi[ok], lo[ok], cl[ok]
        mn = pd.Series(L).rolling(5).min()
        mx = pd.Series(H).rolling(5).max()
        K = (100 * (C - mn) / (mx - mn).replace(0, np.nan)).rolling(3).mean().to_numpy()
        fine_s = (key[a] + 1) * 60 * ore
        fine = (fine_s + (t[a] - s[a]))[ok]
        g_chiusura = fine_s[ok] // 1440
        n = len(H)
        prox = {}
        for lato, cond in ((1, K >= 70), (-1, K <= 30)):
            nx = np.full(n + 1, n, np.int64)
            for j in range(n - 1, -1, -1):
                nx[j] = j if cond[j] else nx[j + 1]
            prox[lato] = nx
        v = dict(a_tutte=a, g_tutte=key[a] * 60 * ore // 1440, a=a[ok], b=b[ok], fine=fine, H=H, L=L, K=K, prox=prox, n=n,
                 trend=self.trend[g_chiusura - M.d0], gchius=g_chiusura, cache={}, valide=int(ok.sum()), tutte=len(ok))
        self.candele[ore] = v
        return v

    def giorno_di(self, v, i: int) -> int:
        return int(v["g_tutte"][np.searchsorted(v["a_tutte"], i, "right") - 1])

    def prossima_entrata(self, ore: int, j0: int):
        """Dalla candela j0, senza attesa aperta: il primo minuto d'entrata (minuto, lato, livello), o None."""
        v = self.candele[ore]
        if j0 in v["cache"]:
            return v["cache"][j0]
        H, L, K, tr, b, gc = (memoryview(np.ascontiguousarray(v[k])) for k in ("H", "L", "K", "trend", "b", "gchius"))
        s, attesa, liv, esito = self.s, 0, 0.0, None
        for j in range(j0, v["n"]):
            if attesa:
                x, y = b[j - 1], min(b[j], self.iend)
                if y > x:
                    tocco = (self.h[x:y] >= np.float64(liv)) if attesa == 1 else (self.l[x:y] <= np.float64(liv))
                    tocco &= ~self.vietato[x:y]
                    p = int(tocco.argmax())
                    if tocco[p]:
                        i = x + p
                        if self.trend[self.giorno_di(v, i) - self.M.d0] == attesa:
                            esito = (i, attesa, liv)
                            break
                        attesa = 0
            k = K[j]
            if attesa:
                if tr[j] != attesa or (k > 70 if attesa == 1 else k < 30):
                    attesa = 0
                else:
                    liv = min(liv, H[j] * (1 + s)) if attesa == 1 else max(liv, L[j] * (1 - s))
                    continue
            if gc[j] >= self.M.inizio:
                if tr[j] == 1 and k < 30:
                    attesa, liv = 1, H[j] * (1 + s)
                elif tr[j] == -1 and k > 70:
                    attesa, liv = -1, L[j] * (1 - s)
        v["cache"][j0] = esito
        return esito

    def operazione(self, ore: int, i: int, lato: int, liv: float, molt: float = 1.0, dettaglio: bool = False):
        """Dall'entrata al minuto i fino all'uscita."""
        v, t, M, s = self.candele[ore], self.t, self.M, self.s
        ca = int(np.searchsorted(v["a_tutte"], i, "right") - 1)
        inizio = int(v["a_tutte"][ca])
        jj = int(np.searchsorted(v["a"], inizio, "left"))
        oi = float(self.o[i])
        per = lambda k: 3.0 if self.news[k] else 1.0
        dif = lambda k: float(self.d[k]) * molt * per(k)
        si = s * per(i)
        d_tab = float(self.d[i]) * molt
        if lato == 1:
            base = max(liv, oi)
            E = base * (1 + dif(i)) * (1 + si)
            m_prima = float(self.l[inizio:i].min()) if i > inizio else np.inf
            S = min(float(v["L"][jj - 2]), float(v["L"][jj - 1]), m_prima) * (1 - s)
            R = E - S
        else:
            base = min(liv, oi)
            E = base * (1 - si)
            m_prima = float(self.h[inizio:i].max()) if i > inizio else -np.inf
            S = max(float(v["H"][jj - 2]), float(v["H"][jj - 1]), m_prima) * (1 + s) * (1 + d_tab)
            R = S - E
        # uscita a mercato: incasso o tendenza girata
        j = int(np.searchsorted(v["fine"], t[i], "right"))
        jx = int(v["prox"][lato][j])
        T1 = int(v["fine"][jx]) if jx < v["n"] else M.fine
        gi = self.giorno_di(v, i)
        T2 = int(M.sera[self.gira[lato][gi - M.d0]])
        T = min(T1, T2)
        motivo = "incasso" if T1 <= T2 else "tendenza"
        m = int(np.searchsorted(t, T))
        if m >= self.iend:
            m, motivo = self.iend - 1, "fine periodo"
        ritardo = int(t[m] - T) if motivo != "fine periodo" else 0

        def lati(x, y):
            """Per i minuti x..y-1: il prezzo che tocca la protezione e quello che tocca il pareggio."""
            if lato == 1:
                return self.l[x:y], self.h[x:y]
            piu = 1 + self.d[x:y].astype(float) * molt * np.where(self.news[x:y], 3.0, 1.0)
            return self.h[x:y] * piu, self.l[x:y] * piu

        def primo(x, y, livello, per_stop):
            passo = 512
            while x < y:
                z = min(x + passo, y)
                stop, meta = lati(x, z)
                if per_stop:
                    c = stop <= np.float64(livello) if lato == 1 else stop >= np.float64(livello)
                else:
                    c = meta >= np.float64(livello) if lato == 1 else meta <= np.float64(livello)
                p = int(c.argmax())
                if c[p]:
                    return x + p
                x, passo = z, passo * 4
            return None

        kbe = primo(i + 1, m + 1, E + lato * R, False)
        x = primo(i, (m if kbe is None else kbe) + 1, S, True)
        livello, quale = S, "protezione"
        if x is None and kbe is not None:
            x = primo(kbe + 1, m + 1, E, True)
            livello, quale = E, "pareggio"
        if x is not None:
            m, motivo, ritardo = x, quale, 0
            sx = s * per(x)
            ox = float(self.o[x])
            if lato == 1:
                bid = livello if x == i else min(livello, ox)
                X = bid * (1 - sx)
            else:
                ask = livello if x == i else max(livello, ox * (1 + dif(x)))
                bid = livello / (1 + dif(x)) if x == i else max(livello / (1 + dif(x)), ox)
                X = ask * (1 + sx)
        else:
            sx = s * per(m)
            bid = float(self.o[m])
            X = bid * (1 - sx) if lato == 1 else bid * (1 + dif(m)) * (1 + sx)
        netto = lato * (X / E - 1)
        lordo = lato * (bid / base - 1)
        spesa_dif = dif(i) if lato == 1 else dif(m)
        op = dict(i=i, x=m, ti=int(t[i]), tx=int(t[m]), lato=lato, motivo=motivo, E=E, netto=netto, lordo=lordo, dif=spesa_dif,
                  scarto=si + sx, d_tab=d_tab if lato == -1 else 0.0, gi=gi, gx=self.giorno_di(v, m), ritardo=ritardo, resa=int(np.searchsorted(v["fine"], t[m], "right")),
                  notizia=bool(self.news[i]))
        if dettaglio:
            op.update(S=S, R=R, X=X, base=base, bid=bid, liv=liv, kbe=None if kbe is None or kbe > m else int(t[kbe]), inizio=inizio, jj=jj, T=T, T1=T1, T2=T2)
        return op


def conto(M: Mercato, ore: int, gruppo, quota=0.25, molt=1.0, lira=0.0, minuto=False, partenza=10000.0):
    """Il conto di un gruppo di coppie: serie giornaliera netta, operazioni, limiti e (se chiesto) perdita dentro il giorno."""
    n = len(M.cal)
    notti, notti_lira = {}, {}
    indietro = np.where(M.cal < pd.Timestamp("2015-12-28"), 364, 0)
    date_tassi = M.cal + pd.to_timedelta(indietro, unit="D")
    heap = []
    for c in gruppo:
        p = M.coppie[c]
        v = p.prepara(ore)
        for lato in (1, -1):
            notti[c, lato] = spese.notte(c, date_tassi, lato)
        if lira and c[3:] == "TRY":
            tripla = np.where(M.cal.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1)
            notti[c, 1] = notti[c, 1] - lira / 360 * tripla
        j0 = int(np.searchsorted(v["gchius"], M.inizio))
        e = p.prossima_entrata(ore, j0)
        if e:
            heapq.heappush(heap, (int(p.t[e[0]]), c, e))
    E_prima = partenza
    serie = np.zeros(n)
    conto_s = np.zeros(n)
    aperte, operazioni = [], []
    limite_lordo = limite_valuta = 0.0
    saltate = {"lordo": 0, "valuta": 0}
    usate = {}
    lev_giorno = np.zeros(n)
    g0 = int(M.calnum[0]) * 1440 - 1440
    griglia = np.zeros((int(M.calnum[-1]) + 3) * 1440 - g0) if minuto else None
    for c_i in range(n):
        while heap:
            ti, c, (i, lato, liv) = heap[0]
            p = M.coppie[c]
            v = p.candele[ore]
            gi = p.giorno_di(v, i)
            ci = int(np.searchsorted(M.calnum, gi, "left"))
            if ci > c_i:
                break
            heapq.heappop(heap)
            vive = [o for o in aperte if o["tx"] >= ti]
            N = quota * E_prima
            lordo = sum(o["N"] for o in vive)
            netta = {}
            for o in vive:
                netta[o["c"][:3]] = netta.get(o["c"][:3], 0) + o["lato"] * o["N"]
                netta[o["c"][3:]] = netta.get(o["c"][3:], 0) - o["lato"] * o["N"]
            nuova = {c[:3]: netta.get(c[:3], 0) + lato * N, c[3:]: netta.get(c[3:], 0) - lato * N}
            motivo = None
            if lordo + N > 5 * E_prima * (1 + 1e-9):
                motivo = "lordo"
            elif any(abs(q) > 1.5 * E_prima * (1 + 1e-9) and abs(q) > abs(netta.get(k, 0)) for k, q in nuova.items()):
                motivo = "valuta"
            if motivo:
                saltate[motivo] += 1
                j = int(np.searchsorted(v["fine"], ti, "right"))
            else:
                op = p.operazione(ore, i, lato, liv, molt)
                op.update(c=c, N=N, ci=ci, prima=0.0, interessi=0.0, int_pos=0.0)
                op["cx"] = min(int(np.searchsorted(M.calnum, op["gx"], "left")), n - 1)
                limite_lordo = max(limite_lordo, (lordo + N) / E_prima)
                for k, q in nuova.items():
                    limite_valuta = max(limite_valuta, abs(q) / E_prima)
                    usate[k] = max(usate.get(k, 0), abs(q) / E_prima)
                aperte.append(op)
                operazioni.append(op)
                j = op["resa"]
                if minuto:
                    _dentro(M, p, v, op, griglia, g0)
            e = p.prossima_entrata(ore, j)
            if e:
                heapq.heappush(heap, (int(p.t[e[0]]), c, e))
        # fine giornata
        guadagno, restano = 0.0, []
        for o in aperte:
            p = M.coppie[o["c"]]
            fx = M.cambio(o["c"][3:])
            rapporto = fx[c_i] / fx[o["ci"]]
            if c_i < o["cx"]:
                prezzo = p.chiusura[c_i] * (1 + o["d_tab"])
                valore = o["N"] * o["lato"] * (prezzo / o["E"] - 1) * rapporto
                notte = float(notti[o["c"], o["lato"]][c_i])
                guadagno += notte * o["N"]
                o["interessi"] += notte
                o["int_pos"] += max(notte, 0.0)
                restano.append(o)
            else:
                valore = o["N"] * o["netto"] * rapporto
                o["fx"] = rapporto
            guadagno += valore - o["prima"]
            o["prima"] = valore
        aperte = restano
        serie[c_i] = guadagno / E_prima
        E_prima += guadagno
        conto_s[c_i] = E_prima
        lev_giorno[c_i] = sum(o["N"] for o in aperte) / E_prima
    dentro = None
    if minuto:
        cum = np.cumsum(griglia)
        diciassette = minuti_epoca((M.cal + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").tz_localize(None)) - g0
        dentro = np.zeros(n)
        prec, base, x = 0.0, partenza, 0
        for c_i in range(n):
            y = int(diciassette[c_i])
            dentro[c_i] = min(0.0, float(cum[x:y].min()) - prec) / base
            prec, base, x = float(cum[y - 1]), conto_s[c_i], y
    for o in operazioni:
        o["totale"] = o["netto"] * o.get("fx", 1.0) + o["interessi"]
    return dict(serie=pd.Series(serie, index=M.cal), op=operazioni, saltate=saltate, max_lordo=limite_lordo, max_valuta=limite_valuta,
                per_valuta=usate, leva_max_fine_giorno=float(lev_giorno.max()), dentro=None if dentro is None else pd.Series(dentro, index=M.cal), conto=conto_s)


def _dentro(M, p, v, o, griglia, g0):
    """Aggiunge alla griglia dei minuti il valore dell'operazione, variazione per variazione."""
    i, x = o["i"], o["x"]
    t = p.t[i:x + 1]
    ca = np.searchsorted(v["a_tutte"], np.arange(i, x + 1), "right") - 1
    ci = np.clip(np.searchsorted(M.calnum, v["g_tutte"][ca], "left"), 0, len(M.cal) - 1)
    fx = M.cambio(o["c"][3:])
    prezzo = p.o[i:x + 1].astype(float)
    if o["lato"] == -1:
        prezzo = prezzo * (1 + o["d_tab"])
    val = o["N"] * o["lato"] * (prezzo / o["E"] - 1) * fx[ci] / fx[o["ci"]]
    val[-1] = o["N"] * o["netto"] * fx[ci[-1]] / fx[o["ci"]]
    pos = np.clip(t - g0, 0, len(griglia) - 1)
    np.add.at(griglia, pos, np.diff(val, prepend=0.0))
