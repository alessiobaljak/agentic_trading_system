"""Prova 372 (regole: TRECENTOSETTANTADUESIMA.md): dopo un'ora di calo del Bitcoin si vendono le 10 monete più scambiate, per 6 ore.

Uso: python3 -m research.programma7.trecentosettantaduesima            (2021-2024)
Il periodo chiuso solo a prova aperta: `calcola(dal, al)` dopo `lettori.apri(372)`.
"""
from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le
from research.src import vault
from research.src.prove import registra

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentosettantaduesima"
SEME, ESTRAZIONI, DURATA, BTC = 372, 200, 6, "BTCUSDT"
VERSIONI = {"A": dict(soglia=-0.02, quota=0.10, copertura=False), "B": dict(soglia=-0.03, quota=0.10, copertura=False),
            "C": dict(soglia=-0.02, quota=0.05, copertura=True)}
EPOCA = date(1970, 1, 1)
FILTRI = json.loads((QUI.parent / "src" / "minimi_binance.json").read_text())["filtri"]


def giorno(d: date) -> int:
    return (d - EPOCA).days


def anno(g: int) -> int:
    return (EPOCA + timedelta(days=int(g))).year


class Dati:
    def __init__(self, dal: date, al: date):
        """`dal`-`al`: primo e ultimo giorno con posizioni."""
        self.g0, self.g1 = giorno(dal), giorno(al)
        pan = le.giornaliere()
        self.t0, self.nomi = int(pan["t0"]), pan["simboli"]
        self.col = {n: j for j, n in enumerate(self.nomi)}
        vol, chiu = pan["quote_volume"], pan["close"]
        self.vivo_g = np.isfinite(chiu) & (vol > 0)
        self.stimato = pan["funding_stimato"]
        self.uni = {}
        for d in range(self.g0 - 1, self.g1 + 1):
            k = d - self.t0
            buone = np.flatnonzero(self.vivo_g[k - 30:k].all(0))
            med = np.round(np.median(vol[k - 30:k][:, buone], axis=0), 12)
            ordine = sorted(zip(-med, [self.nomi[j] for j in buone]))[:100]
            self.uni[d] = [n for _, n in ordine if n != BTC][:10]
        # griglia oraria dal 31 dicembre 2020 alla fine
        self.h0, self.h1 = (self.g0 - 1) * 24, (self.g1 + 1) * 24
        self.ore, self.fun, self.mancanti = {}, {}, set()
        for n in sorted({BTC} | {x for u in self.uni.values() for x in u}):
            self._carica(n)

    def _carica(self, n):
        idx = range(self.h0, self.h1)
        try:
            d = le.ore(n).reindex(idx)
        except le.DatoMancante:
            self.mancanti.add(f"ore {n}")
            d = pd.DataFrame(np.nan, index=idx, columns=["open", "high", "low", "close"])
        a = d[["open", "high", "low", "close"]].to_numpy(float)
        # ora senza scambi: i quattro prezzi uguali in un giorno a volume zero
        g = np.arange(self.h0, self.h1) // 24 - self.t0
        piatta = (a == a[:, :1]).all(1) & ~self.vivo_g[g, self.col[n]]
        vivo = np.isfinite(a).all(1) & ~piatta
        ultima = d["close"].where(vivo).ffill().to_numpy(float)
        self.ore[n] = (a, vivo, ultima)
        try:
            f = le.funding(n)
            ms = ((f["ts"].to_numpy() + 30_000) // 60_000) * 60_000
            self.fun[n] = (ms, f["tasso"].to_numpy(float))
        except le.DatoMancante:
            self.mancanti.add(f"funding {n}")
            self.fun[n] = None

    def segnali(self, soglia: float) -> np.ndarray:
        """Vero per ogni ora di segnale, dalle 23:00 del giorno prima di `dal` alle 22:00 di `al`."""
        a, vivo, _ = self.ore[BTC]
        r = np.round(a[:, 3] / a[:, 0] - 1, 12)
        return ((r <= soglia) & vivo)[23:len(r) - 1]


def pick(segnali: np.ndarray, h_primo: int) -> list:
    """Un paniere alla volta: preso il segnale s, il prossimo valido è da s+7."""
    out, libero = [], 0
    for s in np.flatnonzero(segnali):
        if s >= libero:
            out.append(h_primo + int(s))
            libero = s + DURATA + 1
    return out


def arrot(q: float, passo) -> float:
    return math.floor(q / passo + 1e-9) * passo if passo else q


def regole_di(n: str):
    f = FILTRI.get(n.split("_prima_del_")[0])
    return (f["passo"], f["valore_minimo"]) if f else (None, 5.0)


def scarto_di(n: str, severo: bool) -> float:
    if severo:
        return 0.001
    return 0.0001 if n in (BTC, "ETHUSDT", "SOLUSDT") else 0.0002


def gamba(d: Dati, n: str, lato: int, q: float, e: int, x_voluta: int, severo: bool, cont: dict) -> dict:
    """Una posizione aperta all'apertura dell'ora e; lato -1 venduto, +1 comprato."""
    a, vivo, ultima = d.ore[n]
    x, tipo = x_voluta, "tempo"
    while x < d.h1 and not vivo[x - d.h0]:
        x += 1
    if x >= d.h1:
        dopo = np.flatnonzero(vivo[e - d.h0:])
        if x_voluta >= d.h1 or e - d.h0 + dopo[-1] >= d.h1 - d.h0 - 1:
            x, tipo = d.h1, "fine periodo"
        else:
            x, tipo = e + int(dopo[-1]) + 1, "fine contratto"
        px = ultima[x - 1 - d.h0]
    else:
        px = a[x - d.h0, 0]
        if x != x_voluta:
            tipo = "uscita rinviata"
    pe = a[e - d.h0, 0]
    sc = scarto_di(n, severo)
    pe_e, px_e = pe * (1 + lato * sc), px * (1 - lato * sc)
    spese_e = q * (pe_e * 0.0005 + pe * sc)
    spese_x = q * (px_e * 0.0005 + px * sc)
    # funding: dopo l'istante d'entrata fino a quello d'uscita compreso; positivo = pagato
    fund = []
    ms_e, ms_x = e * 3_600_000, x * 3_600_000
    if d.fun[n] is not None:
        ms, tassi = d.fun[n]
        for k in range(np.searchsorted(ms, ms_e, "right"), np.searchsorted(ms, ms_x, "right")):
            h = int(ms[k] // 3_600_000)
            if h >= d.h1:
                continue
            p = a[h - d.h0, 0] if vivo[h - d.h0] else ultima[h - 1 - d.h0]
            fund.append((h, lato * tassi[k] * q * p))
    stim = d.fun[n] is None or d.stimato[e // 24 - d.t0:(x - 1) // 24 - d.t0 + 1, d.col[n]].any()
    if stim:  # dato mancante: 0,05% a sfavore per ogni regolamento atteso
        fund = [(h, q * pe * 0.0005) for h in range(e + 1, min(x, d.h1 - 1) + 1) if h % 8 == 0]
        cont["funding_stimato"] += 1
    return dict(n=n, lato=lato, q=q, e=e, x=x, pe=pe, px=px, spese_e=spese_e, spese_x=spese_x, fund=fund, tipo=tipo)


def simula(d: Dati, segnali: list, v: dict, ritardo: int = 0, severo: bool = False, fine: bool = True) -> dict:
    conto, T = 1000.0, d.g1 - d.g0 + 1
    comp = {k: np.zeros(T) for k in ("lordo", "spese", "funding")}  # frazioni del conto del giorno prima
    ops, eventi, picco, dd_ore, dd_peggio, peggior_ora = [], [], 1000.0, 0.0, 0.0, 0.0
    cont = {k: 0 for k in ("senza_ora", "sotto_minimo", "paniere_senza_bitcoin", "funding_stimato", "entrata_oltre_fine")}
    flussi = {}  # giorno -> [lordo, spese, funding] in USDT
    for s in segnali:
        e, x = s + 1 + ritardo, s + 1 + DURATA + ritardo
        if e >= d.h1 or e < d.g0 * 24:
            cont["entrata_oltre_fine"] += 1
            continue
        g_segnale = s // 24
        gambe = []
        for n in d.uni[g_segnale]:
            a, vivo, _ = d.ore[n]
            if not vivo[e - d.h0]:
                cont["senza_ora"] += 1
                continue
            passo, minimo = regole_di(n)
            q = arrot(v["quota"] * conto / a[e - d.h0, 0], passo)
            if q <= 0 or q * a[e - d.h0, 0] < minimo:
                cont["sotto_minimo"] += 1
                continue
            gambe.append(gamba(d, n, -1, q, e, x, severo, cont))
        if not gambe:
            continue
        cop = None
        if v["copertura"]:
            a, vivo, _ = d.ore[BTC]
            valore = sum(g["q"] * g["pe"] for g in gambe)
            q = arrot(valore / a[e - d.h0, 0], 0.001) if vivo[e - d.h0] else 0.0
            if q <= 0 or q * a[e - d.h0, 0] < regole_di(BTC)[1]:
                cont["paniere_senza_bitcoin"] += 1
                continue
            cop = gamba(d, BTC, 1, q, e, x, severo, cont)
        tutte = gambe + ([cop] if cop else [])
        # percorso orario: chiusure e prezzi peggiori
        xm = max(g["x"] for g in tutte)
        chiusure, peggio = np.full(xm - e, conto), np.full(xm - e, conto)
        ore_h = np.arange(e, xm)
        for g in tutte:
            a, vivo, ultima = d.ore[g["n"]]
            i = ore_h - d.h0
            aperta = ore_h < g["x"]
            u = ultima[i]
            cattivo = np.where(vivo[i], a[i, 2] if g["lato"] > 0 else a[i, 1], u)
            pagato = np.zeros(len(ore_h))
            for h, f in g["fund"]:
                pagato[ore_h >= h - 1] += f
            chiuso = g["lato"] * g["q"] * (g["px"] - g["pe"]) - g["spese_e"] - g["spese_x"] - sum(f for _, f in g["fund"])
            chiusure += np.where(aperta, g["lato"] * g["q"] * (u - g["pe"]) - g["spese_e"] - pagato, chiuso)
            peggio += np.where(aperta, g["lato"] * g["q"] * (cattivo - g["pe"]) - g["spese_e"] - pagato, chiuso)
        for c, p in zip(chiusure, peggio):
            dd_peggio = min(dd_peggio, p / picco - 1)
            peggior_ora = min(peggior_ora, p / conto - 1)
            picco = max(picco, c)
            dd_ore = min(dd_ore, c / picco - 1)
        # flussi per giorno: il valore a mezzanotte tiene l'ultima chiusura; entrate e uscite delle 00:00 sono del giorno che comincia
        for g in tutte:
            a, vivo, ultima = d.ore[g["n"]]
            ge, gx = g["e"] // 24, min(g["x"] // 24, d.g1)
            prima = g["pe"]
            for gg in range(ge, gx + 1):
                ora = g["px"] if gg == gx else ultima[(gg + 1) * 24 - 1 - d.h0]
                f = flussi.setdefault(gg, [0.0, 0.0, 0.0])
                f[0] += g["lato"] * g["q"] * (ora - prima)
                prima = ora
            flussi[ge][1] += g["spese_e"]
            flussi[gx][1] += g["spese_x"]
            for h, val in g["fund"]:
                flussi.setdefault(min((h - 1) // 24, d.g1), [0.0, 0.0, 0.0])[2] += val
        # operazioni: la moneta con la sua parte di Bitcoin
        valore = sum(g["q"] * g["pe"] for g in gambe)
        netto_ev = 0.0
        for g in gambe:
            parti = [(g, 1.0)] + ([(cop, g["q"] * g["pe"] / valore)] if cop else [])
            lordo = sum(w * z["lato"] * z["q"] * (z["px"] - z["pe"]) for z, w in parti)
            spese = sum(w * (z["spese_e"] + z["spese_x"]) for z, w in parti)
            fnd = sum(w * sum(f for _, f in z["fund"]) for z, w in parti)
            netto = lordo - spese - fnd
            netto_ev += netto
            ops.append(dict(giorno=min(g["x"] // 24, d.g1), entrata_ora=g["e"], moneta=g["n"], netto=netto, lordo=lordo, spese=spese,
                            funding=fnd, valore=g["q"] * g["pe"], conto=conto, ore=g["x"] - g["e"], uscita=g["tipo"]))
        eventi.append(dict(giorno=e // 24, ora=e % 24, monete=len(gambe), netto=netto_ev / conto))
        conto += netto_ev
        if conto <= 0:
            cont["conto_a_zero"] = int(x // 24)
            break
    eq = 1000.0
    for k in range(T):
        f = flussi.get(d.g0 + k)
        if f:
            comp["lordo"][k], comp["spese"][k], comp["funding"][k] = (z / eq for z in f)
            eq += f[0] - f[1] - f[2]
    gio = pd.DataFrame(comp, index=pd.Index(range(d.g0, d.g1 + 1), name="giorno"))
    gio.insert(0, "netto", gio["lordo"] - gio["spese"] - gio["funding"])
    assert "conto_a_zero" in cont or abs(eq - conto) < 1e-6
    return dict(giorni=gio, ops=pd.DataFrame(ops), eventi=pd.DataFrame(eventi), dd_ore=dd_ore, dd_peggio=dd_peggio, peggior_ora=peggior_ora,
                cont=cont, finale=conto)


def settimane(netto: pd.Series) -> pd.Series:
    lun = ((netto.index.to_numpy() + 3) // 7) * 7 - 3
    g = netto.groupby(lun)
    s = (1 + netto).groupby(lun).prod() - 1
    s = s[g.size() == 7]  # solo settimane intere
    s.index.name = "settimana"
    return s.rename("netto")


def misure(netto: pd.Series) -> dict:
    s = settimane(netto)
    eq = (1 + netto).cumprod()
    picco = np.maximum.accumulate(np.maximum(eq.to_numpy(), 1.0))
    anni = np.array([anno(g) for g in netto.index])
    return dict(composto=float(eq.iloc[-1] - 1), somma=float(s.sum()), sharpe_g=float(netto.mean() / netto.std() * math.sqrt(365)),
                sharpe_s=float(s.mean() / s.std() * math.sqrt(52)), discesa=float((eq.to_numpy() / picco - 1).min()),
                anni={int(a): float((1 + netto[anni == a]).prod() - 1) for a in sorted(set(anni))})


def calcola(dal: date = date(2021, 1, 1), al: date = date(2024, 12, 31)):
    RIS.mkdir(exist_ok=True)
    d = Dati(dal, al)
    rng = np.random.default_rng(SEME)
    tutto, serie = {}, {}
    for nome, v in VERSIONI.items():
        seg = d.segnali(v["soglia"])
        h_primo = d.g0 * 24 - 1
        scelti = pick(seg, h_primo)
        r = simula(d, scelti, v)
        gio, ops, ev = r["giorni"], r["ops"], r["eventi"]
        s = settimane(gio["netto"])
        vault_s = s.copy()
        if al <= vault.FINE_SVILUPPO:
            vault.controlla_serie(gio, "giorni")
            vault.controlla_serie(vault_s, "settimane")
        gio.to_csv(RIS / f"giorni_{nome}.csv")
        s.to_csv(RIS / f"settimane_{nome}.csv")
        ops.to_csv(RIS / f"operazioni_{nome}.csv", index=False)
        serie[f"372 {nome}"] = s
        out = misure(gio["netto"])
        anni_g = np.array([anno(g) for g in gio.index])
        anni_o = ops["giorno"].map(anno)
        anni_e = ev["giorno"].map(anno)
        frazione = ops["netto"] / ops["valore"]
        per_anno = {}
        for a in sorted(set(anni_g)):
            o, f = ops[anni_o == a], frazione[anni_o == a]
            g = gio[anni_g == a]
            per_anno[int(a)] = dict(netto_composto=out["anni"][int(a)], netto_somma=float(g["netto"].sum()), lordo=float(g["lordo"].sum()),
                                    spese=float(g["spese"].sum()), funding=float(g["funding"].sum()), eventi=int((anni_e == a).sum()),
                                    operazioni=len(o), ore_medie=float(o["ore"].mean()), vinte=float((f > 0).mean()),
                                    vincita_media=float(f[f > 0].mean()), perdita_media=float(f[f <= 0].mean()))
        out.update(per_anno=per_anno, eventi=len(ev), operazioni=len(ops), segnali_grezzi=int(seg.sum()), segnali_presi=len(scelti),
                   spese=float(gio["spese"].sum()), funding=float(gio["funding"].sum()), lordo=float(gio["lordo"].sum()),
                   costo_medio=float((ops["spese"] / ops["valore"]).mean()), netto_medio_op=float(frazione.mean()),
                   lordo_medio_op=float((ops["lordo"] / ops["valore"]).mean()), vinte=float((frazione > 0).mean()),
                   vinta_media=float(frazione[frazione > 0].mean()), persa_media=float(frazione[frazione <= 0].mean()),
                   ore_medie=float(ops["ore"].mean()), uscite=ops["uscita"].value_counts().to_dict(), contatori=r["cont"],
                   conto_finale=r["finale"], discesa_ore=r["dd_ore"], discesa_prezzi_peggiori=r["dd_peggio"],
                   peggior_paniere_ai_prezzi_peggiori=r["peggior_ora"],
                   peggiori_operazioni=[[str(EPOCA + timedelta(days=int(o.giorno))), o.moneta, round(o.netto / o.valore, 4)]
                                        for o in ops.assign(f=frazione).nsmallest(5, "f").itertuples()],
                   peggiori_panieri=[[str(EPOCA + timedelta(days=int(o.giorno))), round(o.netto, 4)] for o in ev.nsmallest(5, "netto").itertuples()],
                   fuori_esame=dict(inizio=float((1 + gio["netto"].iloc[:3]).prod() - 1), fine=float((1 + gio["netto"].iloc[-2:]).prod() - 1)))
        # controlli scritti prima
        migliori = gio["netto"].nlargest(5).index
        senza = gio["netto"].copy()
        senza[migliori] = 0.0
        out["controlli"] = dict(ritardo=misure(simula(d, scelti, v, ritardo=1)["giorni"]["netto"]),
                                severo=misure(simula(d, scelti, v, severo=True)["giorni"]["netto"]), senza_5_giorni=misure(senza))
        N = len(seg)
        caso = []
        for k in rng.choice(np.arange(1, N), size=ESTRAZIONI, replace=False):
            z = simula(d, pick(np.roll(seg, int(k)), h_primo), v)["giorni"]["netto"]
            m = misure(z)
            caso.append((int(k), m["composto"], m["sharpe_s"]))
        caso = pd.DataFrame(caso, columns=["scorrimento", "composto", "sharpe_s"])
        caso.to_csv(RIS / f"caso_{nome}.csv", index=False)
        out["caso"] = dict(estrazioni=ESTRAZIONI, sopra_composto=int((caso["composto"] >= out["composto"]).sum()),
                           sopra_sharpe=int((caso["sharpe_s"] >= out["sharpe_s"]).sum()),
                           mediana_composto=float(caso["composto"].median()), q95_composto=float(caso["composto"].quantile(0.95)),
                           mediana_sharpe=float(caso["sharpe_s"].median()), q95_sharpe=float(caso["sharpe_s"].quantile(0.95)))
        tutto[nome] = out
    esame = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for nome, v in VERSIONI.items():
        tutto[nome]["esame"] = esame[f"372 {nome}"]["in_vigore"]
    (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float))
    (RIS / "universo.json").write_text(json.dumps({"dati_mancanti": sorted(d.mancanti),
                                                  "giorni_con_meno_di_10": sum(len(u) < 10 for u in d.uni.values())}))
    return tutto, d


def main():
    tutto, d = calcola()
    for nome, v in VERSIONI.items():
        m = tutto[nome]
        e = m["esame"]
        breve = {k: m[k] for k in ("composto", "somma", "sharpe_s", "discesa_ore", "eventi", "operazioni")}
        esito = e.get("esito", "?")
        registra("trecentosettantaduesima", nome, dict(v, ore=DURATA, monete=10), "1h", m["eventi"],
                 dict(breve, esame=e), str(esito), "2021-2024, regole TRECENTOSETTANTADUESIMA.md", seme=SEME)
        print(nome, json.dumps({k: round(float(x), 4) for k, x in breve.items()}))
        print(" esame", json.dumps(e, ensure_ascii=False, default=float)[:700])
        print(" anni", {a: (round(x["netto_composto"], 4), x["eventi"]) for a, x in m["per_anno"].items()})
    print("mancanti", sorted(d.mancanti))


if __name__ == "__main__":
    main()
