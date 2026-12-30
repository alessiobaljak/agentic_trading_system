"""Prova 313: ordini d'acquisto molto sotto il prezzo sulle monete appena quotate (regole: TRECENTOTREDICESIMA.md, con la sezione
«Chiuso prima del calcolo»). Solo il periodo di sviluppo 2021-2024.

Uso:  python3 -m research.programma7.trecentotredicesima scarico    # candele a 1 ora mancanti, dall'archivio pubblico
      python3 -m research.programma7.trecentotredicesima            # calcolo, esame, controlli, registro delle varianti
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
import warnings
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma5.strumenti import scarico as sk
from research.programma6 import asticella as ast
from research.programma6 import dati as d6
from research.programma6 import quarta as qa
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.programma6.esclusi import ESCLUSI
from research.src import prove, vault

ID = "trecentotredicesima"
RIS = sc.RADICE / "research" / "programma7" / f"risultati_{ID}"
DEST = sc.RADICE / "research" / "data" / "p313"
SEME = 0                                     # nessuna estrazione a caso
VARIANTI = {"A": dict(k=0.10, fisso=False), "B": dict(k=0.20, fisso=True)}
QUOTA, TETTO, TENUTA, PAUSA = 0.05, 20, 24, 24
ETA_MIN, ETA_MAX, ETA_VECCHIE, VOLUME_MIN = 72, 720, 4320, 1e7
MAKER, TAKER = 0.0002, 0.0005
G21 = sc.giorno(2021, 1, 1)
A_ORA, B_ORA = G21 * 24, vault.ORA_FINE
ORA0 = A_ORA - 24 * 40                       # riferimenti dal dicembre 2020
N = B_ORA - ORA0
ANNI = (2021, 2022, 2023, 2024)
STABILI = ("USDC", "BUSD", "TUSD", "FDUSD", "USDP", "DAI", "EUR", "GBP")   # sulla base esatta: TUSDT non e' TUSD
RINOMINATI = ("POLUSDT", "RENDERUSDT", "LUNA2USDT")
ASSENTI_DICHIARATE = ("TUSDT",)              # punto 2: non e' nel pannello ufficiale
LUNEDI = np.arange(sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 23) + 1, 7)


def anno(h: int) -> int:
    return dt.datetime.fromtimestamp(h * 3600, tz=dt.timezone.utc).year


def quando(h: int) -> str:
    return dt.datetime.fromtimestamp(h * 3600, tz=dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------
# dati
# ---------------------------------------------------------------------------
def colonne(pan: dict) -> list:
    """Le colonne del pannello ammesse: (indice, colonna, simbolo dei file, dal, al). Fuori i rilanci avvenuti entro il 2024."""
    rilanci = {s: d for s, d in pan["rilanci"].items() if d <= "2024-12-31"}
    out = []
    for j, s in enumerate(pan["simboli"]):
        base, dal, al = sc.simbolo_base(s, pan["rilanci"])
        if base in rilanci or base in ESCLUSI or base[:-4] in STABILI or base in ASSENTI_DICHIARATE:
            continue
        ok = np.flatnonzero(np.isfinite(pan["close"][:, j]))
        if not len(ok) or pan["t0"] + ok[-1] < G21 - 31:
            continue
        out.append((j, s, base, dal, al))
    return out


def scaricate(base: str) -> pd.DataFrame:
    """Le candele a 1 ora scaricate da questa prova (solo file con l'impronta verificata), fino al 31 dicembre 2024."""
    file = [p for p in sorted((DEST / base / "ore").glob("*.zip")) if p.with_suffix(".zip.ok").exists()]
    if not file:
        return pd.DataFrame()
    d = pd.concat([m5._csv_da_zip(p, m5.KLINE) for p in file], ignore_index=True)
    d["ora"] = m5._ms(d["open_time"]) // 3_600_000
    d = d.drop_duplicates("ora", keep="last").set_index("ora").sort_index()
    d = d[["open", "high", "low", "close", "volume"]].astype(float)
    return d[d.index < vault.ORA_FINE]


def volume_in_casa(base: str) -> pd.Series:
    """Il volume orario delle stesse fonti di ``esecuzione.ore_di`` (barre, poi file mensili), per riconoscere le ore senza scambi."""
    parti = []
    b = d6.barre(base, "1h")
    if not b.empty:
        parti.append(pd.Series(b["volume"].to_numpy(float), index=(b["minuto"].to_numpy() // 60).astype(np.int64)))
    file = sorted((qa.DATI / base / "ore").glob("*.zip"))
    if file:
        d = pd.concat([m5._csv_da_zip(p, m5.KLINE) for p in file], ignore_index=True)
        z = pd.Series(d["volume"].to_numpy(float), index=(m5._ms(d["open_time"]) // 3_600_000).to_numpy(np.int64))
        parti.append(z[~z.index.duplicated(keep="last")])
    if not parti:
        return pd.Series(dtype=float)
    return parti[0] if len(parti) == 1 else parti[0].combine_first(parti[1])


def ore_in_casa(colonna: str) -> pd.DataFrame:
    o = vault.ore_sviluppo(colonna)
    return o[["open", "high", "low", "close"]].dropna(subset=["close"]) if len(o) else o


def ore_unite(colonna: str, base: str, dal, al) -> pd.DataFrame:
    """Prima il caricatore ufficiale, lo scarico riempie i vuoti; le ore a volume zero sono senza dati (punto 5)."""
    o = ore_in_casa(colonna)
    vol = volume_in_casa(base)
    n = scaricate(base)
    if len(n):
        if dal is not None:
            n = n[n.index >= dal * 24]
        if al is not None:
            n = n[n.index < al * 24]
        nuove = n.index.difference(o.index) if len(o) else n.index
        o = pd.concat([o, n.loc[nuove, ["open", "high", "low", "close"]]]).sort_index() if len(o) else n.loc[nuove][
            ["open", "high", "low", "close"]]
        vol = pd.concat([vol.drop(index=vol.index.intersection(nuove)), n.loc[nuove, "volume"]])
    if len(o):
        v = vol.reindex(o.index)
        o = o[~(v <= 0).to_numpy()]
    return o


def scarica() -> int:
    """I mesi (e poi i giorni) in cui il pannello ha volume ma mancano ore. Impronta di controllo obbligatoria."""
    pan = vault.pannello_sviluppo()
    V, C, t0 = pan["quote_volume"], pan["close"], pan["t0"]

    def prendi(base, periodo, nome):
        f = f"{base}-1h-{nome}.zip"
        dest = DEST / base / "ore" / f
        if dest.with_suffix(".zip.ok").exists():
            return True
        ch = f"data/futures/um/{periodo}/klines/{base}/1h/{f}"
        c = sk._prendi(sk.BASE + ch)
        if c is None:
            return False
        somma = sk._prendi(sk.BASE + ch + ".CHECKSUM")
        h = hashlib.sha256(c).hexdigest()
        if somma is None or sk.leggi_checksum(somma, ch) != h:
            raise RuntimeError(f"impronta di controllo mancante o diversa: {ch}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(c)
        dest.with_suffix(".zip.ok").write_text(h)
        return True

    manca_tot = []
    for periodo, taglio in (("monthly", 7), ("daily", 10)):
        voglio = set()
        for j, s, base, dal, al in colonne(pan):
            o = ore_unite(s, base, dal, al)
            ore = set(o.index.tolist())
            prima = int(o.index.min()) if len(o) else 0
            for i in np.flatnonzero(np.isfinite(C[:, j]) & (np.nan_to_num(V[:, j]) > 0)):
                d = t0 + int(i)
                if d >= G21 - 31 and any(h >= prima and h not in ore for h in range(d * 24, d * 24 + 24)):
                    voglio.add((base, sc.data(d)[:taglio]))
        esito = [(b, m, prendi(b, periodo, m)) for b, m in sorted(voglio)]
        manca = [(b, m) for b, m, ok in esito if not ok]
        manca_tot += manca
        print(periodo, "richiesti", len(voglio), "non esistono", len(manca), manca[:5])
    return 0


def carica(pan: dict):
    t0, V = pan["t0"], pan["quote_volume"]
    monete = []
    for j, s, base, dal, al in colonne(pan):
        o = ore_unite(s, base, dal, al)
        if not len(o):
            continue
        arr = {k: np.full(N, np.nan) for k in ("open", "high", "low", "close")}
        i = o.index.to_numpy() - ORA0
        m = (i >= 0) & (i < N)
        for k in arr:
            arr[k][i[m]] = o[k].to_numpy()[m]
        vol = np.zeros(N // 24)
        for d in range(ORA0 // 24, vault.GIORNO_FINE + 1):
            r = d - t0
            if 0 <= r < len(V) and np.isfinite(V[r, j]):
                vol[d - ORA0 // 24] = V[r, j]
                if not V[r, j] > 0:
                    a = d * 24 - ORA0
                    for k in arr:
                        arr[k][a:a + 24] = np.nan
        validi = np.flatnonzero(np.isfinite(arr["close"]))
        if not len(validi):
            continue
        reg = sc._regolamenti(base, api=False)[0]
        fund = defaultdict(float)
        for ts, tasso in zip(reg["ts"].to_numpy(np.int64), reg["tasso"].to_numpy(float)):
            fund[int((ts + 60_000) // 3_600_000)] += float(tasso)
        monete.append(dict(nome=base, colonna=s, prima=int(o.index.min()), ultima=int(validi[-1]) + ORA0, vol=vol,
                           fund=dict(fund), ore_fund=np.array(sorted(fund), dtype=np.int64), scarto=m5.scarto(base), **arr))
    monete.sort(key=lambda c: (c["nome"], c["colonna"]))       # a parita' di volume decide il nome
    return monete


# ---------------------------------------------------------------------------
# simulazione
# ---------------------------------------------------------------------------
def simula(monete: list, k: float, fisso: bool, tetto=TETTO, vecchie=False, oltre=0.0) -> dict:
    """Ora per ora (punto 7): funding, uscite all'apertura, ordini, riempimenti e uscite dentro l'ora.

    ``tetto=None``: senza tetto di posti. Nel controllo 1 (``vecchie``) ogni entrata vale 1 (si confronta solo il netto per entrata:
    con centinaia di posizioni insieme un conto non avrebbe senso)."""
    O, H, L, C = (np.array([c[x] for c in monete]) for x in ("open", "high", "low", "close"))
    VOL = np.array([c["vol"] for c in monete])
    PRIMA = np.array([c["prima"] for c in monete])
    btc = next(c for c in monete if c["nome"] == "BTCUSDT")
    pos, ultima_entrata, chiuse = {}, {}, []
    cassa, lordo_real, spese, funding = 1.0, 0.0, 0.0, 0.0          # funding: contributo al conto (negativo = pagato)
    valore_giorno, chiusura_prec = 1.0, 1.0
    nore = B_ORA - A_ORA
    fine, minimo = np.empty(nore), np.empty(nore)
    cum = np.zeros((3, nore))
    conta = defaultdict(Counter)
    max_pos, max_esp = 0, 0.0

    def chiudi(c, h, prezzo, motivo, mercato):
        nonlocal cassa, lordo_real, spese
        p = pos.pop(c)
        q = p["q"]
        costo = q * prezzo * ((TAKER + monete[c]["scarto"]) if mercato else MAKER)
        g = q * (prezzo - p["P"])
        cassa += g - costo
        lordo_real += g
        spese += costo
        nozionale = q * p["P"]
        chiuse.append(dict(moneta=monete[c]["nome"], ora_entrata=p["h0"], ora_uscita=h, motivo=motivo,
                           netto=(g - p["spese"] - costo + p["funding"]) / nozionale, lordo=g / nozionale,
                           spese=(p["spese"] + costo) / nozionale, funding=p["funding"] / nozionale,
                           conto=(g - p["spese"] - costo + p["funding"]) / p["valore"], btc_giu=p["btc"],
                           senza_funding=p["senza_funding"], rinominata=monete[c]["nome"] in RINOMINATI))

    for h in range(A_ORA, B_ORA):
        i, t = h - ORA0, h - A_ORA
        d = h // 24
        dv = d - ORA0 // 24
        y = anno(h)
        if h % 24 == 0:
            valore_giorno = 1.0 if vecchie else chiusura_prec
        # funding del regolamento di quest'ora e uscite all'apertura
        for c in list(pos):
            p, o = pos[c], O[c, i]
            tasso = monete[c]["fund"].get(h)
            if tasso is not None:
                f = -tasso * p["q"] * (o if np.isfinite(o) else p["ultimo"])
                cassa += f
                funding += f
                p["funding"] += f
            if not np.isfinite(o):
                if h > monete[c]["ultima"]:
                    conta[y]["senza_piu_dati"] += 1
                    chiudi(c, h, p["ultimo"], "senza più dati", True)
                else:
                    conta[y]["ore_mancanti_in_posizione"] += 1
                continue
            if o <= p["stop"]:
                chiudi(c, h, o, "stop all'apertura", True)
            elif o >= p["G"]:
                chiudi(c, h, o, "obiettivo all'apertura", True)
            elif h >= p["h0"] + TENUTA:
                chiudi(c, h, o, "tempo", True)
        # ordini
        eta = h - PRIMA
        el = (eta > ETA_VECCHIE) if vecchie else ((eta >= ETA_MIN) & (eta < ETA_MAX))
        el &= VOL[:, dv - 1] >= VOLUME_MIN
        cand = []
        for c in np.flatnonzero(el):
            if c in pos or (c in ultima_entrata and h < ultima_entrata[c] + PAUSA):
                continue
            prec = C[c, i - 1]
            if not np.isfinite(prec):
                conta[y]["ordini_non_messi_senza_candela_precedente"] += 1
                continue
            R = C[c, d * 24 - 1 - ORA0] if fisso else prec
            if not np.isfinite(R):
                conta[y]["ordini_non_messi_senza_chiusura_di_ieri"] += 1
                continue
            P = R * (1 - k)
            if prec <= P:
                conta[y]["ordini_non_messi_gia_sotto"] += 1
                continue
            cand.append((-VOL[c, dv - 1], c, R, P))
        cand.sort()
        if tetto:
            liberi = tetto - len(pos)
            if len(cand) > liberi:
                conta[y]["ordini_tolti_dal_tetto"] += len(cand) - liberi
            cand = cand[:liberi]
        for _, c, R, P in cand:
            conta[y]["ordini_ora"] += 1
            lo = L[c, i]
            if not np.isfinite(lo):
                conta[y]["ore_mancanti_con_ordine"] += 1
                continue
            if not lo < P * (1 - oltre):
                continue
            q = (1.0 if vecchie else QUOTA * valore_giorno) / P
            costo = q * P * MAKER
            cassa -= costo
            spese += costo
            of = monete[c]["ore_fund"]
            a = np.searchsorted(of, h - 12)
            senza = not (a < len(of) and of[a] <= h + 36)
            bo, bl = btc["open"][i], btc["low"][i]
            pos[c] = dict(h0=h, P=P, q=q, G=P + (R - P) / 2, stop=P * (1 - k), spese=costo, funding=0.0, ultimo=P,
                          valore=q * P / QUOTA if vecchie else valore_giorno, senza_funding=bool(senza),
                          btc=bool(np.isfinite(bo) and bl / bo - 1 < -0.03))
            ultima_entrata[c] = h
            conta[y]["entrate"] += 1
        max_pos = max(max_pos, len(pos))
        if not vecchie:
            max_esp = max(max_esp, sum(p["q"] * p["P"] for p in pos.values()) / valore_giorno)
        # uscite dentro l'ora
        for c in list(pos):
            p = pos[c]
            lo, hi, o = L[c, i], H[c, i], O[c, i]
            if not np.isfinite(lo):
                continue
            if p["h0"] == h:
                if lo <= p["stop"]:
                    if o <= p["stop"]:
                        conta[y]["entrate_con_apertura_sotto_stop"] += 1
                    chiudi(c, h, min(p["stop"], o), "stop nell'ora d'entrata", True)
            elif lo <= p["stop"]:
                chiudi(c, h, p["stop"], "stop", True)
            elif hi > p["G"] * (1 + oltre):
                chiudi(c, h, p["G"], "obiettivo", False)
        # fine periodo
        if h == B_ORA - 1:
            for c in list(pos):
                p = pos[c]
                ult = C[c, i] if np.isfinite(C[c, i]) else p["ultimo"]
                chiudi(c, h, ult, "fine periodo", True)
        # conto ai minimi e alla chiusura
        mn = cl = cassa
        nr = 0.0
        for c, p in pos.items():
            if np.isfinite(C[c, i]):
                p["ultimo"] = C[c, i]
                mn += p["q"] * (L[c, i] - p["P"])
            else:
                mn += p["q"] * (p["ultimo"] - p["P"])
            x = p["q"] * (p["ultimo"] - p["P"])
            cl += x
            nr += x
        minimo[t], fine[t] = mn, cl
        cum[:, t] = lordo_real + nr, spese, funding
        chiusura_prec = cl
    if not vecchie:
        assert abs((fine[-1] - 1) - (cum[0, -1] - cum[1, -1] + cum[2, -1])) < 1e-9, "il conto non torna"
    return dict(fine=fine, minimo=minimo, cum=cum, trade=pd.DataFrame(chiuse), conteggi=conta,
                max_posizioni=max_pos, max_esposizione=max_esp)


# ---------------------------------------------------------------------------
# misure
# ---------------------------------------------------------------------------
def serie_di(R: dict):
    """Giorni e settimane: netto composto; lordo, spese e funding come somma dei contributi giornalieri."""
    giorni = np.arange(G21, vault.GIORNO_FINE + 1)
    E = R["fine"][23::24]
    prima = np.r_[1.0, E[:-1]]
    d = pd.DataFrame({"netto": E / prima - 1}, index=pd.Index(giorni, name="giorno"))
    for nome, c in zip(("lordo", "spese", "funding"), R["cum"]):
        d[nome] = np.diff(np.r_[0.0, c[23::24]]) / prima
    t = R["trade"]
    n = Counter((t["ora_entrata"] // 24).tolist()) if len(t) else {}
    d["entrate"] = [n.get(g, 0) for g in giorni]
    righe = []
    for l in LUNEDI:
        x = d.loc[l:l + 6]
        righe.append(dict(netto=float((1 + x["netto"]).prod() - 1), lordo=float(x["lordo"].sum()), spese=float(x["spese"].sum()),
                          funding=float(x["funding"].sum()), entrate=int(x["entrate"].sum())))
    w = pd.DataFrame(righe, index=pd.Index(LUNEDI, name="lunedi"))
    fuori = {sc.data(int(g)): float(d["netto"][g]) for g in giorni if g < LUNEDI[0] or g > LUNEDI[-1] + 6}
    return d, w, fuori


def per_entrata(t: pd.DataFrame) -> dict:
    if not len(t):
        return dict(n=0)
    x = t["netto"]
    return dict(n=int(len(t)), netto=float(x.mean()), lordo=float(t["lordo"].mean()), spese=float(t["spese"].mean()),
                funding=float(t["funding"].mean()), vinte=float((x > 0).mean()),
                vincita_media=float(x[x > 0].mean()) if (x > 0).any() else 0.0,
                perdita_media=float(x[x <= 0].mean()) if (x <= 0).any() else 0.0,
                ore_medie=float((t["ora_uscita"] - t["ora_entrata"]).mean()), somma_sul_conto=float(t["conto"].sum()),
                uscite={k: int(v) for k, v in t["motivo"].value_counts().items()})


def per_anno_entrate(t: pd.DataFrame) -> dict:
    if not len(t):
        return {}
    a = t["ora_entrata"].map(anno)
    out = {str(y): per_entrata(t[a == y]) for y in ANNI}
    out["quattro_anni"] = per_entrata(t)
    return out


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1)


def per_anno_serie(d: pd.DataFrame) -> dict:
    """Per anno solare, sui giorni (tutti, compresi quelli fuori dalle settimane)."""
    a = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
    return {str(y): dict(netto=composto(d["netto"][a == y]), lordo=float(d["lordo"][a == y].sum()),
                         spese=float(d["spese"][a == y].sum()), funding=float(d["funding"][a == y].sum())) for y in ANNI}


def conto(R: dict, d: pd.DataFrame) -> dict:
    f, m = R["fine"], R["minimo"]
    prima = np.r_[1.0, f[:-1]]
    picco = np.maximum.accumulate(prima)
    E = np.r_[1.0, f[23::24]]
    g_min = np.minimum.reduceat(m, np.arange(0, len(m), 24)) / E[:-1] - 1
    ora = lambda i: quando(int(i) + A_ORA)
    dd = m / picco - 1
    return dict(finale=float(f[-1]), netto_composto=float(f[-1] - 1), minimo=float(m.min()), quando_minimo=ora(m.argmin()),
                peggiore_ora=float((m / prima - 1).min()), quando_peggiore_ora=ora((m / prima - 1).argmin()),
                peggiore_giorno=float(d["netto"].min()), quando_peggiore_giorno=sc.data(int(d["netto"].idxmin())),
                peggiore_giorno_ai_minimi=float(g_min.min()), discesa_ai_minimi=float(dd.min()), quando_discesa=ora(dd.argmin()),
                discesa_alle_chiusure=float((E / np.maximum.accumulate(E) - 1).min()), max_posizioni=R["max_posizioni"],
                max_esposizione=float(R["max_esposizione"]))


def pesi(t: pd.DataFrame) -> dict:
    """Quanto pesano le entrate piu' grandi (contributi sul conto, somma semplice)."""
    x = t["conto"].sort_values(ascending=False)
    out = dict(somma=float(x.sum()), somma_dei_guadagni=float(x[x > 0].sum()))
    for n in (1, 5, 10):
        out[f"migliori_{n}"] = float(x.iloc[:n].sum())
        out[f"somma_senza_migliori_{n}"] = float(x.iloc[n:].sum())
        out[f"peggiori_{n}"] = float(x.iloc[-n:].sum())
    return out


def nomi_e_quando(t: pd.DataFrame) -> list:
    return [dict(moneta=r.moneta, quando=quando(r.ora_entrata), netto=r.netto, sul_conto=r.conto, motivo=r.motivo) for r in t.itertuples()]


def descrivi(R: dict) -> dict:
    d, w, fuori = serie_di(R)
    t = R["trade"]
    meglio = d["netto"].nlargest(5)
    senza = d["netto"].copy()
    senza[meglio.index] = 0.0
    anni = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
    return dict(
        settimane=te.numeri_settimana(w["netto"]), anni=per_anno_serie(d), fuori_dalle_settimane=fuori, conto=conto(R, d),
        entrate=per_anno_entrate(t),
        conteggi={str(y): {k: int(v) for k, v in R["conteggi"][y].items()} for y in ANNI},
        senza_funding={str(y): int(t["senza_funding"][t["ora_entrata"].map(anno) == y].sum()) for y in ANNI},
        rinominati=per_entrata(t[t["rinominata"]]), senza_rinominati=per_entrata(t[~t["rinominata"]]),
        rinominati_elenco=nomi_e_quando(t[t["rinominata"]]),
        btc_giu=per_entrata(t[t["btc_giu"]]), btc_non_giu=per_entrata(t[~t["btc_giu"]]),
        senza_5_giorni_migliori=dict(giorni={sc.data(int(g)): float(v) for g, v in meglio.items()}, netto=composto(senza),
                                     anni={str(y): composto(senza[anni == y]) for y in ANNI}),
        pesi=pesi(t), migliori=nomi_e_quando(t.nlargest(5, "netto")), peggiori=nomi_e_quando(t.nsmallest(5, "netto")))


def impronta_scarico() -> dict:
    righe = [f"{p.parent.parent.name}/{p.name} {p.read_text()}" for p in sorted(DEST.glob("*/ore/*.zip.ok"))
             if p.parent.parent.name not in ASSENTI_DICHIARATE]
    return dict(file=len(righe), sha256_elenco=hashlib.sha256("\n".join(righe).encode()).hexdigest())


def calcola() -> int:
    warnings.simplefilter("ignore")
    RIS.mkdir(parents=True, exist_ok=True)
    pan = vault.pannello_sviluppo()
    monete = carica(pan)
    tutto = dict(dati=dict(monete=len(monete), scarico=impronta_scarico()))
    for v, par in VARIANTI.items():
        R = simula(monete, **par)
        d, w, _ = serie_di(R)
        vault.controlla_serie(w["netto"], "settimane")
        vault.controlla_serie(d["netto"], "giorni")
        w.to_csv(RIS / f"settimane_{v}.csv.gz")
        d.to_csv(RIS / f"giorni_{v}.csv.gz")
        R["trade"].to_csv(RIS / f"entrate_{v}.csv.gz", index=False)
        r = descrivi(R)
        nome = f"313{v}"
        r["esame"] = ast.esame(nuove={nome: w["netto"]}, candidate=[nome])["candidate"][nome]["in_vigore"]
        r["senza_tetto"] = per_anno_entrate(simula(monete, tetto=None, **par)["trade"])
        r["controllo1"] = per_anno_entrate(simula(monete, tetto=None, vecchie=True, **par)["trade"])
        C2 = simula(monete, oltre=0.001, **par)
        d2, w2, _ = serie_di(C2)
        r["controllo2"] = dict(settimane=te.numeri_settimana(w2["netto"]), anni=per_anno_serie(d2), conto=conto(C2, d2),
                               entrate=per_anno_entrate(C2["trade"]))
        tutto[v] = r
        e = r["esame"]
        pochi = any(r["conteggi"][str(y)].get("entrate", 0) < 30 for y in ANNI)
        esito = "non giudicabile (meno di 30 entrate in un anno)" if pochi else e["esito"]
        misure = dict(netto_composto=r["conto"]["netto_composto"], netto_annuo=r["settimane"]["annuo"], sharpe=r["settimane"]["sharpe"],
                      t_robusto=e["t"], probabilita=e["probabilita"], discesa_max=r["settimane"]["discesa_max"],
                      per_anno=e["per_anno"], conto_minimo=r["conto"]["minimo"],
                      netto_per_entrata=r["entrate"]["quattro_anni"].get("netto"),
                      spese_per_entrata=r["entrate"]["quattro_anni"].get("spese"))
        prove.registra(ID, v, dict(k=par["k"], riferimento="chiusura di ieri" if par["fisso"] else "ora precedente", quota=QUOTA,
                                   tetto=TETTO, tenuta_ore=TENUTA, eta_ore=[ETA_MIN, ETA_MAX], volume_min=VOLUME_MIN,
                                   dal="2021-01-01", al="2024-12-31"),
                       "1h", r["entrate"]["quattro_anni"]["n"], misure, esito,
                       note="prova 313; codice non ancora committato al momento del calcolo", seme=SEME)
    (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float))
    for v in VARIANTI:
        r = tutto[v]
        e = r["esame"]
        print(v, e["esito"], "| t", round(e["t"], 2), "prob", round(e["probabilita"], 3), "| anni",
              {a: round(x["netto"], 4) for a, x in r["anni"].items()}, "| entrate",
              [r["conteggi"][str(y)].get("entrate", 0) for y in ANNI], "| conto minimo", round(r["conto"]["minimo"], 4))
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    return scarica() if argv[:1] == ["scarico"] else calcola()


if __name__ == "__main__":
    raise SystemExit(main())
