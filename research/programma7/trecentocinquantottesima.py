"""Prova 358: le monete sorelle dopo un annuncio di quotazione (regole in TRECENTOCINQUANTOTTESIMA.md).

Uso:  PYTHONPATH=. python3 research/programma7/trecentocinquantottesima.py [conteggi|tutto] [--aperta N]
Con --aperta (solo a prova aperta dalla sessione principale) le date si spostano sul periodo chiuso.
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import hashlib
import html
import io
import json
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentocinquantottesima"
DATI = vault.RADICE / "research" / "data" / "p358"
ID, SEME, CAPITALE, ESTRAZIONI = "trecentocinquantottesima", 358, 1000.0, 200
COMM = 0.0005
RE_TITOLO = re.compile(r"^Binance Will List|^Introducing .* on Binance (?:Launchpool|HODLer|Megadrop)|on Binance Launchpool")
RE_SIGLA = re.compile(r"\(([A-Z0-9]{2,12})\)")
CATEGORIE = [("meme", r"\bmeme", re.I), ("gioco", r"\bgam(?:e|es|ing)\b|metaverse|play[- ]to[- ]earn", re.I),
             ("ia", r"\bAI\b|artificial intelligence", 0), ("tifosi", r"fan token", re.I),
             ("defi", r"\bDeFi\b|decentrali[sz]ed (?:finance|exchange)|\bDEX\b|lending|yield|liquid (?:re)?staking|derivatives", re.I),
             ("reti", r"layer[- ]?(?:1|2|one|two)\b|blockchain (?:network|platform)|rollup|scaling solution", re.I)]
RE_VIA = re.compile(r"(?i:open trading|opens trading|open spot trading|will list)")
RE_ORA = re.compile(r"(20\d\d[-/]\d\d[-/]\d\d)\s*(?:at\s+)?(\d\d?):(\d\d)\s*(AM|PM)?")

APERTA = int(sys.argv[sys.argv.index("--aperta") + 1]) if "--aperta" in sys.argv else None
if APERTA:
    le.apri(APERTA)
    DAL, AL = dt.date(2025, 1, 1), dt.date.today() - dt.timedelta(days=2)
else:
    DAL, AL = dt.date(2021, 1, 1), dt.date(2024, 12, 31)
G0, G1 = (DAL - dt.date(1970, 1, 1)).days, (AL - dt.date(1970, 1, 1)).days
M0, M1 = G0 * 1440, (G1 + 1) * 1440


def anno(giorno: int) -> int:
    return (dt.date(1970, 1, 1) + dt.timedelta(int(giorno))).year


def pulito(t: str) -> str:
    return html.unescape(t).replace("\xa0", " ")


def senza_multiplo(s: str) -> str:
    return re.sub(r"^(1000000|1000|1M)", "", s)


def base_colonna(col: str) -> str:
    return senza_multiplo(col.split("_prima_del_")[0].removesuffix("USDT"))


def categoria(testo: str):
    i = re.search("what is", testo, re.I)
    s = testo[i.start():] if i else testo
    n = [len(re.findall(p, s, f)) for _, p, f in CATEGORIE]
    return CATEGORIE[int(np.argmax(n))][0] if max(n) else None


def apertura(testo: str):
    """Minuto (dall'epoca) di apertura degli scambi, o None."""
    for a in RE_VIA.finditer(testo):
        d = RE_ORA.search(testo[a.end():a.end() + 250])
        if d:
            h, mi = int(d[2]), int(d[3])
            if d[4]:
                h = h % 12 + (12 if d[4] == "PM" else 0)
            try:
                g = (dt.datetime.strptime(d[1].replace("/", "-"), "%Y-%m-%d").date() - dt.date(1970, 1, 1)).days
            except ValueError:
                continue
            return g * 1440 + h * 60 + mi
    return None


PAN = le.giornaliere()
SIMB, T0, QV, CL = PAN["simboli"], int(PAN["t0"]), PAN["quote_volume"], PAN["close"]
BTC = "BTCUSDT"
PER_SIGLA = collections.defaultdict(list)
for _j, _n in enumerate(SIMB):
    PER_SIGLA[base_colonna(_n)].append(_j)
FILTRI = json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text())["filtri"]


