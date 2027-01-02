"""Prova 059. Regole in forex/ricerca/prova_059/REGOLE.md, letture in forex/ricerca/prova_059/AMBIGUITA.md.

Prima passata, una coppia alla volta: prezzi del giorno, segnali, e per ogni segnale l'operazione che ne nascerebbe.
Seconda passata: il conto, giorno per giorno, con i limiti di quota. Niente di casuale (nessun seme da fissare)."""
from __future__ import annotations
import gc
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

NY = "America/New_York"
BANCHE = {"FED": NY, "BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
          "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
VERSIONI = ("A", "B", "C")
GRUPPO28 = sorted(PRINCIPALI + INCROCI)
GRUPPI = {"28": GRUPPO28, "altre20": sorted(c for c in TUTTE if c not in GRUPPO28), "48": sorted(TUTTE)}
MIN = np.timedelta64(1, "m")


def calendario(dal: str, al: str) -> pd.DatetimeIndex:
    g = pd.bdate_range(dal, al)
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def riunioni() -> np.ndarray:
    d = pd.read_csv(spese.QUI / "banche_centrali.csv"); out = []
    for banca, data, ora in zip(d["banca"], d["data"], d["ora_locale"]):
        fuso = BANCHE.get(str(banca).upper())
        if fuso is None: raise ValueError(f"banca senza fuso: {banca}")
        out.append(pd.Timestamp(f"{data} {ora}").tz_localize(fuso).tz_convert("UTC").tz_localize(None))
    return np.sort(np.array(out, dtype="datetime64[m]"))


def notizie(t: pd.DatetimeIndex) -> np.ndarray:
    """Vero entro 5 minuti da una riunione o da un'ora fissa della scheda. t in ora di Greenwich senza fuso."""
    u = t.tz_localize("UTC")
    def vicino(fuso, h, m):
        loc = u.tz_convert(fuso); x = loc.hour.values * 60 + loc.minute.values
        return np.abs(x - (h * 60 + m)) <= 5
    anno = u.tz_convert("Europe/London").year.values
    f = vicino(NY, 8, 30) | vicino(NY, 10, 0) | vicino(NY, 14, 0) | vicino("Europe/London", 12, 0)
    f |= (vicino("Europe/London", 7, 0) & (anno >= 2020)) | (vicino("Europe/London", 9, 30) & (anno < 2020))
    prima = (t < pd.Timestamp("2022-07-01"))
    f |= (vicino("Europe/Berlin", 13, 45) & prima) | (vicino("Europe/Berlin", 14, 15) & ~prima)
    r = riunioni(); x = t.values.astype("datetime64[m]"); i = np.searchsorted(r, x)
    for j in (np.clip(i - 1, 0, len(r) - 1), np.clip(i, 0, len(r) - 1)):
        f |= np.abs((x - r[j]).astype("int64")) <= 5
    return f


def minuti(coppia: str, anni) -> dict:
    """I minuti di una coppia come vettori; ist = ora di Greenwich in minuti, ny = ora di New York in minuti."""
    d = dati.minuti(coppia, anni)
    ny = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None)
    m = {"ist": d.index.values.astype("datetime64[m]"), "ny": ny.values.astype("datetime64[m]")}
    for k in "ohlc": m[k] = d[k].to_numpy(float)
    return m


