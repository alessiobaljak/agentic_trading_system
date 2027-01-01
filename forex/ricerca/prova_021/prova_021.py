"""Prova 021: la valuta dopo la decisione della sua banca centrale. Regole in REGOLE.md, letture in AMBIGUITA.md. Solo 2016-2024.

    python3 -m forex.ricerca.prova_021.prova_021 controllo     segnali, conteggi e operazioni per il controllo a mano
    python3 -m forex.ricerca.prova_021.prova_021 calcolo       le tre versioni, le serie e le tabelle"""
from __future__ import annotations
import sys
import json
import datetime as dt
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.esame import esame, sharpe

QUI = Path(__file__).parent
PASSAGGIO = QUI.parent / "dati" / "p021"
NY = "America/New_York"
FUSO = {"FED": NY, "BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
        "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
VALUTA = {"FED": "USD", "BCE": "EUR", "BOE": "GBP", "BOJ": "JPY", "RBA": "AUD", "SNB": "CHF", "RIKSBANK": "SEK", "NORGES": "NOK"}
OTTO = "USD EUR GBP JPY CHF AUD NZD CAD".split()
QUOTA, TETTO, SOGLIA, GIORNI_MEDIANA, MINIMO = 2.4, 5.0, 2.0, 60, 40
MINUTO = 60_000_000_000
CAL = dati.calendario()
CAL_LUNGO = pd.bdate_range("2016-01-01", "2025-01-15")
CAL_LUNGO = CAL_LUNGO[~(((CAL_LUNGO.month == 12) & (CAL_LUNGO.day == 25)) | ((CAL_LUNGO.month == 1) & (CAL_LUNGO.day == 1)))]
CAL_SET = set(CAL_LUNGO)


def paniere(v: str) -> list:
    """(coppia, segno): +1 se la valuta che decide è la prima della coppia."""
    altre = ["USD", "EUR"] if v in ("SEK", "NOK") else [a for a in OTTO if a != v]
    return [(v + a, 1) if v + a in TUTTE else (a + v, -1) for a in altre if v + a in TUTTE or a + v in TUTTE]


class Prezzi:
    def __init__(self, coppia):
        d = dati.minuti(coppia)
        self.t = d.index.as_unit("ns").asi8
        self.o, self.c = d["o"].to_numpy(), d["c"].to_numpy()

    def primo(self, da, entro_minuti=None):
        """Indice del primo minuto che comincia da `da` (ns); -1 se non c'è (o se arriva troppo tardi)."""
        i = np.searchsorted(self.t, da)
        if i >= len(self.t) or (entro_minuti is not None and self.t[i] >= da + entro_minuti * MINUTO): return -1
        return int(i)

    def chiusure(self, da: np.ndarray) -> np.ndarray:
        """Chiusura dell'ultimo minuto cominciato fra da-5 e da-1; NaN se non c'è."""
        i = np.searchsorted(self.t, da) - 1
        ok = (i >= 0) & (self.t[np.maximum(i, 0)] >= da - 5 * MINUTO)
        return np.where(ok, self.c[np.maximum(i, 0)], np.nan)


def carica() -> dict:
    return {c: Prezzi(c) for c in sorted({c for v in VALUTA.values() for c, _ in paniere(v)})}


def istanti(giorni: pd.DatetimeIndex, ora: str, fuso: str) -> np.ndarray:
    h, m = map(int, ora.split(":"))
    return (giorni + pd.Timedelta(hours=h, minutes=m)).tz_localize(fuso).tz_convert("UTC").tz_localize(None).as_unit("ns").asi8


def finestra(banca: str) -> int:
    return 180 if banca == "BOJ" else 60


def calendario_banche() -> pd.DataFrame:
    return pd.read_csv(QUI / "calendario.csv", parse_dates=["data"])


def segnali(P: dict) -> pd.DataFrame:
    out = []
    for banca, g in calendario_banche().groupby("banca"):
        v, fuso, lungo = VALUTA[banca], FUSO[banca], finestra(banca)
        tutti = CAL.union(pd.DatetimeIndex(g["data"]))
        liberi = CAL[~CAL.isin(set(g["data"]))]
        memoria = {}
        for r in g.itertuples():
            if r.ora_locale not in memoria:
                t = istanti(tutti, r.ora_locale, fuso)
                rend = np.vstack([s * np.log(P[c].chiusure(t + lungo * MINUTO) / P[c].chiusure(t)) for c, s in paniere(v)])
                n = (~np.isnan(rend)).sum(0)
                media = np.where(n * 2 >= len(rend), np.nansum(rend, 0) / np.maximum(n, 1), np.nan)
                memoria[r.ora_locale] = pd.Series(media, index=tutti)
            m = memoria[r.ora_locale]
            prima = liberi[liberi < r.data][-GIORNI_MEDIANA:]
            x = m.reindex(prima).abs().dropna()
            mov = m[r.data]
            mediana = x.median() if len(prima) == GIORNI_MEDIANA and len(x) >= MINIMO else np.nan
            t = istanti(pd.DatetimeIndex([r.data]), r.ora_locale, fuso)[0]
            fine = pd.Timestamp(int(t + lungo * MINUTO), tz="UTC").tz_convert(NY)
            weekend = fine.dayofweek >= 5 or (fine.dayofweek == 4 and (fine.hour, fine.minute) > (16, 0))
            stato = ("senza prezzo" if np.isnan(mov) else "senza mediana" if np.isnan(mediana) else "sotto soglia" if not abs(mov) > SOGLIA * mediana
                     else "fine settimana" if weekend else "segnale")
            out.append((banca, v, r.data, r.ora_locale, t, t + lungo * MINUTO, mov, mediana, int(np.sign(mov)) if not np.isnan(mov) else 0, stato))
    return pd.DataFrame(out, columns="banca valuta data ora annuncio fine movimento mediana verso stato".split())


def ore_forti():
    """Vero se l'istante (ns, ora di Greenwich) cade entro 5 minuti da un dato forte o da un annuncio."""
    annunci = np.array([istanti(pd.DatetimeIndex([r.data]), "14:00" if r.banca == "BOJ" else r.ora_locale, FUSO[r.banca])[0]
                        for r in calendario_banche().itertuples()])

    def forte(t: int) -> bool:
        x = pd.Timestamp(int(t), tz="UTC")
        ny, lo, fr = x.tz_convert(NY), x.tz_convert("Europe/London"), x.tz_convert("Europe/Berlin")

        def vicino(z, h, m):
            return abs((z.hour * 60 + z.minute) - (h * 60 + m)) <= 5

        if vicino(ny, 8, 30) or vicino(ny, 10, 0) or vicino(ny, 14, 0): return True
        if vicino(lo, 12, 0) or (vicino(lo, 7, 0) if lo.year >= 2020 else vicino(lo, 9, 30)): return True
        if vicino(fr, 14, 15) if fr.tz_localize(None) >= pd.Timestamp("2022-07-01") else vicino(fr, 13, 45): return True
        return bool(np.min(np.abs(annunci - t)) <= 5 * MINUTO)

    return forte


def istante_uscita(entrata: int, versione: str):
    """(istante teorico dell'uscita in ns, giorno di scambio dell'entrata)."""
    ny = pd.Timestamp(int(entrata), tz="UTC").tz_convert(NY).tz_localize(None)
    D = (ny + pd.Timedelta(hours=7)).normalize()

    def alle16(g):
        return (g + pd.Timedelta(hours=16)).tz_localize(NY).tz_convert("UTC").value

    if versione == "B":
        g = ny.normalize()
        while not (g in CAL_SET and alle16(g) > entrata): g += pd.Timedelta(days=1)
        return alle16(g), D
    dopo = CAL_LUNGO[CAL_LUNGO > D]
    return alle16(dopo[0 if versione == "A" else 2]), D


def giorno_scambio(t: int) -> pd.Timestamp:
    return (pd.Timestamp(int(t), tz="UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def operazioni(P: dict, S: pd.DataFrame, versione: str, mult_diff: float = 1.0) -> pd.DataFrame:
    """Una riga per coppia di ogni evento con segnale, senza quota."""
    forte = ore_forti()
    righe = []
    for k, e in S[S.stato == "segnale"].iterrows():
        for coppia, segno in paniere(e.valuta):
            p = P[coppia]
            i = p.primo(e.fine, 5)
            if i < 0:
                righe.append(dict(evento=k, banca=e.banca, coppia=coppia, saltata="entrata"))
                continue
            tin = int(p.t[i])
            teorica, D = istante_uscita(tin, versione)
            j = p.primo(teorica)
            if j < 0:
                righe.append(dict(evento=k, banca=e.banca, coppia=coppia, saltata="uscita oltre il 2024"))
                continue
            tout = int(p.t[j])
            lato = e.verso * segno
            fin, fout = (3 if forte(tin) else 1), (3 if forte(tout) else 1)
            quando = pd.DatetimeIndex([pd.Timestamp(tin if lato > 0 else tout)])
            diff = float(spese.differenza(coppia, quando)[0]) * mult_diff * (fin if lato > 0 else fout)
            s = spese.scarto(coppia)
            o_in, o_out = p.o[i], p.o[j]
            entrata = o_in * (1 + diff) * (1 + s * fin) if lato > 0 else o_in * (1 - s * fin)
            uscita = o_out * (1 - s * fout) if lato > 0 else o_out * (1 + diff) * (1 + s * fout)
            E = giorno_scambio(tout)
            notti = CAL_LUNGO[(CAL_LUNGO >= D) & (CAL_LUNGO < E)]
            inter = spese.notte(coppia, notti, lato) if len(notti) else np.array([])
            righe.append(dict(evento=k, banca=e.banca, coppia=coppia, saltata="", lato=int(lato), tin=tin, tout=tout, D=D, E=E,
                              entrata=entrata, grezza=o_in, uscita=uscita, grezza_out=o_out, diff=diff, scarto=s, tre_in=fin, tre_out=fout,
                              notti=list(zip(notti, inter)), n=len(paniere(e.valuta)), ritardo=(tout - teorica) / MINUTO))
    return pd.DataFrame(righe)


def cambi(coppie) -> tuple:
    """Chiusure giornaliere delle coppie e cambio in dollari (del giorno prima) della seconda valuta, sui giorni di calendario."""
    chiusure = {c: dati.giorni(c)["c"].reindex(CAL).ffill().bfill() for c in coppie}
    X = {v: dati.in_dollari(v).reindex(CAL).ffill().shift(1).bfill() for v in {c[3:] for c in coppie}}
    return chiusure, X


def avanti_in_calendario(g: pd.Timestamp):
    return CAL[CAL.searchsorted(g)] if g <= CAL[-1] else pd.NaT


def conto(op: pd.DataFrame, chiusure: dict, X: dict):
    """Serie giornaliera del conto e le operazioni con quota e risultato. Controvalore = quota per il conto del giorno prima."""
    op = op[op.saltata == ""].copy()
    op["D"] = op.D.map(avanti_in_calendario)
    op["giorno_fine"] = op.E.map(avanti_in_calendario)
    op = op.dropna(subset=["D", "giorno_fine"]).sort_values(["tin", "evento", "coppia"]).reset_index(drop=True)
    op["quota"] = 0.0
    aperte = []
    inizio = op.groupby("evento").tin.min()
    for t0, gruppo in inizio.groupby(inizio):                  # eventi con lo stesso istante si dividono lo spazio in proporzione
        aperte = [(u, q) for u, q in aperte if u > t0]
        spazio = max(TETTO - sum(q for _, q in aperte), 0.0)
        f = min(1.0, spazio / (QUOTA * len(gruppo)))
        for i in op.index[op.evento.isin(gruppo.index)]:
            q = QUOTA * f / op.n[i]
            op.loc[i, "quota"] = q
            aperte.append((op.tout[i], q))
    righe_g = {g: [] for g in CAL}
    lordo, netto_prezzo, pagati, incassati = [], [], [], []
    for i, r in op.iterrows():
        cv = X[r.coppia[3:]]
        x0 = cv[r.D]
        lordo.append(r.lato * (r.grezza_out / r.grezza - 1) * cv[r.giorno_fine] / x0)
        netto_prezzo.append(r.lato * (r.uscita / r.entrata - 1) * cv[r.giorno_fine] / x0)
        interessi = dict(r.notti)
        pagati.append(sum(v for v in interessi.values() if v < 0))
        incassati.append(sum(v for v in interessi.values() if v > 0))
        prima = 0.0
        for g in CAL[(CAL >= r.D) & (CAL <= r.giorno_fine)]:
            val = netto_prezzo[-1] if g == r.giorno_fine else r.lato * (chiusure[r.coppia][g] / r.entrata - 1) * cv[g] / x0
            righe_g[g].append((i, val - prima + interessi.get(g, 0.0)))
            prima = val
    op["lordo"] = lordo
    op["spese"] = np.array(lordo) - np.array(netto_prezzo)
    op["int_pagati"], op["int_incassati"] = pagati, incassati
    op["netto"] = np.array(netto_prezzo) + op.int_pagati + op.int_incassati
    saldo, serie, nozionale, dollari = 1.0, [], {}, np.zeros(len(op))
    D, q = op.D.to_numpy(), op.quota.to_numpy()
    for g in CAL:
        for i in np.flatnonzero(D == g.to_datetime64()): nozionale[i] = q[i] * saldo
        p = 0.0
        for i, v in righe_g[g]:
            p += nozionale[i] * v
            dollari[i] += nozionale[i] * v
        serie.append(p / saldo)
        saldo += p
    op["contributo"] = dollari
    return pd.Series(serie, index=CAL), op


def dentro_il_giorno(op: pd.DataFrame, P: dict, chiusure: dict, X: dict, serie: pd.Series) -> float:
    """La perdita peggiore dentro un giorno di scambio, minuto per minuto (prezzo di vendita), in frazione del conto alle 17:00 prima."""
    conto_prima = (1 + serie).cumprod().shift(1).fillna(1.0)
    saldo_entrata = conto_prima.reindex(op.D).to_numpy()
    peggio = 0.0
    for n, g in enumerate(CAL):
        vive = np.flatnonzero((op.D <= g).to_numpy() & (op.giorno_fine >= g).to_numpy())
        if not len(vive): continue
        da = (g - pd.Timedelta(days=1) + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").value
        a = (g + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").value
        griglia = np.arange(da, a, MINUTO)
        tot = np.zeros(len(griglia))
        for i in vive:
            r = op.iloc[i]
            p = P[r.coppia]
            cv = X[r.coppia[3:]]
            x0 = cv[r.D]
            k = np.maximum(np.searchsorted(p.t, griglia, side="right") - 1, 0)
            val = r.lato * (p.c[k] / r.entrata - 1) * cv[g] / x0
            prima = 0.0 if r.D == g else r.lato * (chiusure[r.coppia][CAL[n - 1]] / r.entrata - 1) * cv[CAL[n - 1]] / x0
            fine = r.lato * (r.uscita / r.entrata - 1) * cv[r.giorno_fine] / x0
            v = np.where(griglia < r.tin, 0.0, val - prima)
            v = np.where(griglia >= r.tout, fine - prima, v)
            tot += r.quota * saldo_entrata[i] * v
        peggio = min(peggio, float(tot.min() / conto_prima[g]))
    return peggio


def controllo():
    P = carica()
    S = segnali(P)
    PASSAGGIO.mkdir(parents=True, exist_ok=True)
    S.to_csv(PASSAGGIO / "segnali.csv", index=False)
    print(S.groupby(["banca", "stato"]).size().unstack(fill_value=0).to_string())
    op = operazioni(P, S, "A")
    op.to_pickle(PASSAGGIO / "op_A.pkl")
    print("coppie saltate:", op.saltata[op.saltata != ""].value_counts().to_dict())


def scrivi_operazioni(op: pd.DataFrame, versione: str):
    t = op.copy()
    t["entrata_utc"], t["uscita_utc"] = pd.to_datetime(t.tin), pd.to_datetime(t.tout)
    colonne = ["evento", "banca", "coppia", "lato", "entrata_utc", "uscita_utc", "quota", "lordo", "spese", "int_pagati", "int_incassati", "netto", "contributo"]
    t[colonne].to_csv(QUI / f"operazioni_{versione}.csv.gz", index=False, float_format="%.7g")


def media_per_anno(op: pd.DataFrame, colonna: str) -> dict:
    ev = op.groupby("evento").agg(x=(colonna, "mean"), anno=("D", "first"))
    return {int(a): float(x) for a, x in ev.groupby(ev.anno.dt.year).x.mean().items()}


def misure(serie, op, grezze, e, P, ch, X) -> dict:
    ev = op.groupby("evento")[["lordo", "netto"]].mean()
    esposte = [op.quota[(op.tin <= t) & (op.tout > t)].sum() for t in op.tin.unique()]
    return dict(esame=e, eventi=int(op.evento.nunique()), operazioni=len(op),
                lordo_evento=float(ev.lordo.mean()), netto_evento=float(ev.netto.mean()), eventi_in_guadagno=float((ev.netto > 0).mean()),
                peggiore_evento_paniere=float(ev.netto.min()), peggiore_evento_conto=float(op.groupby("evento").contributo.sum().min()),
                peggiore_operazione=float(op.netto.min()), peggiore_dentro_giorno=dentro_il_giorno(op, P, ch, X, serie),
                peggiore_giorno=float(serie.min()), leva_massima=float(max(esposte)),
                lordo_conto=float((op.quota * op.lordo).sum()), spese_conto=float((op.quota * op.spese).sum()),
                int_pagati_conto=float((op.quota * op.int_pagati).sum()), int_incassati_conto=float((op.quota * op.int_incassati).sum()),
                netto_conto=float((op.quota * op.netto).sum()),
                saltate=grezze.saltata[grezze.saltata != ""].value_counts().to_dict(), uscite_in_ritardo=int((op.ritardo > 5).sum()),
                tre_in=int((op.tre_in == 3).sum()), tre_out=int((op.tre_out == 3).sum()),
                eventi_per_anno={int(a): int(n) for a, n in op.groupby(op.D.dt.year).evento.nunique().items()},
                lordo_evento_per_anno=media_per_anno(op, "lordo"), netto_evento_per_anno=media_per_anno(op, "netto"),
                rendimento_totale=float((1 + serie).prod() - 1),
                giorni_chiesti={d: float(serie.get(pd.Timestamp(d), 0.0)) for d in ("2016-10-07", "2019-01-03", "2024-08-05")})


def calcolo():
    P = carica()
    S = segnali(P)
    ch, X = cambi(list(P))
    uscite = {}
    for v in "ABC":
        grezze = operazioni(P, S, v)
        serie, op = conto(grezze, ch, X)
        uscite[v] = (serie, op, grezze)
    shs = [sharpe(uscite[v][0].to_numpy()) for v in "ABC"]
    tutto = {}
    nomi = {"A": "16:00 di New York del giorno di scambio dopo", "B": "primo 16:00 di New York", "C": "16:00 di New York del terzo giorno"}
    for v in "ABC":
        serie, op, grezze = uscite[v]
        e = esame(serie, shs)
        tutto[v] = misure(serie, op, grezze, e, P, ch, X)
        serie.rename_axis("giorno").rename("netto").to_csv(QUI / f"serie_{v}.csv")
        scrivi_operazioni(op, v)
        riga = dict(ora=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), versione=v, uscita=nomi[v], eventi=tutto[v]["eventi"], operazioni=len(op),
                    sharpe=round(e["sharpe"], 4), t_robusto=round(e["t_robusto"], 3), probabilita=round(e["probabilita"], 4),
                    rendimento_annuo=round(e["rendimento_annuo"], 5), discesa_max=round(e["discesa_max"], 5),
                    mesi_in_guadagno=round(e["mesi_in_guadagno"], 1), esito=e["scritta"])
        f = QUI / "varianti.csv"
        pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)
    # la versione A: differenza doppia, banche da sole, coppie
    serie, op, grezze = uscite["A"]
    s2, _ = conto(operazioni(P, S, "A", 2.0), ch, X)
    e2 = esame(s2, shs)
    tutto["differenza_doppia"] = dict(sharpe=e2["sharpe"], t=e2["t_robusto"], rendimento_annuo=e2["rendimento_annuo"], per_anno=e2["per_anno"])
    righe = []
    tot = op.contributo.sum()
    for banca in FUSO:
        s, o = conto(grezze[grezze.banca == banca], ch, X)
        e = esame(s, shs)
        ev = o.groupby("evento")[["lordo", "netto"]].mean()
        righe.append(dict(banca=banca, valuta=VALUTA[banca], eventi=o.evento.nunique(), operazioni=len(o), lordo_evento=ev.lordo.mean(),
                          netto_evento=ev.netto.mean(), rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"],
                          discesa_max=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])),
                          contributo_in_A=op.contributo[op.banca == banca].sum(),
                          quota_del_guadagno_di_A=op.contributo[op.banca == banca].sum() / tot if tot > 0 else np.nan))
    pd.DataFrame(righe).to_csv(QUI / "per_banca.csv", index=False, float_format="%.6g")
    op.groupby("coppia").agg(operazioni=("netto", "size"), lordo_medio=("lordo", "mean"), netto_medio=("netto", "mean"), spese_medie=("spese", "mean"),
                             interessi_pagati=("int_pagati", "sum"), interessi_incassati=("int_incassati", "sum"), contributo=("contributo", "sum")
                             ).to_csv(QUI / "per_coppia.csv", float_format="%.6g")
    (PASSAGGIO / "riassunto.json").write_text(json.dumps(tutto, indent=1, default=float))
    for v in "ABC":
        e = tutto[v]["esame"]
        print(v, e["scritta"], f"sh {e['sharpe']:.3f} t {e['t_robusto']:.2f} p {e['probabilita']:.3f} rend {e['rendimento_annuo']:.4f} dd {e['discesa_max']:.4f} eventi {tutto[v]['eventi']}")


if __name__ == "__main__":
    {"controllo": controllo, "calcolo": calcolo}[sys.argv[1]]()