def universo(g: int):
    i = g - T0
    w, c = QV[i - 29:i + 1], CL[i - 29:i + 1]
    ok = np.isfinite(c).all(0) & (np.nan_to_num(w) > 0).all(0)
    med = np.round(np.median(np.nan_to_num(w), axis=0), 12)
    return sorted(np.flatnonzero(ok), key=lambda j: (-med[j], SIMB[j]))[:100]


def eventi():
    """Annunci validi dal primo giorno, con categoria, sorelle, ora di apertura; e i conteggi."""
    tutti = [x for x in le.testi_annunci() if x["sezione"] == "quotazioni" and RE_TITOLO.search(x["titolo"])]
    viste, prima_cat, out = set(), {}, []
    conta = collections.defaultdict(collections.Counter)
    for x in tutti:
        testo, sigle = pulito(x["testo"]), RE_SIGLA.findall(pulito(x["titolo"]))
        g, y = x["ms"] // 86_400_000, anno(x["ms"] // 86_400_000)
        cat, c = categoria(testo), conta[y]
        c["annunci"] += 1
        if not sigle:
            c["senza_sigla"] += 1
        vivo = lambda k: any(0 <= g - 1 - T0 < len(QV) and QV[g - 1 - T0, j] > 0 for j in PER_SIGLA.get(senza_multiplo(k), []))
        nuove = [k for k in sigle if k not in viste and not vivo(k)]
        entra = -(-(x["ms"] + 300_000) // 60_000)
        if sigle and not nuove:
            c["nessuna_nuova"] += 1
        if nuove and cat is None:
            c["senza_categoria"] += 1
        if nuove and cat is not None and M0 <= entra < M1:
            c["validi"] += 1
            ap = apertura(testo)
            if ap is None:
                c["senza_ora"] += 1
            if ap is not None and ap <= entra:
                c["apertura_non_dopo"] += 1
            else:
                idx = universo(g - 1)
                nom = {senza_multiplo(k) for k in sigle}
                ammesse = [j for j in idx if SIMB[j] != BTC and base_colonna(SIMB[j]) not in nom]
                sor = [j for j in ammesse if prima_cat.get(base_colonna(SIMB[j]), (None, 0))[0] == cat]
                c["con_sorelle" if sor else "senza_sorelle"] += 1
                c["piu_di_5_sorelle"] += len(sor) > 5
                out.append(dict(ms=x["ms"], g=g, entra=entra, ap=ap, cat=cat, titolo=x["titolo"], testo=testo, sor=sor,
                                caso=[j for j in ammesse if j not in sor]))
        for k in sigle:                                    # la categoria è quella del PRIMO annuncio, anche se non ne ha
            if k not in viste:
                prima_cat.setdefault(senza_multiplo(k), (cat, x["ms"]))
        viste |= set(sigle)
    return out, conta


def uscita_di(e, v: str) -> int:
    return e["entra"] + 1440 if v == "B" or e["ap"] is None else min(e["ap"], e["entra"] + 1440)


# ---- i minuti ----
GIORNI: dict = {}          # (colonna, giorno) -> 1440 x 4 oppure None
VOLUMI: dict = {}          # (colonna, giorno) -> volumi del file giornaliero
SCARICATI: dict = {}


def _file(col: str, g: int):
    """Il file giornaliero di Binance di una moneta: (candele, volumi) o None."""
    if g > G1 or (g > vault.GIORNO_FINE and not APERTA):
        return None
    s = le._base(col)[0]
    data = (dt.date(1970, 1, 1) + dt.timedelta(g)).isoformat()
    f = DATI / s / f"{s}-1m-{data}.zip"
    if not f.exists():
        url = f"https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{f.name}"
        try:
            b = urllib.request.urlopen(url, timeout=60).read()
        except urllib.error.HTTPError as ex:
            if ex.code != 404:
                raise
            SCARICATI[s, g] = ("non esiste", 0)
            return None
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b)
    b = f.read_bytes()
    SCARICATI[s, g] = (hashlib.sha256(b).hexdigest(), len(b))
    z = zipfile.ZipFile(io.BytesIO(b))
    x, vol = np.full((1440, 4), np.nan), np.zeros(1440)
    for r in (l.decode().split(",") for l in z.open(z.namelist()[0])):
        if r[0].isdigit():
            m = int(r[0]) // 60_000 - g * 1440
            if 0 <= m < 1440:
                x[m], vol[m] = [float(v) for v in r[1:5]], float(r[5])
    return x, vol