def giornaliero(m: dict, cal: pd.DatetimeIndex) -> pd.DataFrame:
    """Per ogni giorno del calendario: p (prezzo prima delle 11), ie (indice del minuto di entrata), ix (primo minuto dalle 11),
    chiusura delle 17:00, A (media dell'ampiezza dei 20 giorni validi finiti prima)."""
    ny = m["ny"]; giorni = cal.values.astype("datetime64[D]").astype("datetime64[m]")
    i9 = np.searchsorted(ny, giorni + 540 * MIN); i11 = np.searchsorted(ny, giorni + 660 * MIN)
    p = np.where(i11 > i9, m["c"][np.maximum(i11 - 1, 0)], np.nan)
    j = np.minimum(i11, len(ny) - 1)
    ie = np.where((i11 < len(ny)) & (ny[j] <= giorni + 665 * MIN), i11, -1)
    ix = np.where(i11 < len(ny), i11, -1)
    # chiusura: ultimo prezzo prima delle 17:00 di quel giorno (anche di un giorno prima, se ci sono buchi)
    i17 = np.searchsorted(ny, giorni + 1020 * MIN)
    chiusura = np.where(i17 > 0, m["c"][np.maximum(i17 - 1, 0)], np.nan)
    tg = (ny + 420 * MIN).astype("datetime64[D]")
    g = pd.DataFrame({"h": m["h"], "l": m["l"]}).groupby(tg).agg({"h": "max", "l": "min"}); n = pd.Series(tg).value_counts().sort_index()
    v = g[(n.values >= 600) & (pd.DatetimeIndex(g.index).dayofweek < 5)]
    a = (v["h"] - v["l"]).rolling(20).mean()
    k = np.searchsorted(a.index.values.astype("datetime64[D]"), cal.values.astype("datetime64[D]"))      # quanti giorni validi prima di oggi
    A = np.where(k > 0, a.to_numpy()[np.maximum(k - 1, 0)], np.nan)
    return pd.DataFrame({"p": p, "ie": ie, "ix": ix, "chiusura": chiusura, "A": A}, index=cal)


def forza2(p: pd.Series) -> pd.Series:
    d = np.diff(p.to_numpy()); su, giu = np.maximum(d, 0), np.maximum(-d, 0); out = np.full(len(p), np.nan)
    if len(d) >= 2:
        a, b = su[:2].mean(), giu[:2].mean()
        for i in range(1, len(d)):
            if i > 1: a, b = (a + su[i]) / 2, (b + giu[i]) / 2
            out[i + 1] = 50.0 if a + b == 0 else 100 * a / (a + b)
    return pd.Series(out, index=p.index)


def segnali(p_giorno: pd.Series, versione: str) -> pd.DataFrame:
    """entra: +1 compra, -1 vende, 0 niente; esce_lungo / esce_corto: vero nei giorni in cui chi ha quella posizione esce."""
    p = p_giorno.dropna()
    m200 = p.rolling(200).mean(); mx = p.rolling(7).max(); mn = p.rolling(7).min()
    basso, alto, pronto = p <= mn, p >= mx, m200.notna()
    if versione == "A": su, giu = basso & (p > m200), alto & (p < m200)
    elif versione == "B": su, giu = basso & pronto, alto & pronto
    else:
        f = forza2(p); su, giu = (f < 10) & (p > m200), (f > 90) & (p < m200)
    entra = su.astype(int) - giu.astype(int)
    if versione == "C":
        m5 = p.rolling(5).mean(); el, ec = p > m5, p < m5
    else:
        el, ec = alto & mx.notna(), basso & mn.notna()
    out = pd.DataFrame({"entra": entra, "esce_lungo": el, "esce_corto": ec})
    out = out.reindex(p_giorno.index); out["entra"] = out["entra"].fillna(0).astype(int)
    for c in ("esce_lungo", "esce_corto"): out[c] = out[c].fillna(False).astype(bool)
    return out


