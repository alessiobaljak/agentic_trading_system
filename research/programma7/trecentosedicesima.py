"""Prova 316: la tendenza di un giorno pesata per il volume (regole in TRECENTOSEDICESIMA.md, con «Chiuso prima del calcolo»).

Solo periodo di sviluppo (fino al 31 dicembre 2024). Nessun sorteggio: il risultato si riproduce da commit e dati.
Uso: python3 -m research.programma7.trecentosedicesima [--registra]
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella, seconda as sc, terza as te
from research.src import prove, vault

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentosedicesima"
CAPITALE, COMMISSIONE, TETTO_LATO = 1000.0, 0.0005, 0.5
VARIANTI = {"A": {"J": 1, "tetto": None}, "B": {"J": 7, "tetto": None}, "C": {"J": 1, "tetto": 0.10}}
FUORI = {"BTCDOMUSDT", "DEFIUSDT", "USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT"}
ANNI = (2021, 2022, 2023, 2024)
ATTESI = {"A": (305, 268, 311, 313), "B": (290, 278, 316, 318), "C": (305, 268, 311, 313)}


class Dati:
    def __init__(self):
        p = vault.pannello_sviluppo()
        self.t0 = int(p["t0"])
        self.nomi = p["simboli"]
        self.O, self.H, self.L, self.C, self.V = (p[k] for k in ("open", "high", "low", "close", "quote_volume"))
        self.T, self.S = self.C.shape
        assert self.t0 + self.T - 1 == vault.GIORNO_FINE
        base = [sc.simbolo_base(n)[0] for n in self.nomi]
        self.minimo = np.array([100.0 if b == "BTCUSDT" else 20.0 if b == "ETHUSDT" else 5.0 for b in base])
        self.scarto = np.array([0.0001 if b in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for b in base])
        self.costo = COMMISSIONE + self.scarto
        self.g0 = sc.giorno(2021, 1, 1) - self.t0
        self.scambia = np.isfinite(self.O) & (np.nan_to_num(self.V) > 0)
        attivo = (np.nan_to_num(self.V) > 0) & np.isfinite(self.C)
        # ultima chiusura con scambi fino al giorno t compreso; ultimo giorno con scambi di ogni moneta
        self.chius = pd.DataFrame(np.where(attivo, self.C, np.nan)).ffill().to_numpy()
        self.ultimo = np.array([np.flatnonzero(attivo[:, j]).max() if attivo[:, j].any() else -1 for j in range(self.S)])
        escluse = np.array([b in FUORI for b in base])
        self.U = {}
        for t in range(self.g0, self.T):
            w = self.V[t - 30:t]
            c = np.flatnonzero((np.nan_to_num(w) > 0).all(0) & ~escluse)
            med = np.median(w[:, c], axis=0)
            self.U[t] = c[np.argsort(-med, kind="stable")][:100]
        self.ore, self.reg = {}, {}
        mai = sorted({int(j) for u in self.U.values() for j in u})
        for j in mai:
            nome = self.nomi[j]
            o = vault.ore_sviluppo(nome)
            if len(o):
                s = o["open"][~o.index.duplicated()]
                self.ore[j] = dict(zip(s.index.to_numpy(np.int64).tolist(), s.to_numpy(float).tolist()))
            else:
                self.ore[j] = {}
            b, dal, al = sc.simbolo_base(nome, p["rilanci"])
            a = sc._regolamenti(b, api=False)[0]
            h = np.rint(a["ts"].to_numpy(np.int64) / 3_600_000).astype(np.int64)
            ok = h < vault.ORA_FINE                                     # nessun regolamento dal 1° gennaio 2025
            if dal is not None:
                ok &= h >= dal * 24
            if al is not None:
                ok &= h <= al * 24
            self.reg[j] = (h[ok], a["tasso"].to_numpy(float)[ok])


def pesi(d: Dati, t: int, J: int, tetto, uguali: bool = False):
    """Il peso obiettivo (sul capitale) delle monete per la decisione del giorno ``t``, con i soli giorni fino a ``t-1``."""
    u = d.U[t]
    r = d.C[t - 1, u] / d.C[t - 1 - J, u] - 1
    v = d.V[t - J:t, u].sum(0)
    w = np.zeros(d.S)
    su, giu = r > 0, r < 0
    if su.sum() < 5 or giu.sum() < 5:
        return w, False
    for m, segno in ((su, 1), (giu, -1)):
        x = np.full(m.sum(), TETTO_LATO / m.sum()) if uguali else v[m] / v[m].sum() * TETTO_LATO
        if tetto:
            fisse = np.zeros(len(x), bool)
            while (x > tetto + 1e-12).any():
                fisse |= x >= tetto - 1e-12
                libero = TETTO_LATO - tetto * fisse.sum()
                x = np.where(fisse, tetto, x)
                if (~fisse).any():
                    x[~fisse] *= libero / x[~fisse].sum()
        w[u[m]] = segno * x
    return w, True


def simula(d: Dati, J: int, tetto, uguali: bool = False, ritardo: bool = False) -> dict:
    S, T, g0 = d.S, d.T, d.g0
    n = T - g0
    q = np.zeros(S)
    segno_pos = np.zeros(S, int)
    marca = np.zeros(S)
    E = CAPITALE
    Eo = np.full(n + 1, np.nan)                      # valore all'apertura (o alle 01:00), prima degli scambi
    voci = {k: np.zeros((n, 2)) for k in ("lordo", "spese", "funding")}      # colonne: comprato, venduto
    scambiato, peggiore = np.zeros(n), np.zeros(n)
    operati = np.zeros(n, bool)
    aperte, chiuse = {}, []
    conta = dict(sotto_minimo=0, differenze_saltate=0, senza_scambi=0, listino=0, ore_mancanti=0,
                 funding_mancante_posizioni=0, giorni_senza_posizioni=0, giorni_tetto_100=0)
    posizioni, peso_max = np.zeros(n), np.zeros(n)

    def chiudi(j, i, tipo):
        o = aperte.pop(j)
        o.update(chiuso=i, durata=i - o["aperto"], tipo=tipo, netto=o["lordo"] - o["spese"] - o["funding"])
        chiuse.append(o)

    for i in range(n):
        t = g0 + i
        abs_t = d.t0 + t
        w, attivo = pesi(d, t, J, tetto, uguali)
        operati[i] = attivo
        # prezzo di esecuzione: apertura se la moneta scambia, altrimenti ultima chiusura con scambi
        prezzo = np.where(d.scambia[t], d.O[t], d.chius[t - 1])
        if ritardo:
            for j in set(np.flatnonzero(q != 0).tolist()) | set(np.flatnonzero(w != 0).tolist()):
                if d.scambia[t, j]:
                    x = d.ore[j].get(abs_t * 24 + 1)
                    if x is None or not np.isfinite(x):
                        conta["ore_mancanti"] += 1
                    else:
                        prezzo[j] = x
        # 1. guadagno dei prezzi fino all'esecuzione di oggi (appartiene al giorno di prima)
        held = np.flatnonzero(q != 0)
        g = q[held] * (prezzo[held] - marca[held])
        for j, x in zip(held, g):
            lato = 0 if q[j] > 0 else 1
            if i:
                voci["lordo"][i - 1, lato] += x
            aperte[j]["lordo"] += x
        E += g.sum()
        marca[held] = prezzo[held]
        Eo[i] = E
        if E <= 0:
            raise SystemExit(f"conto a zero il {sc.data(abs_t)}")
        # 2. obiettivi e scambi
        bersaglio = w * E
        piccolo = (w != 0) & (np.abs(bersaglio) < d.minimo)
        conta["sotto_minimo"] += int(piccolo.sum())
        bersaglio[piccolo] = 0.0
        nell_u = set(d.U[t].tolist())
        for j in np.flatnonzero((bersaglio != 0) | (q != 0)):
            px = prezzo[j]
            attuale = q[j] * px if q[j] else 0.0
            obiettivo = bersaglio[j]
            fine_serie = d.ultimo[j] < t
            if not d.scambia[t, j]:
                conta["senza_scambi"] += 1
                if not (fine_serie and q[j]):
                    continue
                obiettivo = 0.0
                conta["listino"] += 1
            cambio = attuale * obiettivo < 0
            chiusura = obiettivo == 0 and q[j] != 0
            diff = obiettivo - attuale
            if not (cambio or chiusura) and abs(diff) < d.minimo[j]:
                conta["differenze_saltate"] += 1
                continue
            scambiato[i] += abs(diff)
            c = d.costo[j]
            lato_vecchio = 0 if q[j] > 0 else 1
            lato_nuovo = 0 if obiettivo > 0 else 1
            if q[j] and (cambio or chiusura):
                spesa = abs(attuale) * c
                voci["spese"][i, lato_vecchio] += spesa
                aperte[j]["spese"] += spesa
                E -= spesa
                if fine_serie:
                    tipo = "listino"
                elif not attivo:
                    tipo = "contanti"
                elif j not in nell_u:
                    tipo = "universo"
                elif not cambio and piccolo[j] and np.sign(w[j]) == np.sign(attuale):
                    tipo = "sotto il minimo"
                else:
                    tipo = "segno"
                chiudi(j, i, tipo)
                resto = abs(obiettivo)
            else:
                resto = abs(diff)
            if obiettivo != 0:
                spesa = resto * c
                voci["spese"][i, lato_nuovo] += spesa
                if j not in aperte:
                    aperte[j] = dict(simbolo=d.nomi[j], lato=lato_nuovo, aperto=i, lordo=0.0, spese=0.0, funding=0.0)
                aperte[j]["spese"] += spesa
                E -= spesa
            q[j] = obiettivo / px if obiettivo else 0.0
            marca[j] = px
        held = np.flatnonzero(q != 0)
        posizioni[i] = len(held)
        peso_max[i] = np.abs(q[held] * marca[held]).max() / Eo[i] if len(held) else 0.0
        conta["giorni_senza_posizioni"] += int(not len(held))
        # prezzi peggiori: comprate al minimo del giorno, vendute al massimo (solo valutazione)
        estremo = np.where(q[held] > 0, d.L[t, held], d.H[t, held])
        estremo = np.where(d.scambia[t, held], estremo, marca[held])
        peggiore[i] = E + float((q[held] * (estremo - marca[held])).sum())
        # 3. funding dei regolamenti dopo l'esecuzione di oggi e fino a quella di domani compresa
        da = abs_t * 24 + (1 if ritardo else 0)
        a = da + 24
        for j in held:
            h, tasso = d.reg[j]
            lo, hi = np.searchsorted(h, da, "right"), np.searchsorted(h, a, "right")
            if hi == lo:
                conta["funding_mancante_posizioni"] += 1
                continue
            lato = 0 if q[j] > 0 else 1
            for k in range(lo, hi):
                px = d.ore[j].get(int(h[k]))
                if px is None or not np.isfinite(px):
                    px = d.chius[int(h[k]) // 24 - 1 - d.t0, j]
                pag = q[j] * px * tasso[k]
                voci["funding"][i, lato] += pag
                aperte[j]["funding"] += pag
                E -= pag
    # chiusura di tutto alla chiusura del 31 dicembre 2024
    held = np.flatnonzero(q != 0)
    for j in held:
        px = d.chius[T - 1, j]
        lato = 0 if q[j] > 0 else 1
        x = q[j] * (px - marca[j])
        spesa = abs(q[j] * px) * d.costo[j]
        voci["lordo"][n - 1, lato] += x
        voci["spese"][n - 1, lato] += spesa
        aperte[j]["lordo"] += x
        aperte[j]["spese"] += spesa
        scambiato[n - 1] += abs(q[j] * px)
        E += x - spesa
        chiudi(j, n, "fine")
    Eo[n] = E
    netto = sum(voci["lordo"].sum(1) if k == "lordo" else -voci[k].sum(1) for k in voci)
    assert np.allclose(np.diff(Eo), netto, atol=1e-6), "il conto non torna"
    giorni = np.arange(n) + d.t0 + g0
    return dict(Eo=Eo, giorni=giorni, voci=voci, scambiato=scambiato, peggiore=peggiore, operati=operati,
                operazioni=pd.DataFrame(chiuse), conta=conta, posizioni=posizioni, peso_max=peso_max)


def settimane(s: dict) -> pd.Series:
    r = pd.Series(s["Eo"][1:] / s["Eo"][:-1] - 1, index=s["giorni"])
    lun = asticella._lunedi(r.index)
    w = (1 + r).groupby(lun).prod() - 1
    w = w[(w.index >= sc.giorno(2021, 1, 4)) & (w.index <= sc.giorno(2024, 12, 23))]
    assert len(w) == 208
    vault.controlla_serie(w, "settimane")
    w.index.name = "lunedi"
    return w.rename("netto")


def discesa(eq: np.ndarray) -> float:
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_anno(d: Dati, s: dict) -> dict:
    anni = pd.to_datetime(s["giorni"] * 86400, unit="s").year.to_numpy()
    op = s["operazioni"]
    aperto = anni[op["aperto"].to_numpy()]
    chiuso = anni[np.minimum(op["chiuso"].to_numpy(), len(anni) - 1)]
    r = s["Eo"][1:] / s["Eo"][:-1] - 1
    out = {}
    for a in ANNI:
        i = np.flatnonzero(anni == a)
        E0, E1 = s["Eo"][i[0]], s["Eo"][i[-1] + 1]
        o = op[chiuso == a]
        v, p = o["netto"][o["netto"] > 0], o["netto"][o["netto"] <= 0]
        x = dict(netto=E1 / E0 - 1, capitale_inizio=E0, capitale_fine=E1,
                 giorni_operati=int(s["operati"][i].sum()), entrate=int((aperto == a).sum()), chiuse=len(o),
                 durata_media=o["durata"].mean(), quota_vinte=len(v) / max(1, len(o)),
                 vincita_media_usdt=v.mean(), perdita_media_usdt=p.mean(), perdita_peggiore_usdt=o["netto"].min(),
                 giorno_peggiore=r[i].min(), discesa=discesa(s["Eo"][i[0]:i[-1] + 2]),
                 ricambio_medio=float((s["scambiato"][i] / s["Eo"][i]).mean()),
                 posizioni_medie=float(s["posizioni"][i].mean()),
                 uscite={k: int(n) for k, n in o["tipo"].value_counts().items()})
        for k, m in s["voci"].items():
            x[k] = m[i].sum() / E0
            x[k + "_comprato"], x[k + "_venduto"] = m[i, 0].sum() / E0, m[i, 1].sum() / E0
        out[a] = x
    return out


def misure(d: Dati, s: dict) -> dict:
    w = settimane(s)
    r = pd.Series(s["Eo"][1:] / s["Eo"][:-1] - 1, index=s["giorni"])
    peggio = s["peggiore"] / s["Eo"][:-1] - 1
    cima = np.maximum.accumulate(s["Eo"][:-1])
    anni = pd.to_datetime(s["giorni"] * 86400, unit="s").year.to_numpy()
    op = s["operazioni"]
    dieci = [dict(giorno=sc.data(int(g)), rendimento=float(r[g]), ai_prezzi_peggiori=float(peggio[g - s["giorni"][0]]),
                  comprate=int(n_su), vendute=int(n_giu))
             for g in r.nsmallest(10).index for n_su, n_giu in [lati(d, int(g), s)]]
    return dict(settimane=te.numeri_settimana(w), capitale_finale=float(s["Eo"][-1]),
                netto_totale=float(s["Eo"][-1] / CAPITALE - 1), discesa_giornaliera=discesa(s["Eo"]),
                discesa_prezzi_peggiori=float((s["peggiore"] / cima - 1).min()),
                giorno_peggiore_prezzi_peggiori=float(peggio.min()),
                peggiori_per_anno={int(a): float(peggio[anni == a].min()) for a in ANNI},
                operazioni=len(op), durata_media=float(op["durata"].mean()), quota_vinte=float((op["netto"] > 0).mean()),
                posizioni_medie=float(s["posizioni"].mean()), posizioni_max=int(s["posizioni"].max()),
                peso_massimo_mediano=float(np.median(s["peso_max"][s["operati"]])),
                ricambio_medio=float((s["scambiato"] / s["Eo"][:-1]).mean()), conta=s["conta"], per_anno=per_anno(d, s),
                dieci_giorni_peggiori=dieci,
                operazioni_peggiori=op.nsmallest(5, "netto")[["simbolo", "lato", "durata", "netto", "tipo"]]
                .assign(chiuso=[sc.data(int(s["giorni"][0] + c)) for c in op.nsmallest(5, "netto")["chiuso"]])
                .to_dict("records"))


def lati(d: Dati, g: int, s: dict) -> tuple:
    """Quante monete comprate e vendute dal segnale del giorno ``g`` (di variante, con J salvato in ``s``)."""
    t = g - d.t0
    w, _ = pesi(d, t, s["J"], s["tetto"])
    return int((w > 0).sum()), int((w < 0).sum())


def main():
    warnings.simplefilter("ignore", RuntimeWarning)
    d = Dati()
    anni = pd.to_datetime((np.arange(d.g0, d.T) + d.t0) * 86400, unit="s").year.to_numpy()
    # cancello: la tabella dei giorni, scarto ammesso 1%
    for k, p in VARIANTI.items():
        attivi = np.array([pesi(d, t, p["J"], p["tetto"])[1] for t in range(d.g0, d.T)])
        trovati = tuple(int(attivi[anni == a].sum()) for a in ANNI)
        if any(abs(x / y - 1) > 0.01 for x, y in zip(trovati, ATTESI[k])):
            raise SystemExit(f"cancello non superato: variante {k} {trovati} contro {ATTESI[k]}")
        print("cancello", k, trovati)
    RIS.mkdir(exist_ok=True)
    out, serie = {}, {}
    prove_da_fare = [(k, p, {}) for k, p in VARIANTI.items()]
    prove_da_fare += [(k + "_ritardo", p, {"ritardo": True}) for k, p in VARIANTI.items()]
    prove_da_fare += [("A_pesi_uguali", VARIANTI["A"], {"uguali": True})]
    for nome, p, extra in prove_da_fare:
        s = simula(d, p["J"], p["tetto"], **extra)
        s.update(p)
        out[nome] = misure(d, s)
        if nome in VARIANTI:
            serie["316 " + nome] = settimane(s)
            serie["316 " + nome].to_csv(RIS / f"settimane_{nome}.csv.gz")
            s["operazioni"].assign(aperto=lambda o: [sc.data(int(s["giorni"][0] + x)) for x in o["aperto"]],
                                   chiuso=lambda o: [sc.data(int(min(s["giorni"][0] + x, s["giorni"][-1]))) for x in o["chiuso"]]) \
                .pipe(lambda o: o.assign(giorno_uscita=(pd.to_datetime(o["chiuso"]) - pd.Timestamp("1970-01-01")).dt.days)) \
                .pipe(lambda o: o[["giorno_uscita"] + [c for c in o.columns if c != "giorno_uscita"]].sort_values("giorno_uscita", kind="stable")) \
                .to_csv(RIS / f"operazioni_{nome}.csv.gz", index=False)   # il giorno di uscita in prima colonna: tests/test_vault.py
            giorn = pd.DataFrame({"capitale": s["Eo"][1:], "netto": s["Eo"][1:] / s["Eo"][:-1] - 1,
                                  "peggiore": s["peggiore"] / s["Eo"][:-1] - 1, "operato": s["operati"],
                                  **{k: m.sum(1) for k, m in s["voci"].items()}}, index=s["giorni"])
            vault.controlla_serie(giorn)
            giorn.to_csv(RIS / f"giorni_{nome}.csv.gz", index_label="giorno")
    # esame senza leggere le serie delle altre prove; i numeri non ufficiali non si salvano
    es = asticella.esame(serie, list(serie), base=({}, []))
    for k in VARIANTI:
        c = es["candidate"]["316 " + k]
        out[k]["esame"] = {**c["in_vigore"], "misure": c["misure"]}
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    if "--registra" in sys.argv:
        for k, p in VARIANTI.items():
            m, e = out[k], out[k]["esame"]
            prove.registra("316", k, {**p, "universo": 100, "capitale": CAPITALE}, "1d", sum(int(x["giorni_operati"]) for x in m["per_anno"].values()),
                           {"netto_totale": round(m["netto_totale"], 4), "discesa": round(m["discesa_giornaliera"], 4),
                            "sharpe_52": round(e["misure"]["sharpe"], 3), "t_robusto": round(e["t"], 3),
                            "probabilita": round(e["probabilita"], 4),
                            "per_anno_composto": {str(a): round(float(x["netto"]), 4) for a, x in m["per_anno"].items()}},
                           e["esito"], "solo sviluppo 2021-2024; giorni operati")
    for k, m in out.items():
        e = m.get("esame", {})
        print(k, "netto %+.3f disc %.3f" % (m["netto_totale"], m["discesa_giornaliera"]),
              " ".join("%+.3f" % x["netto"] for x in m["per_anno"].values()),
              ("t %.2f p %.3f sh %.2f" % (e["t"], e["probabilita"], e["misure"]["sharpe"])) if e else
              "sh %.2f" % m["settimane"]["sharpe"])


if __name__ == "__main__":
    main()