def carica(richiesti):
    """Mette in GIORNI i (colonna, giorno) richiesti: prima quelli in casa, un mese alla volta, poi i file giornalieri."""
    gruppi = collections.defaultdict(list)
    for col, g in set(richiesti) - set(GIORNI):
        gruppi[col, f"{dt.date(1970, 1, 1) + dt.timedelta(g):%Y-%m}"].append(g)
    for (col, mese), giorni in sorted(gruppi.items()):
        r = le.minuti(col, mese)
        for g in giorni:
            i = np.flatnonzero(r[0] == g) if r is not None else []
            if len(i):
                GIORNI[col, g] = np.array(r[1][i[0]], dtype=float)
            else:
                d = _file(col, g)
                GIORNI[col, g] = None if d is None else d[0]
                if d is not None:
                    VOLUMI[col, g] = d[1]


def candele(col: str, g: int):
    if (col, g) not in GIORNI:
        carica([(col, g)])
    return GIORNI[col, g]


def scambiato(col: str, m: int) -> bool:
    x = candele(col, m // 1440)
    if x is None or not np.isfinite(x[m % 1440]).all():
        return False
    r = x[m % 1440]
    if r.max() > r.min():
        return True
    k = (col, m // 1440)
    if k not in VOLUMI:
        d = _file(*k)
        VOLUMI[k] = None if d is None else d[1]
    return VOLUMI[k] is not None and VOLUMI[k][m % 1440] > 0


def uscita_vera(col: str, m: int):
    """(minuto, prezzo): l'apertura del minuto, o il primo dopo con scambi, o l'ultima chiusura."""
    n = m
    while n < min(M1, m + 10 * 1440):
        if scambiato(col, n):
            return n, float(candele(col, n // 1440)[n % 1440, 0])
        n += 1
    n = min(m, M1) - 1
    while not scambiato(col, n):
        n -= 1
    return n + 1, float(candele(col, n // 1440)[n % 1440, 3])


def ultimo_prezzo(col: str, m: int, campo: int = 0) -> float:
    x = candele(col, m // 1440)
    if x is not None and np.isfinite(x[m % 1440, campo]):
        return float(x[m % 1440, campo])
    n = m - 1
    while True:
        x = candele(col, n // 1440)
        if x is not None and np.isfinite(x[n % 1440, 3]):
            return float(x[n % 1440, 3])
        n -= 1


FUND: dict = {}


def regolamenti(col: str, da: int, a: int):
    """[(minuto, tasso, mancante)] dopo l'istante ``da`` fino ad ``a`` compreso."""
    if col not in FUND:
        try:
            f = le.funding(col)
            FUND[col] = (np.rint(f["ts"].to_numpy() / 60_000).astype(np.int64), f["tasso"].to_numpy())
        except le.DatoMancante:
            FUND[col] = None
    f = FUND[col]
    if f is not None:
        k = (f[0] > da) & (f[0] <= a)
        if k.any() or (a // 480 == da // 480):
            return [(int(t), float(r), False) for t, r in zip(f[0][k], f[1][k])]
    return [(t, None, True) for t in range((da // 480 + 1) * 480, a + 1, 480)]


def scarto(col: str, severo: bool) -> float:
    return 0.0010 if severo else (0.0001 if col.split("USDT")[0] in ("BTC", "ETH", "SOL") else 0.0002)


# ---- il conto ----
def simula(piano, ritardo: int = 0, copertura: bool = True, severo: bool = False):
    """``piano``: [(evento, minuto d'entrata, minuto d'uscita, monete in ordine, quante, n. evento)]. Ritorna operazioni e conteggi."""
    cassa, aperte, ops, n = CAPITALE, [], [], collections.Counter()

    def chiudi_fino(t):
        nonlocal cassa
        for p in sorted([p for p in aperte if p["m_out"] <= t], key=lambda p: p["m_out"]):
            cassa += p["lordo"] - p["spese_out"] + p["funding"]
            aperte.remove(p)

    for e, entra, esci, monete, quante, k in piano:
        t = entra + ritardo
        if t >= M1:
            continue
        chiudi_fino(t)
        equity = cassa
        for p in aperte:
            equity += p["q"] * (ultimo_prezzo(p["col"], t) - p["pin"]) - p["h"] * (ultimo_prezzo(BTC, t) - p["bin"])
            equity += sum(v for m, v in p["flussi_f"] if m <= t)
        nuove, presi = [], 0
        for j in monete:
            if presi >= quante:
                break
            col = SIMB[j]
            if any(p["col"] == col for p in aperte):
                n["gia_in_posizione"] += 1
                presi += 1 if len(monete) <= 5 else 0
                continue
            if len(aperte) + len(nuove) >= 5:
                n["posti_pieni"] += 1
                presi += 1
                continue
            presi += 1
            if not scambiato(col, t):
                n["minuto_entrata_mancante"] += 1
                continue
            px = float(candele(col, t // 1440)[t % 1440, 0])
            fl = FILTRI.get(col.split("_prima_del_")[0], {"passo": 0.0, "quantita_minima": 0.0, "valore_minimo": 5.0})
            q = 0.10 * equity / px
            if fl["passo"]:
                q = np.floor(q / fl["passo"] + 1e-9) * fl["passo"]
            if q * px < fl["valore_minimo"] or q < fl["quantita_minima"] or q <= 0:
                n["sotto_minimo"] += 1
                continue
            nuove.append((col, j, q, px))
        if not nuove:
            continue
        pb = float(candele(BTC, t // 1440)[t % 1440, 0])
        tot = sum(q * px for _, _, q, px in nuove)
        h = np.floor(tot / pb / 0.001 + 1e-9) * 0.001 if copertura else 0.0
        if copertura and (h < 0.001 - 1e-12 or h * pb < 50):
            n["saltate_per_copertura_sotto_minimo"] += len(nuove)
            continue
        if copertura:
            n["scoperto_usdt"] += tot - h * pb
        n["valore_comprato"] += tot
        fine = esci + ritardo
        bm, bout = uscita_vera(BTC, fine) if fine < M1 else (M1, ultimo_prezzo(BTC, M1 - 1, 3))
        for col, j, q, px in nuove:
            if fine < M1:
                m_out, pout = uscita_vera(col, fine)
                tipo = "24 ore" if esci == e["entra"] + 1440 else "apertura moneta nuova"
                if m_out != fine:
                    tipo = "rinviata"
            else:
                m_out, pout, tipo = M1, ultimo_prezzo(col, M1 - 1, 3), "fine periodo"
            peso = q * px / tot
            hj = h * peso
            bo = bout if m_out == bm else (ultimo_prezzo(BTC, m_out) if m_out < M1 else bout)
            spese_in = q * px * (COMM + scarto(col, severo)) + hj * pb * (COMM + scarto(BTC, severo))
            spese_out = q * pout * (COMM + scarto(col, severo)) + hj * bo * (COMM + scarto(BTC, severo))
            flussi, mancanti = [], 0
            for gamba, quant, segno in ((col, q, -1.0), (BTC, hj, 1.0)):
                if not quant:
                    continue
                for m, tasso, manca in regolamenti(gamba, t, min(m_out, M1 - 1)):
                    prezzo = ultimo_prezzo(gamba, min(m, M1 - 1))
                    flussi.append((m, -0.0005 * quant * prezzo if manca else segno * tasso * quant * prezzo))
                    mancanti += manca
            cassa -= spese_in
            lordo_moneta, lordo_btc = q * (pout - px), -hj * (bo - pb)
            p = dict(col=col, q=q, h=hj, pin=px, pout=pout, bin=pb, bout=bo, m_in=t, m_out=m_out, tipo=tipo, ev=k, cat=e["cat"],
                     valore=q * px, lordo=lordo_moneta + lordo_btc, lordo_moneta=lordo_moneta, spese_in=spese_in, spese_out=spese_out,
                     spese=spese_in + spese_out, flussi_f=flussi, funding=sum(v for _, v in flussi), funding_mancante=mancanti)
            p["netto"] = p["lordo"] - p["spese"] + p["funding"]
            aperte.append(p)
            ops.append(p)
    return ops, n


def curve(ops):
    """Conto al minuto: alla chiusura di ogni minuto e ai prezzi peggiori."""
    L = M1 - M0
    cassa, chiude, peggio = np.zeros(L), np.zeros(L), np.zeros(L)
    metti = lambda m, v: cassa.__setitem__(min(max(m - M0, 0), L - 1), cassa[min(max(m - M0, 0), L - 1)] + v)
    for p in ops:
        metti(p["m_in"], -p["spese_in"])
        metti(p["m_out"], p["lordo"] - p["spese_out"])
        for m, v in p["flussi_f"]:
            metti(m - 1, v)                      # il regolamento di mezzanotte resta nel giorno che finisce
        a, b = p["m_in"], min(p["m_out"], M1)
        m = a
        while m < b:
            g = m // 1440
            fine = min(b, (g + 1) * 1440)
            s = slice(m - g * 1440, fine - g * 1440)
            x, y = candele(p["col"], g), candele(BTC, g)
            x = np.full((1440, 4), np.nan) if x is None else x
            x, y = pd.DataFrame(x[s]), pd.DataFrame(y[s])
            cx, cy = x[3].ffill().fillna(p["pin"]).to_numpy(), y[3].ffill().fillna(p["bin"]).to_numpy()
            basso, alto = x[2].fillna(pd.Series(cx)).to_numpy(), y[1].fillna(pd.Series(cy)).to_numpy()
            chiude[m - M0:fine - M0] += p["q"] * (cx - p["pin"]) - p["h"] * (cy - p["bin"])
            peggio[m - M0:fine - M0] += p["q"] * (basso - p["pin"]) - p["h"] * (alto - p["bin"])
            m = fine
    base = CAPITALE + np.cumsum(cassa)
    return base + chiude, base + peggio


def serie(chiude):
    fine_giorno = chiude[1439::1440]
    giorni = pd.Series(fine_giorno / np.concatenate([[CAPITALE], fine_giorno[:-1]]) - 1, index=np.arange(G0, G1 + 1))
    lun = ((giorni.index + 3) // 7) * 7 - 3
    primo = G0 + (-(G0 + 3)) % 7
    sett = (1 + giorni).groupby(lun).prod() - 1
    sett = sett[(sett.index >= primo) & (sett.index + 6 <= G1)]
    return giorni, sett


def discesa(x) -> float:
    return float((x / np.maximum.accumulate(x) - 1).min())


def composto(s) -> float:
    return float(np.prod(1 + np.asarray(s)) - 1)


def sharpe(s, n) -> float:
    s = np.asarray(s)
    return float(s.mean() / s.std(ddof=1) * np.sqrt(n)) if s.std() > 0 else 0.0


def riassunto(ops, n=None):
    chiude, peggio = curve(ops)
    giorni, sett = serie(chiude)
    anni = np.array([anno(g) for g in giorni.index])
    netti = np.array([p["netto"] / p["valore"] for p in ops])
    picco = np.maximum.accumulate(np.maximum(chiude, CAPITALE))
    r = dict(operazioni=len(ops), annunci=len({p["ev"] for p in ops}), netto_composto=composto(giorni), somma_settimane=float(sett.sum()),
             discesa_giorni=discesa(np.concatenate([[CAPITALE], chiude[1439::1440]])), discesa_minuti=float((chiude / picco - 1).min()),
             discesa_prezzi_peggiori=float((peggio / picco - 1).min()), sharpe_365=sharpe(giorni, 365), sharpe_52=sharpe(sett, 52),
             lordo_usdt=sum(p["lordo"] for p in ops), spese_usdt=sum(p["spese"] for p in ops), funding_usdt=sum(p["funding"] for p in ops),
             netto_usdt=sum(p["netto"] for p in ops))
    r["per_anno"] = {int(y): composto(giorni[anni == y]) for y in sorted(set(anni))}
    if len(ops):
        v, pe = netti[netti > 0], netti[netti <= 0]
        r.update(netto_medio_op=float(netti.mean()), costo_medio=float(np.mean([p["spese"] / p["valore"] for p in ops])),
                 lordo_medio_moneta=float(np.mean([p["lordo_moneta"] / p["valore"] for p in ops])),
                 ore_medie=float(np.mean([(p["m_out"] - p["m_in"]) / 60 for p in ops])), quota_vinte=float(len(v) / len(netti)),
                 vincita_media=float(v.mean()) if len(v) else 0.0, perdita_media=float(pe.mean()) if len(pe) else 0.0,
                 peggiori=[round(float(x), 4) for x in np.sort(netti)[:5]], uscite=dict(collections.Counter(p["tipo"] for p in ops)),
                 funding_mancanti=sum(p["funding_mancante"] for p in ops))
    if n is not None:
        r["conteggi"] = {k: round(float(x), 2) for k, x in n.items()}
    return r, giorni, sett, chiude, peggio


def per_anno_ops(ops):
    out = {}
    for y in sorted({anno(p["m_out"] // 1440 if p["m_out"] < M1 else G1) for p in ops}):
        s = [p for p in ops if anno(min(p["m_out"], M1 - 1) // 1440) == y]
        t = np.array([p["netto"] / p["valore"] for p in s])
        out[y] = dict(operazioni=len(s), annunci=len({p["ev"] for p in s}), lordo=round(sum(p["lordo"] for p in s), 2),
                      spese=round(sum(p["spese"] for p in s), 2), funding=round(sum(p["funding"] for p in s), 2),
                      netto=round(sum(p["netto"] for p in s), 2), vinte=round(float((t > 0).mean()), 3),
                      vincita_media=round(float(t[t > 0].mean()), 4) if (t > 0).any() else 0,
                      perdita_media=round(float(t[t <= 0].mean()), 4) if (t <= 0).any() else 0,
                      ore=round(float(np.mean([(p["m_out"] - p["m_in"]) / 60 for p in s])), 2))
    return out


def scrivi_ops(nome, ops, ev):
    with (RIS / f"operazioni_{nome}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["giorno_uscita", "moneta", "evento", "categoria", "minuto_entrata", "minuto_uscita", "uscita", "valore", "prezzo_entrata",
                    "prezzo_uscita", "btc_entrata", "btc_uscita", "quantita_btc", "lordo", "spese", "funding", "netto"])
        for p in sorted(ops, key=lambda p: (p["m_out"], p["col"])):
            w.writerow([min(p["m_out"], M1 - 1) // 1440, p["col"], p["ev"], p["cat"], p["m_in"], p["m_out"], p["tipo"],
                        *(round(float(p[k]), 8) for k in ("valore", "pin", "pout", "bin", "bout", "h", "lordo", "spese", "funding", "netto"))])


def main(cosa: str):
    RIS.mkdir(exist_ok=True)
    ev, conta = eventi()
    piani = {v: [(e, e["entra"], uscita_di(e, v), (e["sor"][:5] if v != "C" else e["sor"][-5:]), len(e["sor"][:5]), k)
                 for k, e in enumerate(ev) if e["sor"]] for v in "ABC"}
    # i giorni che servono alle sorelle (anche con il ritardo e l'ora di pubblicazione)
    serve = []
    for v in "ABC":
        for e, a, b, monete, _, _ in piani[v]:
            for m in (e["ms"] // 60_000, a, a + 1, b, b + 1):
                if m < M1:
                    serve += [(SIMB[j], m // 1440) for j in monete] + [(BTC, m // 1440)]
    carica(serve)
    base = {v: simula(piani[v]) for v in "ABC"}
    comuni = len({(p["col"], p["ev"]) for p in base["A"][0]} & {(p["col"], p["ev"]) for p in base["C"][0]})
    conteggi = dict(annunci={int(y): dict(c) for y, c in sorted(conta.items())}, comuni_A_C=comuni,
                    versioni={v: dict(operazioni={y: r["operazioni"] for y, r in per_anno_ops(o).items()}, totale=len(o),
                                      annunci={y: r["annunci"] for y, r in per_anno_ops(o).items()}, annunci_totale=len({p["ev"] for p in o}),
                                      saltate=dict(n)) for v, (o, n) in base.items()})
    (RIS / "conteggi.json").write_text(json.dumps(conteggi, indent=1))
    print("comuni A-C", comuni)
    for v in "ABC":
        c = conteggi["versioni"][v]
        print(v, c["totale"], c["operazioni"], "annunci", c["annunci_totale"], c["annunci"])
    for k in ("validi", "con_sorelle", "senza_sorelle", "senza_ora", "piu_di_5_sorelle", "apertura_non_dopo"):
        print(k, {int(y): c[k] for y, c in sorted(conta.items()) if y >= DAL.year})
    rileggi(ev)
    if cosa == "conteggi":
        return

    # ---- le tre versioni e l'esame ----
    tutto, settimane = {}, {}
    for v, (ops, n) in base.items():
        r, giorni, sett, chiude, peggio = riassunto(ops, n)
        r["anni_operazioni"] = per_anno_ops(ops)
        if not APERTA:
            vault.controlla_serie(sett, "settimane")
            vault.controlla_serie(giorni)
        settimane[f"358 {v}"] = sett
        pd.DataFrame({"settimana": sett.index.astype(int), "netto": sett.to_numpy()}).to_csv(RIS / f"settimane_{v}.csv", index=False)
        pd.DataFrame({"giorno": giorni.index.astype(int), "netto": giorni.to_numpy()}).to_csv(RIS / f"giorni_{v}.csv", index=False)
        scrivi_ops(v, ops, ev)
        mattina = np.concatenate([[CAPITALE], chiude[1439::1440][:-1]])
        cali = pd.Series(peggio.reshape(-1, 1440).min(1) / mattina - 1, index=giorni.index).nsmallest(10)
        r["dieci_giorni_peggiori_al_minuto"] = {int(g): round(float(x), 5) for g, x in cali.items()}
        r["senza_5_giorni_migliori"] = composto(giorni.drop(giorni.nlargest(5).index))
        r["senza_settimana_migliore"] = composto(sett.drop(sett.idxmax()))
        tutto[v] = r
    voti = asticella.esame(settimane, list(settimane), base=({}, []))["candidate"]
    for v in "ABC":
        tutto[v]["esame"] = voti[f"358 {v}"]["in_vigore"]

    # ---- controlli ----
    for v in "ABC":
        ops = base[v][0]
        for nome, kw in (("ritardo_un_minuto", dict(ritardo=1)), ("senza_copertura", dict(copertura=False)), ("conto_severo", dict(severo=True))):
            o, n = simula(piani[v], **kw)
            r, _, _, _, _ = riassunto(o, n)
            tutto[v][nome] = {k: r.get(k) for k in ("operazioni", "netto_composto", "somma_settimane", "netto_medio_op", "sharpe_52",
                                                    "discesa_minuti", "per_anno", "conteggi")}
        per_ev = collections.defaultdict(float)
        for p in ops:
            per_ev[p["ev"]] += p["netto"]
        migliori = sorted(per_ev, key=per_ev.get, reverse=True)[:5]
        o, _ = simula([x for x in piani[v] if x[5] not in migliori])
        r = riassunto(o)[0]
        tutto[v]["senza_5_eventi_migliori"] = {k: r.get(k) for k in ("operazioni", "netto_composto", "somma_settimane", "netto_medio_op", "per_anno")}
        tutto[v]["cinque_eventi_migliori"] = [(ev[k]["titolo"][:60], round(per_ev[k], 2)) for k in migliori]
        tutto[v]["eventi"] = dict(quanti=len(per_ev), positivi=sum(x > 0 for x in per_ev.values()), netto_usdt=round(sum(per_ev.values()), 2),
                                  mediana_usdt=round(float(np.median(list(per_ev.values()))), 3))
        tutto[v]["per_categoria"] = {c: dict(operazioni=len(s), annunci=len({p["ev"] for p in s}), netto_usdt=round(sum(p["netto"] for p in s), 2),
                                             netto_medio=round(float(np.mean([p["netto"] / p["valore"] for p in s])), 5))
                                     for c in sorted({p["cat"] for p in ops}) for s in [[p for p in ops if p["cat"] == c]]}
        with (RIS / f"eventi_{v}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["giorno", "evento", "categoria", "titolo", "sorelle_comprate", "netto_usdt"])
            for k, x in sorted(per_ev.items()):
                w.writerow([ev[k]["g"], k, ev[k]["cat"], ev[k]["titolo"], sum(p["ev"] == k for p in ops), round(x, 4)])
        # quanto si è già mosso fra la pubblicazione e l'entrata (solo descrittivo)
        mosso = []
        for p in ops:
            m = ev[p["ev"]]["ms"] // 60_000
            mosso.append(p["pin"] / ultimo_prezzo(p["col"], m) - 1 - (p["bin"] / ultimo_prezzo(BTC, m) - 1))
        anni = [anno(ev[p["ev"]]["g"]) for p in ops]
        tutto[v]["mosso_prima_dell_entrata"] = dict(media=float(np.mean(mosso)), mediana=float(np.median(mosso)),
                                                    per_anno={y: float(np.mean([a for a, b in zip(mosso, anni) if b == y])) for y in sorted(set(anni))})
    (RIS / "risultati.json").write_text(json.dumps(tutto, indent=1, default=float))
    for v in "ABC":
        r = tutto[v]
        parametri = dict(versione=v, sorelle="volume basso" if v == "C" else "volume alto", uscita="24 ore" if v == "B" else "apertura, max 24 ore",
                         quota=0.10, posti=5, copertura="BTC", ritardo_entrata_minuti=5, dal=str(DAL), al=str(AL))
        misure = {k: r.get(k) for k in ("netto_composto", "somma_settimane", "sharpe_365", "discesa_minuti", "netto_medio_op", "annunci", "per_anno")}
        misure["esame"] = r["esame"]
        prove.registra(ID, f"{ID[:0]}358-{v}", parametri, "1 minuto", r["operazioni"], misure, str(r["esame"].get("esito", r["esame"]))[:80],
                       seme=SEME, note="programma non ancora salvato in git al momento del calcolo")

    # ---- monete a caso: stessi eventi, minuti e quote ----
    serve = []
    for v in "ABC":
        quante = collections.Counter(p["ev"] for p in base[v][0])
        for e, a, b, _, _, k in piani[v]:
            if quante[k]:
                serve += [(SIMB[j], m // 1440) for j in e["caso"] for m in (a, b) if m < M1]
    carica(serve)
    for v in "ABC":
        quante = collections.Counter(p["ev"] for p in base[v][0])
        pool = {k: [j for j in e["caso"] if scambiato(SIMB[j], a) and (b >= M1 or scambiato(SIMB[j], b))]
                for e, a, b, _, _, k in piani[v] if quante[k]}
        rng, righe = np.random.default_rng(SEME), []
        for _ in range(ESTRAZIONI):
            piano = [(e, a, b, [pool[k][i] for i in rng.permutation(len(pool[k]))], quante[k], k) for e, a, b, _, _, k in piani[v] if quante[k]]
            o, _n = simula(piano)
            chiude, _p = curve(o)
            giorni, sett = serie(chiude)
            anni = np.array([anno(g) for g in giorni.index])
            righe.append(dict(composto=composto(giorni), somma=float(sett.sum()), medio=float(np.mean([p["netto"] / p["valore"] for p in o])),
                              operazioni=len(o), **{f"a{y}": composto(giorni[anni == y]) for y in sorted(set(anni))}))
        d = pd.DataFrame(righe)
        d.to_csv(RIS / f"caso_{v}.csv", index=False)
        r = tutto[v]
        veri = dict(composto=r["netto_composto"], somma=r["somma_settimane"], medio=r["netto_medio_op"], **{f"a{y}": x for y, x in r["per_anno"].items()})
        r["monete_a_caso"] = {k: dict(vero=x, media=float(d[k].mean()), p95=float(d[k].quantile(0.95)), quota_battute=float((d[k] < x).mean()))
                              for k, x in veri.items()}
        r["monete_a_caso"]["operazioni_medie"] = float(d["operazioni"].mean())
    (RIS / "risultati.json").write_text(json.dumps(tutto, indent=1, default=float))
    with (RIS / "scaricati.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["simbolo", "giorno", "impronta", "byte"])
        w.writerows([s, g, h, b] for (s, g), (h, b) in sorted(SCARICATI.items()))
    print("scaricati", len(SCARICATI), "MB", round(sum(b for _, b in SCARICATI.values()) / 1e6, 2))
    for v in "ABC":
        r = tutto[v]
        print(v, {k: round(r[k], 4) for k in ("netto_composto", "somma_settimane", "sharpe_52", "discesa_minuti", "netto_medio_op")},
              {y: round(x, 4) for y, x in r["per_anno"].items()}, "caso", round(r["monete_a_caso"]["composto"]["quota_battute"], 3))


def rileggi(ev):
    """Dieci annunci per anno, a caso (seme 358), con quello che il programma ha estratto."""
    rng = np.random.default_rng(SEME)
    righe = []
    for y in sorted({anno(e["g"]) for e in ev}):
        s = [e for e in ev if anno(e["g"]) == y]
        for i in sorted(rng.choice(len(s), size=min(10, len(s)), replace=False)):
            e = s[i]
            w = re.search("what is", e["testo"], re.I)
            v = RE_VIA.search(e["testo"])
            ap = "nessuna" if e["ap"] is None else str(dt.datetime(1970, 1, 1) + dt.timedelta(minutes=e["ap"]))[:16]
            righe.append(f"[{y}.{len(righe)}] {e['titolo'][:70]} | cat={e['cat']} | apre={ap}\n   V: "
                         + " ".join(e["testo"][v.start():v.start() + 170].split() if v else [])
                         + "\n   C: " + " ".join((e["testo"][w.start():] if w else e["testo"]).split())[:230])
    (RIS / "riletti.txt").write_text("\n".join(righe) + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tutto")