class Coppia:
    """Tutto quello che serve di una coppia: minuti, spese al minuto, giorni."""
    def __init__(self, nome: str, anni, cal: pd.DatetimeIndex, doppia: float = 1.0):
        self.nome, self.cal, self.doppia = nome, cal, doppia
        self.m = minuti(nome, anni); t = pd.DatetimeIndex(self.m["ist"].astype("datetime64[ns]"))
        self.t = t; self.forti = notizie(t)
        self.d = spese.differenza(nome, t, self.forti) * doppia
        self.s = spese.scarto(nome) * np.where(self.forti, 3.0, 1.0)
        self.ask_h = self.m["h"] * (1 + self.d)
        self.g = giornaliero(self.m, cal)

    def candidate(self, versione: str) -> list:
        """Una operazione possibile per ogni giorno con segnale e prezzo di entrata."""
        s = segnali(self.g["p"], versione); cal = self.cal; m = self.m; g = self.g; n = len(cal)
        ie, ix, A = g["ie"].to_numpy(), g["ix"].to_numpy(), g["A"].to_numpy(); entra = s["entra"].to_numpy()
        segn = {1: np.flatnonzero(s["esce_lungo"].to_numpy()), -1: np.flatnonzero(s["esce_corto"].to_numpy())}
        ultimo = n - 1; fine = ix[ultimo]; out = []
        for i in np.flatnonzero(entra):
            if i >= ultimo or ie[i] < 0 or not np.isfinite(A[i]): continue
            lato = int(entra[i]); e = int(ie[i]); o = m["o"][e]
            E = o * (1 + self.d[e]) if lato > 0 else o
            liv = E - lato * 5 * A[i]
            k = np.searchsorted(segn[lato], i + 1)
            j = int(segn[lato][k]) if k < len(segn[lato]) else ultimo
            if j >= ultimo:
                j = ultimo; x = int(fine) if fine >= 0 else len(m["o"]) - 1; motivo = "fine"
            else:
                x = int(ix[j]); motivo = "regola"
            tocca = (m["l"][e:x] <= liv) if lato > 0 else (self.ask_h[e:x] >= liv)
            if tocca.any():
                x = e + int(np.argmax(tocca)); motivo = "protezione"
            ox = m["o"][x]
            if motivo == "protezione":
                grezzo = min(liv, ox) if lato > 0 else max(liv, ox * (1 + self.d[x])) / (1 + self.d[x])
            else:
                grezzo = ox
            if lato > 0:
                pe = E * (1 + self.s[e]); pu = grezzo * (1 - self.s[x])
            else:
                pe = o * (1 - self.s[e]); pu = grezzo * (1 + self.d[x]) * (1 + self.s[x])
            out.append({"coppia": self.nome, "lato": lato, "gi": int(i), "ie": e, "ix": x, "motivo": motivo, "t_entra": self.t[e], "t_esce": self.t[x],
                        "ny_entra": m["ny"][e], "ny_esce": m["ny"][x], "o": o, "grezzo": grezzo, "pe": pe, "pu": pu})
        return out


class Conto:
    """Interessi e cambi, senza i minuti."""
    def __init__(self, cal, chiusure: dict, interessi: bool = True):
        self.cal, self.chiusure, self.interessi = cal, chiusure, interessi
        self.cambi = {"USD": np.ones(len(cal))}; self._notti = {}

    def cambio(self, valuta: str) -> np.ndarray:
        """Dollari per un'unità della valuta, alla chiusura di ogni giorno."""
        if valuta not in self.cambi:
            v = self.chiusure[valuta + "USD"] if valuta + "USD" in TUTTE else 1 / self.chiusure["USD" + valuta]
            self.cambi[valuta] = pd.Series(v).ffill().bfill().to_numpy()
        return self.cambi[valuta]

    def notti(self, coppia: str, lato: int, extra: bool = False) -> np.ndarray:
        k = (coppia, lato, extra)
        if k not in self._notti:
            v = spese.notte(coppia, self.cal, lato) if self.interessi else np.zeros(len(self.cal))
            if extra and lato > 0 and coppia in ("USDTRY", "EURTRY"):
                tre = np.where(self.cal.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
                v = v - 0.20 / 360 * tre
            self._notti[k] = np.asarray(v, float)
        return self._notti[k]


def prepara(tr: dict, conto: Conto, extra: bool = False) -> dict:
    """Aggiunge all'operazione il giorno di chiusura e il valore (in frazione della quota) a ogni 17:00 in cui è aperta, più quello finale."""
    cal = conto.cal.values.astype("datetime64[D]"); i = tr["gi"]
    giorno_uscita = (tr["ny_esce"] + 420 * MIN).astype("datetime64[D]")
    u = min(int(np.searchsorted(cal, giorno_uscita)), len(cal) - 1)          # un'uscita in un giorno di festa va al giorno dopo
    coppia, lato = tr["coppia"], tr["lato"]
    c = conto.cambio(coppia[3:]); c0 = c[max(i - 1, 0)]
    cp = c[np.maximum(np.arange(i, u + 1) - 1, 0)] / c0
    n = conto.notti(coppia, lato, extra)[i:u]
    cum = np.concatenate([[0.0], np.cumsum(n)])
    P = conto.chiusure[coppia][i:u + 1].copy(); P[-1] = tr["pu"]
    v = lato * (P / tr["pe"] - 1) * cp + cum
    tr = dict(tr)
    tr.update(u=u, v=v, cp_fine=float(cp[-1]), lordo=float(lato * (tr["grezzo"] / tr["o"] - 1) * cp[-1]),
              prezzo=float(lato * (tr["pu"] / tr["pe"] - 1) * cp[-1]), pagati=float(n[n < 0].sum()), incassati=float(n[n > 0].sum()),
              netto=float(v[-1]), notti=int(len(n)))
    return tr


def simula(candidate: list, conto: Conto, quota: float = 0.25, limiti: bool = True):
    """Giorno per giorno: conto, quote, limiti. Restituisce serie dei rendimenti, operazioni prese, conteggi."""
    cal = conto.cal; nd = cal.values.astype("datetime64[D]"); n = len(cal)
    per_giorno = [[] for _ in range(n)]
    for tr in candidate: per_giorno[tr["gi"]].append(tr)
    pnl = np.zeros(n); eq = 10000.0; equity = np.zeros(n); aperte, prese = [], []; ultima = {}
    salti = {"leva": 0, "valuta": 0}; leva_max = 0.0; somma_leva = 0.0; somma_pos = 0
    for d in range(n):
        equity[d] = eq
        limite_ora = nd[d].astype("datetime64[m]") + 665 * MIN
        ancora = [p for p in aperte if p["ny_esce"] > limite_ora]            # aperte alle 11:00 di oggi
        occupate = {p["coppia"] for p in aperte if p["ny_esce"] > limite_ora}
        nuove = []
        for tr in sorted(per_giorno[d], key=lambda x: x["coppia"]):
            c = tr["coppia"]
            if c in occupate: continue
            if c in ultima and tr["ny_entra"].astype("datetime64[D]") <= ultima[c]: continue
            N = quota * eq
            if limiti:
                if sum(p["N"] for p in ancora) + N > 5 * eq * (1 + 1e-9): salti["leva"] += 1; continue
                netta = {}
                for p in ancora + [dict(tr, N=N)]:
                    netta[p["coppia"][:3]] = netta.get(p["coppia"][:3], 0) + p["lato"] * p["N"]
                    netta[p["coppia"][3:]] = netta.get(p["coppia"][3:], 0) - p["lato"] * p["N"]
                if any(abs(netta[v]) > 1.5 * eq * (1 + 1e-9) for v in (c[:3], c[3:])): salti["valuta"] += 1; continue
            p = dict(tr, N=N, prima=0.0, eq_entrata=eq); ancora.append(p); nuove.append(p); occupate.add(c)
            ultima[c] = p["ny_esce"].astype("datetime64[D]")
        aperte += nuove; prese += nuove
        if ancora:
            lv = sum(p["N"] for p in ancora) / eq; leva_max = max(leva_max, lv)
        somma_leva += sum(p["N"] for p in ancora) / eq; somma_pos += len(ancora)
        giorno = 0.0; restano = []
        for p in aperte:
            val = p["N"] * p["v"][d - p["gi"]]; giorno += val - p["prima"]; p["prima"] = val
            if p["u"] > d: restano.append(p)
        aperte = restano
        pnl[d] = giorno / eq; eq += giorno
    info = dict(salti, leva_max=leva_max, leva_media=somma_leva / n, posizioni_medie=somma_pos / n)
    return pd.Series(pnl, index=cal), prese, pd.Series(equity, index=cal), info


def prima_passata(coppie, anni, cal, dal, versioni=VERSIONI, doppia: float = 1.0, avviso=None):
    """Una coppia alla volta in memoria: candidate per versione, chiusure, giorni saltati. Il calendario cal serve ai segnali;
    il conto parte da `dal`: le operazioni e le serie restituite sono contate da lì."""
    k = int(cal.searchsorted(pd.Timestamp(dal)))
    cand = {v: {} for v in versioni}; chiusure, salt = {}, {}
    for nome in coppie:
        c = Coppia(nome, anni, cal, doppia)
        chiusure[nome] = c.g["chiusura"].to_numpy()[k:]
        for v in versioni: cand[v][nome] = [dict(t, gi=t["gi"] - k) for t in c.candidate(v) if t["gi"] >= k]
        g = c.g; anno = cal.year
        s = segnali(g["p"], "A")["entra"].to_numpy()
        salt[nome] = pd.DataFrame({"senza_prezzo": g["p"].isna().to_numpy(), "segnale_senza_entrata": (s != 0) & (g["ie"].to_numpy() < 0)}, index=cal).iloc[k:].groupby(anno[k:]).sum()
        del c; gc.collect()
        if avviso: avviso(nome)
    return cand, chiusure, salt
