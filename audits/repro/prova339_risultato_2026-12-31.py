"""Revisione del RISULTATO della prova 339 (31 dicembre 2026), da zero: nessuna funzione del programma della prova.

Prezzi, volumi e funding dall'interfaccia pubblica di Binance (www.binance.com/fapi/v1), non dall'archivio usato dalla prova: due fonti diverse.
Uso: python3 -I audits/repro/prova339_risultato_2026-12-31.py <comando> --cache <cartella>
Comandi: scarica (prima, circa 12 minuti: candele, mark, funding in <cache>); casi (parità caso per caso); contro (caso e blocchi; serve ad avanti e piccolo);
simili (lista contro monete simili fuori lista); sensi; clima; esecuzione (scambi, stop al minuto, profondità); ingresso (ritardo in minuti); extra (concentrazione,
regole della lista); avanti (forza dei controlli futuri); conto, vero, piccolo (minimi veri: vogliono <cache>/ei.json = {simbolo: min, passo, status} da exchangeInfo);
allunga e poi visti --lungo (casi già visti del 18-27 dicembre, fuori dal giudizio).
"""
import bisect, csv, json, pickle, re, subprocess, sys, time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
import requests

RADICE = Path(__file__).resolve().parents[2]
CACHE = Path(sys.argv[sys.argv.index("--cache") + 1])
UTC = timezone.utc
H = 3_600_000
T0 = int(datetime(2026, 11, 6, tzinfo=UTC).timestamp()) // 3600         # prima ora della griglia
LUNGO = "--lungo" in sys.argv                                             # con le ore fino al 31 dicembre (comando allunga)
N = (56 if LUNGO else 51) * 24                                           # fino al 26 dicembre compreso
URL = "https://www.binance.com/fapi/v1/"
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"


def chiedi(cosa, **p):
    for k in range(5):
        r = S.get(URL + cosa, params=p, timeout=40)
        if r.status_code in (418, 429):
            time.sleep(30); continue
        if r.status_code == 400:
            return None
        r.raise_for_status()
        w = int(r.headers.get("x-mbx-used-weight-1m", 0))
        if w > 1500:
            time.sleep(20)
        return r.json()
    raise RuntimeError(cosa)


def monete():
    t = json.loads((RADICE / "research/programma6/tipi_contratto.json").read_text())["simboli"]
    out = []
    for s, x in t.items():
        sotto = x.get("underlyingSubType") or []
        if x.get("contractType") != "PERPETUAL" or not s.endswith("USDT") or "_" in s or "TradFi" in sotto:
            continue
        if x.get("underlyingType", "COIN") == "COIN" or (x.get("underlyingType") == "PREMARKET" and "Pre-IPO" not in sotto):
            out.append(s)
    return sorted(out)


def scarica():
    f = CACHE / "ore.pkl"
    D = pickle.loads(f.read_bytes()) if f.exists() else {"k": {}, "m": {}, "f": {}}
    ini, fine = T0 * H, (T0 + N) * H - 1
    tutte = monete()
    for n, s in enumerate(tutte):
        if s not in D["k"]:
            r = chiedi("klines", symbol=s, interval="1h", startTime=ini, endTime=fine, limit=1500)
            D["k"][s] = [[int(x[0]) // H] + [float(x[i]) for i in (1, 2, 3, 4, 7)] for x in r or []]
            if n % 100 == 0:
                f.write_bytes(pickle.dumps(D)); print("candele", n, len(tutte), flush=True)
    vive = [s for s in tutte if D["k"][s] and max(np.convolve([x[5] for x in D["k"][s]], np.ones(24))) >= 4.9e6]
    print("con volume", len(vive), flush=True)
    for n, s in enumerate(vive):
        if s not in D["m"]:
            r = chiedi("markPriceKlines", symbol=s, interval="1h", startTime=ini, endTime=fine, limit=1500)
            D["m"][s] = [[int(x[0]) // H] + [float(x[i]) for i in (1, 2, 3, 4)] for x in r or []]
    f.write_bytes(pickle.dumps(D)); print("mark fatto", flush=True)
    for n, s in enumerate(vive):
        if s not in D["f"]:
            out, da = [], ini
            while True:
                r = chiedi("fundingRate", symbol=s, startTime=da, endTime=fine, limit=1000) or []
                time.sleep(0.75)
                out += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in r]
                if len(r) < 1000:
                    break
                da = out[-1][0] + 1
            D["f"][s] = out
            if n % 100 == 0:
                f.write_bytes(pickle.dumps(D)); print("funding", n, len(vive), flush=True)
    f.write_bytes(pickle.dumps(D)); print("fatto", len(D["k"]), len(D["m"]), len(D["f"]), flush=True)


# ---------------------------------------------------------------------------
# Eventi da zero: dal file della lista e dalle ore dei commit
# ---------------------------------------------------------------------------
STABILI = set("BTC ETH USDT USDC USDE FDUSD DAI TUSD USDD USD1 PYUSD BUSD USDS FRAX USDG RLUSD USDP GUSD WBTC WETH STETH WSTETH WEETH CBBTC CBETH RETH WBETH WBNB BETH TBTC".split())
PERSE = ("EVAA", "FIGHT", "PIPPIN", "PREDICT", "PORTAL", "BILL", "KERNEL", "SAPIEN")


def parola(n):
    return re.split(r"[\s(]+", re.sub("[\u200b-\u200d\ufeff]", "", n).strip().lower())[0]


def spoglia(s):
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", s[:-4])


def commit():
    f = CACHE / "commit.json"
    if not f.exists():
        o = subprocess.run(["gh", "api", "--paginate", "repos/{owner}/{repo}/commits?path=research/notizie/archivio/tendenze.csv&per_page=100",
                            "--jq", ".[].commit.committer.date"], capture_output=True, text=True, cwd=RADICE, check=True).stdout.split()
        f.write_text(json.dumps(sorted(o)))
    return [datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp() for x in json.loads(f.read_text())]


def elenchi():
    return {m: json.loads((RADICE / f"research/notizie/nomi_{m}.json").read_text())["elenco"] for m in ("2026-10", "2026-11", "2026-12")}


def eventi(da=datetime(2026, 11, 7, 16, 23, tzinfo=UTC), a=datetime(2026, 12, 18, tzinfo=UTC), perse=False, giorni=7):
    giri = defaultdict(list)
    for r in csv.DictReader(open(RADICE / "research/notizie/archivio/tendenze.csv", encoding="utf-8")):
        giri[datetime.strptime(r["ora"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC).timestamp()].append(r)
    com, el = commit(), elenchi()
    out, ultima, conta = [], {}, Counter()
    for o in sorted(giri):
        lista7 = {r["sigla"].strip().upper() for q in giri if o - 7 * 86400 <= q <= o for r in giri[q]}
        for r in sorted(giri[o], key=lambda r: int(r["posizione"])):
            prima = ultima.get(r["id"]); ultima[r["id"]] = o
            if prima is not None and o - prima <= giorni * 86400:
                continue
            k = bisect.bisect_left(com, o)
            if k == len(com):
                continue
            vera = max(o, com[k])
            if not da.timestamp() <= vera < a.timestamp():
                continue
            conta["prime entrate"] += 1
            sig, nome = r["sigla"].strip().upper(), parola(r["nome"])
            rango = int(r["rango_capitalizzazione"]) if r["rango_capitalizzazione"].isdigit() else None
            e = {"sigla": sig, "vera": vera, "scritta": o, "rango": rango, "pos": int(r["posizione"]), "lista7": lista7, "id": r["id"]}
            if sig in STABILI or any(p in r["id"] for p in ("wrapped", "bridged", "staked-ether", "usd-coin", "stablecoin")) or rango is None or rango > 1000:
                conta["escluse per tipo o rango"] += 1; continue
            E = el[datetime.fromtimestamp(vera, UTC).strftime("%Y-%m")]
            c = [s for s, x in E.items() if x["sigla"].upper() == sig]
            ok = len(c) == 1 and parola(E[c[0]]["nome"]) == nome
            if not ok:
                conta["senza perpetuo o ambigue"] += 1
                if perse and sig in PERSE:
                    q = [s for s in monete() if spoglia(s) == sig]
                    if q:
                        out.append({**e, "s": q[0], "persa": True})
                continue
            conta["con perpetuo"] += 1
            out.append({**e, "s": c[0], "persa": False})
    return out, conta


# ---------------------------------------------------------------------------
# Motore da zero (liste di prezzi, un ciclo per caso)
# ---------------------------------------------------------------------------
class Dati:
    def __init__(self):
        D = pickle.loads((CACHE / ("ore_56.pkl" if LUNGO else "ore.pkl")).read_bytes())
        self.O, self.Hi, self.C, self.V, self.KO, self.KC, self.KH, self.F, self.fine = {}, {}, {}, {}, {}, {}, {}, {}, {}
        for s, r in D["k"].items():
            if not r:
                continue
            a = np.full((5, N), np.nan)
            for x in r:
                a[:, x[0] - T0] = x[1:]
            self.KO[s], self.KH[s], _, self.KC[s], self.V[s] = a
            vive = np.flatnonzero(np.nan_to_num(self.V[s]) > 0)
            self.fine[s] = int(vive[-1]) + 1 if len(vive) and N - 1 - vive[-1] >= 3 else N    # prima ora senza più scambi fino in fondo
        for s, r in D["m"].items():
            a = np.full((4, N), np.nan)
            for x in r:
                a[:, x[0] - T0] = x[1:]
            f = self.fine.get(s, N)
            a[:, f:] = np.nan
            self.O[s], self.Hi[s], _, self.C[s] = a
        for s, r in D["f"].items():
            f = (T0 + self.fine.get(s, N)) * H
            t = np.array([(x[0] // 1000 * 1000, x[1]) for x in r if x[0] // 1000 * 1000 < f] or [(0, 0.0)])
            self.F[s] = (t[:, 0], np.concatenate([[0], np.cumsum(t[:, 1])]))

    def px(self, s, i):
        v = self.O[s][i]
        if v == v:
            return v
        c = self.C[s][:i]
        return c[np.flatnonzero(c == c)[-1]]

    def fund(self, s, i, k):
        t, c = self.F[s]
        a, b = np.searchsorted(t, [(T0 + i) * H, (T0 + k) * H])
        return c[b] - c[a]


def ammetti(D, ev, ritardo=0):
    M = [s for s in monete() if s in D.V]
    dent = [s for s in M if spoglia(s) not in (STABILI - {"BTC", "ETH"}) | {"PAXG", "XAUT"}]
    V = {s: np.concatenate([[0], np.cumsum(D.V[s])]) for s in M}
    el = elenchi()
    out, no = [], []
    for e in ev:
        p = int(e["vera"] // 3600) - T0
        e = {**e, "i": p + 2 + ritardo, "g": datetime.fromtimestamp(e["vera"], UTC).date()}
        v = D.V[e["s"]][p - 24:p].sum() if e["s"] in D.V else np.nan
        e["v24"] = v
        if not v >= 5e6:
            no.append(e); continue
        E = el[datetime.fromtimestamp(e["vera"], UTC).strftime("%Y-%m")]
        e["pan"] = [s for s in dent if D.V[s][p - 24:p].sum() >= 5e6 and spoglia(s) not in e["lista7"] and E.get(s, {"sigla": spoglia(s)})["sigla"].upper() not in e["lista7"]]
        out.append(e)
    return sorted(out, key=lambda e: (e["i"], e["vera"], e["pos"])), no


def gamba(D, s, i, ore=72, stop=.25, scarto=.01):
    """(rendimento della venduta sui prezzi, ora d'uscita del paniere, fine del funding, stop?, tolta?)"""
    p0 = D.O[s][i]
    if p0 != p0:
        return None
    for h in range(i, i + ore + 1):
        o = D.O[s][h]
        if o != o:
            if D.fine[s] <= h:
                return 1 - D.px(s, h) / p0, h, h, False, True
            return None
        if h == i + ore:
            return (1 - o * (1 + scarto) / p0, h, h, True, False) if stop and o >= p0 * (1 + stop) else (1 - o / p0, h, h, False, False)
        if stop and o >= p0 * (1 + stop):
            return 1 - o * (1 + scarto) / p0, h + 1, h, True, False
        if stop and D.Hi[s][h] >= p0 * (1 + stop):
            return 1 - (1 + stop) * (1 + scarto), h + 1, h + 1, True, False


def cesto(D, pan, i, x, memo=None):
    if memo is not None and x in memo:
        return memo[x]
    q = [s for s in pan if s in D.O and D.O[s][i] == D.O[s][i]]
    r = float(np.mean([D.px(s, x) / D.O[s][i] - 1 for s in q])), float(np.mean([D.fund(s, i, x) for s in q])), len(q)
    if memo is not None:
        memo[x] = r
    return r


def caso(D, e, s=None, memo=None, spese=.0024, **k):
    s = s or e["s"]
    v = gamba(D, s, e["i"], **k)
    if v is None:
        return None
    rv, x, ff, st, tolta = v
    rp, fp, n = cesto(D, e["pan"], e["i"], x, memo)
    fv = D.fund(s, e["i"], ff)
    return {"netto": rv + rp - spese + fv - fp, "rv": rv, "rp": rp, "fv": fv, "fp": fp, "x": x, "stop": st, "tolta": tolta, "n": n}


def pronti(**k):
    D = Dati(); ev, conta = eventi(**k); A, no = ammetti(D, ev)
    return D, A, no, conta


def casi():
    D, A, no, conta = pronti()
    suoi = json.loads((RADICE / "research/programma7/risultati_trecentotrentanovesima/apri.json").read_text())["casi"]
    su = {(c["simbolo"], c["ora_vera"]): c for c in suoi}
    print(dict(conta), "ammessi", len(A), "esclusi", len(no), "paniere min/med/max", min(len(e["pan"]) for e in A), np.median([len(e["pan"]) for e in A]), max(len(e["pan"]) for e in A))
    R, dif = [], []
    for e in A:
        r = caso(D, e); ch = (e["s"], str(datetime.fromtimestamp(e["vera"], UTC)))
        c = su.pop(ch, None); R.append(r["netto"])
        if c is None:
            print("manca nella prova", ch); continue
        d = {k: r[a] - c[b] for k, a, b in (("netto", "netto", "netto"), ("venduta", "rv", "venduta_prezzo"), ("paniere", "rp", "paniere_prezzo"), ("fund v", "fv", "funding_venduta"), ("fund p", "fp", "funding_paniere"), ("monete", "n", "paniere_monete"))}
        d["stop"] = r["stop"] != c["stop"]; dif.append((abs(d["netto"]), ch, d, r, c))
    print("solo nella prova", list(su))
    dif.sort(key=lambda x: -x[0])
    print("differenze massime:", {k: max(abs(x[2][k]) for x in dif) for k in dif[0][2]})
    for x in dif[:8]:
        print(x[1], {k: round(float(v), 6) for k, v in x[2].items()})
    print("media mia", np.mean(R), "sua", np.mean([c["netto"] for c in suoi]), "direzione", np.mean([caso(D, e)["rv"] + caso(D, e)["rp"] > 0 for e in A]))
    rng = np.random.default_rng(339)
    o = np.argsort(R); scelti = list(o[:5]) + list(o[-5:]) + list(rng.choice(o[5:-5], 25, replace=False))
    for j in scelti:
        e = A[j]; r = caso(D, e); x = [q for q in dif if q[1] == (e["s"], str(datetime.fromtimestamp(e["vera"], UTC)))][0]
        print(f"{e['s']:14s} {datetime.fromtimestamp((T0+e['i'])*3600, UTC):%m-%d %H} netto {r['netto']:+.4f} venduta {r['rv']:+.4f} paniere {r['rp']:+.4f} ({r['n']}) fund {r['fv']:+.4f}/{r['fp']:+.4f} ore {r['x']-e['i']} {'STOP' if r['stop'] else ''}{'TOLTA' if r['tolta'] else ''} diff {x[2]['netto']:+.1e}")


def serie(D, A, **k):
    out = []
    for e in A:
        r = caso(D, e, memo=e.setdefault("memo", {}), **k)
        out.append(r)
    return out


def candidati(D, A, **k):
    """Per ogni evento {moneta del paniere: netto se si vendesse lei}, senza Bitcoin ed Ether."""
    T = []
    for e in A:
        v = {}
        for s in e["pan"]:
            if s in ("BTCUSDT", "ETHUSDT") or s not in D.O:
                continue
            r = caso(D, e, s, e.setdefault("memo", {}), **k)
            if r:
                v[s] = r["netto"]
        T.append(v)
    return T


def estrai(A, T, gruppi, n=20000, seme=1, pesi=None):
    """Medie di n estrazioni; dentro ogni gruppo di eventi le monete sono diverse fra loro."""
    rng = np.random.default_rng(seme); tot = np.zeros(n)
    per = defaultdict(list)
    for j, g in enumerate(gruppi):
        per[g].append(j)
    for idx in per.values():
        nomi = sorted({s for j in idx for s in T[j]}); pos = {s: q for q, s in enumerate(nomi)}
        M = np.full((len(idx), len(nomi)), np.nan)
        for a, j in enumerate(idx):
            for s, x in T[j].items():
                M[a, pos[s]] = x
        P = None if pesi is None else [np.array([pesi[j].get(s, 0.0) for s in nomi]) for j in idx]
        for d in range(n):
            usate = np.zeros(len(nomi), bool)
            for a in rng.permutation(len(idx)):
                lib = np.flatnonzero(~np.isnan(M[a]) & ~usate)
                if P is not None:
                    w = P[a][lib]
                    q = rng.choice(lib, p=w / w.sum()) if w.sum() > 0 else rng.choice(lib)
                else:
                    q = lib[int(rng.random() * len(lib))]
                usate[q] = True; tot[d] += M[a, q]
    return tot / len(A)


def blocchi(A, giorni, sposta=0):
    return [(e["g"].toordinal() + sposta) // giorni for e in A]


def boot(x, gr, n=20000, seme=2):
    """Ricampiona i blocchi interi: medie di x."""
    rng = np.random.default_rng(seme); per = defaultdict(list)
    for v, g in zip(x, gr):
        per[g].append(v)
    S = np.array([[sum(v), len(v)] for v in per.values()])
    q = rng.integers(len(S), size=(n, len(S)))
    return S[q, 0].sum(1) / S[q, 1].sum(1)


def t_gruppi(x, gr):
    """t della media con l'errore a blocchi (somme degli scarti per blocco)."""
    x = np.asarray(x); m = x.mean(); per = defaultdict(float)
    for v, g in zip(x, gr):
        per[g] += v - m
    k = len(per); se = np.sqrt(sum(v * v for v in per.values()) * k / (k - 1)) / len(x)
    return m / se


def contro():
    D, A, no, _ = pronti()
    x = np.array([r["netto"] for r in serie(D, A)]); T = candidati(D, A)
    mc = np.array([np.mean(list(v.values())) for v in T]); ex = x - mc
    print("media", x.mean(), "media dei candidati", mc.mean(), "in più", ex.mean(), "candidati min", min(map(len, T)))
    for nome, g in (("stesso giorno", blocchi(A, 1)), ("blocchi di 3 giorni", blocchi(A, 3)), ("blocchi di 3, sfasati 1", blocchi(A, 3, 1)), ("blocchi di 3, sfasati 2", blocchi(A, 3, 2)), ("settimana", blocchi(A, 7)), ("ognuno da solo", range(len(A)))):
        m = estrai(A, T, list(g), 5000)
        print(f"{nome:26s} batte {np.mean(x.mean() > m):.4f}  97,7%: {np.quantile(m, .977):+.4f}  dev {m.std():.4f}")
    # la moneta a caso resta la stessa «sfortuna» per tre giorni: errori della media vera a blocchi
    for nome, y in (("netto contro zero", x), ("in più sui candidati", ex)):
        for b in (1, 3, 5, 7):
            ts = [t_gruppi(y, blocchi(A, b, q)) for q in range(b)]
            bb = [np.mean(boot(y, blocchi(A, b, q), 5000) <= 0) for q in range(b)]
            print(f"{nome:22s} blocchi {b}: t medio {np.mean(ts):.2f} (min {min(ts):.2f}), probabilità di media <= 0 {np.mean(bb):.4f} (max {max(bb):.4f}), gruppi {len(set(blocchi(A, b)))}")
    # permutazione a blocchi: in ogni blocco di 3 giorni il segno degli scarti gira tutto insieme
    rng = np.random.default_rng(3)
    for b in (1, 3, 7):
        g = np.unique(blocchi(A, b), return_inverse=True)[1]; s = np.bincount(g, ex)
        q = (rng.choice([-1, 1], (50000, len(s))) @ s) / len(ex)
        print(f"segni a blocchi di {b}: p = {np.mean(q >= ex.mean()):.4f}")
    pickle.dump({"x": x, "mc": mc, "T": T, "g": [str(e["g"]) for e in A], "s": [e["s"] for e in A]}, open(CACHE / "contro.pkl", "wb"))


def simili():
    """È la lista o è la salita di prima? Monete a caso con la stessa salita, la stessa volatilità, lo stesso volume."""
    D, A, no, _ = pronti()
    x = np.array([r["netto"] for r in serie(D, A)]); T = candidati(D, A)
    def car(s, i):
        c = D.KC[s][:i]; o = D.KO[s]
        r24 = np.log(o[i] / o[i - 24]) if i >= 24 else np.nan
        rr = np.diff(np.log(c[max(0, i - 72):i])); v = np.log(np.nansum(D.V[s][i - 24:i]) + 1)
        return np.array([r24, np.log(np.nanstd(rr) + 1e-5), v])
    nomi = ("salita", "volatilità", "volume")
    ventili = []
    for quali in ((0,), (1,), (2,), (0, 1), (0, 1, 2)):
        P, medie, percent = [], [], []
        for e, v in zip(A, T):
            i = e["i"]; cc = {s: car(s, i) for s in v}; M = np.array(list(cc.values())); q0 = car(e["s"], i)
            sd = np.nanstd(M, 0) + 1e-9
            d = {s: np.sqrt(np.nansum([((c[a] - q0[a]) / sd[a]) ** 2 for a in quali])) for s, c in cc.items()}
            vicine = sorted(d, key=d.get)[:10]
            P.append({s: 1.0 for s in vicine}); medie.append(np.mean([v[s] for s in vicine]))
        m = estrai(A, T, blocchi(A, 1), 1500, pesi=P); ex = x - np.array(medie)
        print(f"10 più simili per {'+'.join(nomi[a] for a in quali):28s} loro {np.mean(medie):+.4f} in più {ex.mean():+.4f} t a blocchi di 3 {t_gruppi(ex, blocchi(A, 3)):.2f} batte {np.mean(x.mean() > m):.3f}")
    q = np.array([car(e["s"], e["i"])[0] for e in A])
    alt = [np.mean([v for s, v in t.items() if car(s, e["i"])[0] > np.log(1.15)]) if any(car(s, e["i"])[0] > np.log(1.15) for s in t) else np.nan for e, t in zip(A, T)]
    print("senza lista, monete del paniere salite oltre il 15% nelle 24 ore: media", np.nanmean(alt), "eventi", np.sum(~np.isnan(alt)), "| in lista salite oltre 15%:", x[q > np.log(1.15)].mean(), (q > np.log(1.15)).sum(), "le altre in lista", x[q <= np.log(1.15)].mean())
    # regola gemella senza la lista: ogni 4 ore (alle ore dei casi) la moneta fuori lista salita di più
    top = []
    for e, t in zip(A, T):
        s = max(t, key=lambda s: car(s, e["i"])[0]); top.append(t[s])
    print("al posto della moneta in lista quella salita di più fuori lista:", np.mean(top))


def sensi():
    D, A0, no, _ = pronti()
    def riga(nome, A, x=None, caso_=True, **k):
        for e in A:
            e["memo"] = {}
        if x is None:
            r = serie(D, A, **k); buoni = [j for j, q in enumerate(r) if q]; A = [A[j] for j in buoni]; x = np.array([r[j]["netto"] for j in buoni]); st = sum(r[j]["stop"] for j in buoni)
            dirz = np.mean([r[j]["rv"] + r[j]["rp"] > 0 for j in buoni])
        else:
            st, dirz = -1, np.nan
        T = candidati(D, A, **k); m = estrai(A, T, blocchi(A, 1), 1500); ex = x - np.array([np.mean(list(v.values())) for v in T])
        print(f"{nome:34s} casi {len(x):3d} media {x.mean():+.4f} mediana {np.median(x):+.4f} giuste {dirz:.3f} stop {st:2d} senza 3 {np.sort(x)[:-3].mean():+.4f} peggiore {x.min():+.3f} | in più {ex.mean():+.4f} (t3 {t_gruppi(ex, blocchi(A, 3)):.2f}) batte {np.mean(x.mean() > m):.3f}", flush=True)
    riga("base", A0)
    for s in (.15, .20, .225, .275, .30, .40, .50, None):
        riga(f"stop {s}", A0, stop=s)
    for h in (24, 36, 48, 58, 65, 79, 86, 96, 120):
        riga(f"tenuta {h}", [e for e in A0 if e["i"] + h < N], ore=h)
    for q in (1, 2, 4, 6, 12, 24):
        A, _ = ammetti(D, eventi()[0], q); riga(f"ingresso {q} ore dopo", A)
    A, _ = ammetti(D, eventi()[0], -1); riga("ingresso 1 ora prima (solo per vedere)", A)
    Ap, _ = ammetti(D, eventi(perse=True)[0]); riga("con le 8 entrate perse", Ap)
    r = serie(D, Ap); print({e["s"]: round(float(q["netto"]), 4) for e, q in zip(Ap, r) if e["persa"] and q}, "ammesse")
    x = np.array([q["netto"] for q in serie(D, A0)])
    sett = [e["g"].isocalendar()[1] for e in A0]
    for w in sorted(set(sett)):
        riga(f"senza la settimana {w} ({x[np.array(sett) == w].mean():+.4f}, {sett.count(w)})", [e for e, q in zip(A0, sett) if q != w])
    tot = defaultdict(float)
    for e, v in zip(A0, x):
        tot[e["s"]] += v
    m5 = sorted(tot, key=tot.get)[-5:]; print("cinque migliori", {s: round(tot[s], 3) for s in m5}, "somma", sum(tot[s] for s in m5), "su", x.sum())
    riga("senza le 5 monete migliori", [e for e in A0 if e["s"] not in m5])
    p5 = sorted(tot, key=tot.get)[:5]; print("cinque peggiori", {s: round(tot[s], 3) for s in p5})
    riga("senza le 5 peggiori", [e for e in A0 if e["s"] not in p5]); riga("senza le 5 migliori e le 5 peggiori", [e for e in A0 if e["s"] not in p5 + m5])
    visti = set(); A1 = [e for e in A0 if not (e["s"] in visti or visti.add(e["s"]))]; riga("solo la prima entrata di ogni moneta", A1)


def clima():
    D, A, no, _ = pronti(); R = serie(D, A)
    print("settimana casi  netto  venduta  paniere  fund.v  fund.p  stop | Bitcoin 72 ore  paniere peggiore")
    per = defaultdict(list)
    for e, r in zip(A, R):
        per[e["g"].isocalendar()[1]].append((e, r))
    for w, l in [*sorted(per.items()), ("tutte", list(zip(A, R)))]:
        f = lambda k: np.mean([r[k] for _, r in l])
        b = [D.O["BTCUSDT"][e["i"] + 72] / D.O["BTCUSDT"][e["i"]] - 1 for e, _ in l]
        print(f"{w!s:6s} {len(l):4d} {f('netto'):+.4f} {f('rv'):+.4f} {f('rp'):+.4f} {f('fv'):+.4f} {f('fp'):+.4f} {sum(r['stop'] for _, r in l):3d} | {np.mean(b):+.4f} {min(r['rp'] for _, r in l):+.3f}")
    rp = np.array([r["rp"] for r in R]); x = np.array([r["netto"] for r in R]); rv = np.array([r["rv"] for r in R])
    print("paniere giù:", (rp < 0).sum(), "casi, netto", x[rp < 0].mean(), "| paniere su:", (rp > 0).sum(), "netto", x[rp > 0].mean())
    for a, b in ((-9, -.05), (-.05, 0), (0, .05), (.05, 9)):
        m = (rp > a) & (rp <= b); print(f"  paniere fra {a:+.2f} e {b:+.2f}: {m.sum()} casi, netto {x[m].mean():+.4f}, venduta {rv[m].mean():+.4f}")
    beta = np.polyfit(rp, -rv, 1); print("beta della moneta sul paniere", beta[0], "resto (venduta neutra al beta)", (rv + beta[0] * rp).mean(), "corr netto-paniere", np.corrcoef(x, rp)[0, 1])
    o = D.O["BTCUSDT"]; q = [s for s in D.O if np.isfinite(D.O[s][24]) and np.isfinite(D.O[s][24 * 45])]
    print("Bitcoin 7 nov - 21 dic", o[24 * 45] / o[24] - 1, "monete con prezzo, mediana", np.median([D.O[s][24 * 45] / D.O[s][24] - 1 for s in q]), "media", np.mean([D.O[s][24 * 45] / D.O[s][24] - 1 for s in q]), len(q))


def _libro(s, giorno):
    """{secondi: {percentuale: USDT}} della profondità pubblica del giorno, o None."""
    import io, zipfile
    f = CACHE / "libro" / f"{s}-{giorno}.zip"; f.parent.mkdir(exist_ok=True)
    if not f.exists():
        r = S.get(f"https://data.binance.vision/data/futures/um/daily/bookDepth/{s}/{s}-bookDepth-{giorno}.zip", timeout=60)
        if r.status_code == 404:
            return None
        r.raise_for_status(); f.write_bytes(r.content)
    out = defaultdict(dict)
    with zipfile.ZipFile(f) as z:
        for riga in z.read(z.namelist()[0]).decode().splitlines()[1:]:
            a, q, _, u = riga.split(",")
            out[datetime.strptime(a, "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC).timestamp()][float(q)] = float(u)
    return out


def minuti(s, da, a, cosa="klines"):
    f = CACHE / "minuti" / f"{cosa}-{s}-{da}-{a}.json"; f.parent.mkdir(exist_ok=True)
    if not f.exists():
        r = chiedi(cosa, symbol=s, interval="1m", startTime=da * 1000, endTime=a * 1000 - 1, limit=1000)
        f.write_text(json.dumps([[x[0] // 1000] + [float(q) for q in x[1:5]] + [float(x[7])] for x in r]))
    return json.loads(f.read_text())


def esecuzione():
    """Prezzi scambiati al posto del mark, minuti veri attorno all'ingresso e allo stop, profondità."""
    D, A, no, _ = pronti(); R = serie(D, A); x = np.array([r["netto"] for r in R])
    # 1. mark contro ultimo prezzo scambiato, tutte e due le gambe
    y = []
    for e, r in zip(A, R):
        s, i, h = e["s"], e["i"], r["x"]
        q = [z for z in e["pan"] if z in D.O and D.O[z][i] == D.O[z][i]]
        def ko(z, k):
            v = D.KO[z][k]
            return v if v == v and k < D.fine[z] else D.KC[z][:min(k, D.fine[z])][-1]
        rp = np.mean([ko(z, h) / D.KO[z][i] - 1 for z in q])
        rv = r["rv"] if r["stop"] else 1 - ko(s, h) / D.KO[s][i]
        if r["stop"]:
            rv = 1 - 1.2625 * D.O[s][i] / D.KO[s][i] if abs(r["rv"] + .2625) < 1e-9 else r["rv"]
        y.append(rv + rp - .0024 + r["fv"] - r["fp"])
    print("con i prezzi scambiati al posto del mark", np.mean(y), "contro", x.mean(), "| scarto ingresso mark-scambi medio", np.mean([D.KO[e["s"]][e["i"]] / D.O[e["s"]][e["i"]] - 1 for e in A]))
    # 2. stop al minuto
    ist, riga = [], []
    for e, r in zip(A, R):
        if not r["stop"]:
            continue
        s, i = e["s"], e["i"]; p0 = D.O[s][i]; ora = r["x"] - 1
        da = (T0 + ora) * 3600
        m, k = minuti(s, da, da + 5400, "markPriceKlines"), minuti(s, da, da + 5400)
        j = next((n for n, q in enumerate(m) if q[2] >= 1.25 * p0), None)
        if j is None:
            print("stop non trovato al minuto", s); continue
        peg = max(k[j][2], k[min(j + 1, len(k) - 1)][2]) / p0 - 1; dopo = k[min(j + 1, len(k) - 1)][1] / p0 - 1; ch = k[j][4] / p0 - 1
        d = _libro(s, datetime.fromtimestamp(m[j][0], UTC).date()); prof = None
        if d:
            tt = min(d, key=lambda q: abs(q - m[j][0])); prof = d[tt].get(1.0)
        riga.append((s, ch, dopo, peg, prof)); ist.append((e, r, ch, dopo, peg))
        print(f"{s:14s} {datetime.fromtimestamp(m[j][0], UTC):%m-%d %H:%M} apertura mark {m[j][1]/p0-1:+.3f} | chiusura del minuto {ch:+.3f} minuto dopo {dopo:+.3f} peggio in 2 minuti {peg:+.3f} | dopo alle 72 ore {D.px(s, i + 72)/p0-1:+.3f} | entro l'1% {prof and round(prof)} USDT")
    for nome, q in (("chiusura del minuto", 2), ("apertura del minuto dopo", 3), ("prezzo peggiore dei due minuti", 4)):
        z = x.copy(); m = {id(a[0]): a for a in ist}
        for n, (e, r) in enumerate(zip(A, R)):
            if id(e) in m:
                z[n] += -m[id(e)][q] - r["rv"]
        print("uscita allo stop:", nome, "scarto medio oltre +25%", np.mean([a[q] - .25 for a in ist]), "massimo", max(a[q] - .25 for a in ist), "media della prova", z.mean())
    # 3. profondità all'ingresso
    prof, sp = [], []
    for e in A:
        t = (T0 + e["i"]) * 3600; d = _libro(e["s"], datetime.fromtimestamp(t, UTC).date())
        if d:
            q = d[min(d, key=lambda u: abs(u - t))]; prof.append((min(q.get(-.2, 0), q.get(.2, 0)), q.get(-1.0, 0), e["s"]))
    a = np.array([q[:2] for q in prof]); print("profondità all'ingresso, casi", len(a), "entro 0,2%: min/10°/mediana", a[:, 0].min(), np.quantile(a[:, 0], .1), np.median(a[:, 0]), "| entro 1% in acquisto", a[:, 1].min(), np.quantile(a[:, 1], .1), np.median(a[:, 1]))


def conto():
    """Mille dollari: minimi veri, paniere eseguibile, conto con una posizione unica per moneta."""
    D, A, no, _ = pronti(); R = serie(D, A); info = json.loads((CACHE / "ei.json").read_text())
    x = np.array([r["netto"] for r in R])
    ap = []
    for e, r in zip(A, R):
        v = [q["s"] for q in A if q["i"] <= e["i"]]
        ap.append(sum(1 for a, b in zip(A, R) if a["i"] <= e["i"] < b["x"]))
    print("casi aperti insieme: mediana", np.median(ap), "massimo", max(ap))
    print("stato di oggi delle monete vendute:", Counter(info.get(e["s"], {"status": "assente"})["status"] for e in A), {e["s"] for e in A if info.get(e["s"], {"status": "x"})["status"] != "TRADING"})
    print("minimo delle vendute:", Counter(info[e["s"]]["min"] for e in A if e["s"] in info), "| arrotondamento di 50 USDT al passo:", max(abs(round(50 / D.KO[e["s"]][e["i"]] / info[e["s"]]["passo"]) * info[e["s"]]["passo"] * D.KO[e["s"]][e["i"]] / 50 - 1) for e in A if e["s"] in info))
    print("ordine del paniere con 50 USDT:", 50 / max(len(e["pan"]) for e in A), 50 / min(len(e["pan"]) for e in A), "USDT a moneta")
    # panieri eseguibili: Bitcoin, Bitcoin+Ether, le 5/9 più scambiate, 9 a caso
    V = {s: np.concatenate([[0], np.cumsum(np.nan_to_num(D.V[s]))]) for s in D.V}
    rng = np.random.default_rng(5)
    def con(scegli):
        z, p = [], []
        for e, r in zip(A, R):
            q = scegli(e); rp, fp, _ = cesto(D, q, e["i"], r["x"]); z.append(r["rv"] + rp - .0024 + r["fv"] - fp); p.append(rp)
        return np.array(z)
    vol = lambda e: sorted(e["pan"], key=lambda s: V[s][e["i"] - 2] - V[s][max(0, e["i"] - 26)], reverse=True)
    g3 = blocchi(A, 3)
    for nome, f in (("tutto il paniere", lambda e: e["pan"]), ("solo Bitcoin", lambda e: ["BTCUSDT"]), ("Bitcoin ed Ether", lambda e: ["BTCUSDT", "ETHUSDT"]), ("le 5 più scambiate", lambda e: vol(e)[:5]), ("le 9 più scambiate", lambda e: vol(e)[:9]), ("le 20 più scambiate", lambda e: vol(e)[:20])):
        z = con(f); print(f"  paniere: {nome:22s} media {z.mean():+.4f} t3 {t_gruppi(z, g3):.2f} dev {z.std():.3f} senza 3 {np.sort(z)[:-3].mean():+.4f} corr con la prova {np.corrcoef(z, x)[0, 1]:.3f}")
    zz = [con(lambda e: list(rng.choice(e["pan"], 9, replace=False))).mean() for _ in range(60)]; print("  paniere: 9 a caso", np.mean(zz), "fra", min(zz), "e", max(zz))
    nv = np.array([r["rv"] + r["fv"] - .0014 for r in R]); print(f"  sola venduta media {nv.mean():+.4f} t3 {t_gruppi(nv, g3):.2f}")
    # conto a mercato ogni ora: 50 per lato, al massimo 12
    def corri(lato=50, insieme=12, membri=lambda e: e["pan"]):
        eq = np.zeros(N + 1); lordo = np.zeros(N + 1); aperti = []; presi = 0
        for e, r in zip(A, R):
            aperti = [q for q in aperti if q > e["i"]]
            if len(aperti) >= insieme:
                continue
            aperti.append(r["x"]); presi += 1; i, h = e["i"], r["x"]
            q = [s for s in membri(e) if s in D.O and D.O[s][i] == D.O[s][i]]; p0 = D.O[e["s"]][i]
            for k in range(i + 1, h):
                eq[k] += lato * (1 - D.px(e["s"], k) / p0 + np.mean([D.px(s, k) / D.O[s][i] - 1 for s in q]) - .0024)
            lordo[i:h] += 2 * lato
            rp, fp, _ = cesto(D, q, i, h); eq[h:] += lato * (r["rv"] + rp - .0024 + r["fv"] - fp)
        c = 1000 + eq; return presi, eq[-1], float((c / np.maximum.accumulate(c) - 1).min()), lordo.max(), lordo[lordo > 0].mean()
    print("conto 50 USDT per lato:", corri()); print("  con le 9 più scambiate:", corri(membri=lambda e: vol(e)[:9]))
    aperte = np.zeros(N)
    peg = 0
    print("funding pagato da chi vende: media", np.mean([-r["fv"] for r in R]), "peggiore", min((r["fv"], e["s"]) for e, r in zip(A, R)), "casi oltre 1%", sum(r["fv"] < -.01 for r in R), "oltre 3%", sum(r["fv"] < -.03 for r in R), "| intervalli", Counter(int(np.median(np.diff(D.F[e["s"]][0])) / H) for e in A))


def riga(D, nome, A, x=None, **k):
    x = np.array([r["netto"] for r in serie(D, A, **k)]) if x is None else x
    print(f"{nome:44s} casi {len(x):3d} media {x.mean():+.4f} mediana {np.median(x):+.4f} t3 {t_gruppi(x, blocchi(A, 3)):.2f}")
    return x


def extra():
    D, A, no, _ = pronti(); R = serie(D, A); x = riga(D, "base", A); T = candidati(D, A)
    ex = x - np.array([np.mean(list(v.values())) for v in T])
    print("dev dei casi", x.std(ddof=1), "dev dell'in più", ex.std(ddof=1), "t semplice", x.mean() / x.std(ddof=1) * len(x) ** .5, ex.mean() / ex.std(ddof=1) * len(x) ** .5)
    s = np.sort(x)[::-1]; print("concentrazione: 5 casi migliori", s[:5].sum() / x.sum(), "10 migliori", s[:10].sum() / x.sum(), "5 peggiori", s[-5:].sum() / x.sum(), "| tagliata 5% per parte", s[7:-7].mean(), "| profitto/perdita", s[s > 0].sum() / -s[s < 0].sum(), "in guadagno", (x > 0).mean())
    gg = defaultdict(float)
    for e, v in zip(A, x):
        gg[e["g"]] += v
    q = np.sort(list(gg.values()))[::-1]; print("5 giorni migliori", q[:5].sum() / x.sum(), "giorni in guadagno", (q > 0).mean(), len(q))
    rp = np.array([r["rp"] for r in R]); m = rp <= -.05; print("casi col paniere sotto -5%: quota del guadagno", x[m].sum() / x.sum(), "senza", x[~m].mean(), "giorni", len({e["g"] for e, z in zip(A, m) if z}))
    print("costo: spese 0,24% + funding", np.mean([.0024 - r["fv"] + r["fp"] for r in R]), "| paniere anche lui 0,14%:", (x - .0004).mean())
    # funding al regolamento dell'istante d'ingresso: chi entra alle 08:00 lo paga o no?
    y = []
    for e, r in zip(A, R):
        d = D.F[e["s"]]; j = np.searchsorted(d[0], (T0 + e["i"]) * H); prima = (d[1][j + 1] - d[1][j]) if j < len(d[0]) and d[0][j] == (T0 + e["i"]) * H else 0
        y.append(r["netto"] - prima)
    print("senza il pagamento dell'istante d'ingresso sulla venduta", np.mean(y))
    pn = [j for j, e in enumerate(A) if e["s"] == "PNUTUSDT"]; print("PNUT", [(round(x[j], 4), R[j]["tolta"]) for j in pn])
    # la regola della lista
    for nome, f in (("posizione 1-7", lambda e: e["pos"] <= 7), ("posizione 8-15", lambda e: e["pos"] > 7), ("rango fino a 100", lambda e: e["rango"] <= 100), ("rango 101-300", lambda e: 100 < e["rango"] <= 300), ("rango oltre 300", lambda e: e["rango"] > 300)):
        riga(D, nome, [e for e in A if f(e)])
    for g in (1, 3, 5, 10, 14):
        ev = eventi(giorni=g, da=datetime(2026, 11, 7, 16, 23, tzinfo=UTC) if g <= 7 else datetime(2026, 10, 31 if g < 10 else 31, 16, 23, tzinfo=UTC) + timedelta(days=g))[0]
        B, _ = ammetti(D, ev); riga(D, f"assente da {g} giorni invece di 7", B)
        if g > 7:
            da = min(e["vera"] for e in B); riga(D, "   la regola a 7 giorni sulle stesse date", [e for e in A if e["vera"] >= da])
    # il buco di 60 ore nella lista
    ore = sorted({datetime.strptime(r["ora"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC).timestamp() for r in csv.DictReader(open(RADICE / "research/notizie/archivio/tendenze.csv", encoding="utf-8"))})
    buchi = [(a, b) for a, b in zip(ore, ore[1:]) if b - a > 6 * 3600]; print("buchi della lista oltre 6 ore", [(str(datetime.fromtimestamp(a, UTC))[5:16], round((b - a) / 3600, 1)) for a, b in buchi])
    dopo = {b for a, b in buchi}; j = [e for e in A if e["scritta"] in dopo]
    if j:
        riga(D, "entrate nel primo giro dopo un buco", j); riga(D, "senza quelle", [e for e in A if e["scritta"] not in dopo])
    v = [D.V[e["s"]][e["i"]] for e in A]; print("volume nell'ora d'ingresso: minimo", min(v), "decimo", np.quantile(v, .1))
    # casi già visti (fuori dal giudizio): 18-23 dicembre, finestra finita nei dati letti
    B, _ = ammetti(D, eventi(da=datetime(2026, 12, 18, tzinfo=UTC), a=datetime(2026, 12, 27, tzinfo=UTC))[0]); B = [e for e in B if e["i"] + 72 < N]
    z = riga(D, "GIÀ VISTI, fuori dal giudizio (18-23 dic)", B); print("   ", [(e["s"], round(float(a), 3)) for e, a in zip(B, z)])


def avanti():
    """Quanti casi servono: i cinque punti ricampionando i giorni del gruppo (blocchi di 3 giorni) con il vantaggio pieno, a metà, nullo."""
    c = pickle.loads((CACHE / "contro.pkl").read_bytes()); D, A, no, _ = pronti()
    R = serie(D, A); x = c["x"]; ex = x - c["mc"]; lordo = np.array([r["rv"] + r["rp"] for r in R]); dv = np.mean([np.std(list(t.values())) for t in c["T"]])
    g = np.unique(blocchi(A, 3), return_inverse=True)[1]; B = [np.flatnonzero(g == k) for k in range(g.max() + 1)]
    rng = np.random.default_rng(7)
    print("casi a settimana", len(A) / ((A[-1]["vera"] - A[0]["vera"]) / 604800), "dev dei candidati", dv)
    for n in (50, 100, 150, 200, 300, 400, 600):
        for nome, sposta in (("pieno", 0.0), ("metà", -ex.mean() / 2), ("nullo", -ex.mean())):
            E = Counter(); M = 4000
            for _ in range(M):
                idx = np.concatenate([B[k] for k in rng.integers(len(B), size=len(B) * (n // 60 + 2))])[:n]
                y = x[idx] + sposta; m = y.mean(); caso_ = c["mc"][idx].mean(); se0 = 0.0095 * np.sqrt(148 / n)
                p = [m >= .01, np.mean(lordo[idx] + sposta > 0) >= .55, (m - caso_) / se0 >= 1.995, np.sort(y)[:-3].mean() > 0 and m > .0024]
                E["cinque"] += all(p); E["media>0"] += m > 0; E["media>1%"] += m >= .01; E["caso 97,7"] += p[2]; E["caso 84"] += (m - caso_) / se0 >= 1; E["sotto -1%"] += m < -.01
                y2 = np.concatenate([y, x]); E["insieme >1%"] += y2.mean() >= .01
            print(n, nome, {k: round(E[k] / M, 3) for k in ("cinque", "media>0", "media>1%", "caso 97,7", "caso 84", "sotto -1%", "insieme >1%")})


def vero():
    """Un conto solo con una posizione per moneta: minimi e passi veri, variazioni sotto il minimo saltate, chiusure permesse."""
    D, A, no, _ = pronti(); R = serie(D, A); info = json.loads((CACHE / "ei.json").read_text())
    pren = []; aperti = []
    for e, r in zip(A, R):
        aperti = [q for q in aperti if q > e["i"]]
        if len(aperti) < 12:
            aperti.append(r["x"]); pren.append((e, r))
    def corri(cap, quota=.05, membri=None, minimi=True):
        lato = cap * quota; voluto = defaultdict(float); q = defaultdict(float); cassa = 0.0; spese = 0.0; salt = fatti = 0; ev = defaultdict(list); eq = []; netto = []; lorda = []
        for e, r in pren:
            mm = [s for s in (membri(e) if membri else e["pan"]) if s in D.O and D.O[s][e["i"]] == D.O[s][e["i"]]]
            lista = [(s, lato / len(mm) / D.O[s][e["i"]]) for s in mm]; ven = (e["s"], -lato / D.O[e["s"]][e["i"]])
            for s, w in lista + [ven]:
                ev[e["i"]].append((s, w))
            for s, w in lista:
                ev[r["x"]].append((s, -w))
            ev[r["x"]].append((e["s"], -ven[1], (1 - r["rv"]) * D.O[e["s"]][e["i"]], r["stop"]))
        for h in range(min(ev), max(ev) + 1):
            tocc = set()
            for z in ev.get(h, ()):
                voluto[z[0]] += z[1]; tocc.add(z[0])
            fermi = {z[0]: z[2] for z in ev.get(h, ()) if len(z) == 4 and z[3]}
            for s in tocc:
                p = D.px(s, h); ob = voluto[s] if abs(voluto[s]) * p > 1e-6 else 0.0; d = ob - q[s]
                if minimi and s in info:
                    st = info[s]["passo"]; d = round(d / st) * st
                    if abs(d) * p < info[s]["min"] and not (ob == 0 and q[s] != 0):
                        salt += abs(ob - q[s]) * p > 1e-3; continue
                    if ob == 0:
                        d = -q[s]
                if abs(d) * p < 1e-9:
                    continue
                pe = fermi.get(s, p) if d > 0 else p
                cassa -= d * pe; spese += abs(d) * p * .0007; q[s] += d; fatti += 1
            for s in q:                                        # funding dell'ora
                if q[s] and s in D.F:
                    f = D.fund(s, h, h + 1); cassa -= f * q[s] * D.px(s, h)
            v = sum(q[s] * D.px(s, h) for s in q if q[s]); eq.append(cap + cassa - spese + v)
            netto.append(v / cap); lorda.append(sum(abs(q[s]) * D.px(s, h) for s in q if q[s]) / cap)
        eq = np.array(eq); return f"esposizione netta media {np.mean(netto):+.3f} (da {min(netto):+.2f} a {max(netto):+.2f}) lorda {np.mean(lorda):.2f} guadagno {eq[-1] / cap - 1:+.4f} discesa {(eq / np.maximum.accumulate(eq) - 1).min():+.4f} ordini fatti {fatti} saltati {salt}"
    V = {s: np.concatenate([[0], np.cumsum(np.nan_to_num(D.V[s]))]) for s in D.V}
    vol = lambda n: lambda e: sorted(e["pan"], key=lambda s: V[s][e["i"] - 2] - V[s][max(0, e["i"] - 26)], reverse=True)[:n]
    print("casi presi", len(pren))
    print("senza minimi, tutto il paniere   ", corri(1000, minimi=False))
    for cap in (500, 1000, 2000, 5000, 10000):
        print(f"minimi veri, tutto il paniere, {cap:6d}", corri(cap))
    for n in (5, 9, 20):
        print(f"minimi veri, le {n} più scambiate, 1000", corri(1000, membri=vol(n)))
    print("minimi veri, solo Bitcoin, 1000", corri(1000, membri=lambda e: ["BTCUSDT"]))


def allunga():
    """Le ore dal 27 dicembre a oggi, solo per i casi già visti dalla prova 255 (fuori dal giudizio)."""
    D = pickle.loads((CACHE / "ore.pkl").read_bytes()); da = (T0 + 51 * 24) * H; fine = (T0 + 56 * 24) * H - 1
    for s in D["m"]:
        r = chiedi("klines", symbol=s, interval="1h", startTime=da, endTime=fine, limit=499) or []
        D["k"][s] += [[int(x[0]) // H] + [float(x[i]) for i in (1, 2, 3, 4, 7)] for x in r]
        r = chiedi("markPriceKlines", symbol=s, interval="1h", startTime=da, endTime=fine, limit=499) or []
        D["m"][s] += [[int(x[0]) // H] + [float(x[i]) for i in (1, 2, 3, 4)] for x in r]
        D["f"][s] += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in chiedi("fundingRate", symbol=s, startTime=da, endTime=fine, limit=1000) or []]
        time.sleep(0.75)
    (CACHE / "ore_56.pkl").write_bytes(pickle.dumps(D)); print("allungato")


def visti():
    """I casi del 18-27 dicembre, già visti e fuori dal giudizio: solo informazione. Vuole --lungo."""
    D = Dati(); B, _ = ammetti(D, eventi(da=datetime(2026, 12, 18, tzinfo=UTC), a=datetime(2026, 12, 28, tzinfo=UTC))[0])
    fine = max(np.flatnonzero(D.O["BTCUSDT"] == D.O["BTCUSDT"])); B = [e for e in B if e["i"] + 72 <= fine]; R = serie(D, B)
    for e, r in zip(B, R):
        print(f"{e['s']:14s} {datetime.fromtimestamp((T0+e['i'])*3600, UTC):%m-%d %H} netto {r['netto']:+.4f} venduta {r['rv']:+.4f} paniere {r['rp']:+.4f} fund {r['fv']:+.4f} {'STOP' if r['stop'] else ''}")
    x = riga(D, "già visti, 18-27 dicembre", B, np.array([r["netto"] for r in R])); T = candidati(D, B); mc = np.array([np.mean(list(v.values())) for v in T])
    print("media dei candidati", mc.mean(), "in più", (x - mc).mean(), "batte", np.mean(x.mean() > estrai(B, T, blocchi(B, 1), 3000)), "giuste", np.mean([r["rv"] + r["rp"] > 0 for r in R]), "stop", sum(r["stop"] for r in R), "venduta", np.mean([r["rv"] for r in R]), "paniere", np.mean([r["rp"] for r in R]))
    A, _ = ammetti(D, eventi()[0]); y = np.array([r["netto"] for r in serie(D, A)]); z = np.concatenate([y, x]); C = A + B
    print("tutti insieme (148 + già visti)", len(z), z.mean(), "t3", t_gruppi(z, blocchi(C, 3)), "senza 3", np.sort(z)[:-3].mean())


def ingresso():
    """Vendere 1, 5, 15, 30 minuti dopo l'ora scritta nelle regole (prezzi scambiati al minuto; il paniere resta all'ora)."""
    D, A, no, _ = pronti(); R = serie(D, A); x = np.array([r["netto"] for r in R]); K = []
    for e in A:
        da = (T0 + e["i"]) * 3600; K.append(minuti(e["s"], da, da + 3600))
    for m in (0, 1, 5, 15, 30, 45):
        d = np.array([k[m][1] / k[0][1] for k in K]); z = np.array([v + (1 - r["rv"]) * (1 - 1 / q) for v, r, q in zip(x, R, d)])
        print(f"vendita {m:2d} minuti dopo: prezzo medio {d.mean() - 1:+.4f}, media {z.mean():+.4f}")
    peg = np.array([min(k[0][3], k[1][3]) / k[0][1] - 1 for k in K]); print("al prezzo peggiore dei primi due minuti", (x + (1 - np.array([r["rv"] for r in R])) * peg).mean(), "| minuti senza scambi nei primi 5", sum(q[5] == 0 for k in K for q in k[:5]))
    presi, aperti = [], []
    for e, r in zip(A, R):
        aperti = [q for q in aperti if q > e["i"]]; presi.append(len(aperti) < 12)
        if presi[-1]:
            aperti.append(r["x"])
    p = np.array(presi); print("conto: presi", p.sum(), "media", x[p].mean(), "| saltati", (~p).sum(), "media", x[~p].mean(), "| tutti a 50 USDT", 50 * x.sum())
    # peggior giorno del conto, posizioni di quel momento
    tutti = sorted(x); print("perdite oltre -25%:", sum(v < -.25 for v in tutti), "stop per giorno al massimo", max(Counter((e["i"] + r["x"] - e["i"]) // 24 for e, r in zip(A, R) if r["stop"]).values()))
    w = defaultdict(float)
    for e, v in zip(A, x):
        w[e["g"].isocalendar()[1]] += 50 * v / 1000
    w = np.array(list(w.values())); print("somma per settimana sul conto da 1.000", w.round(4), "t", w.mean() / w.std(ddof=1) * len(w) ** .5, "su", len(w), "settimane")


def piccolo():
    """Dieci monete del paniere a sorte, 6 USDT l'una, con minimi e passi veri; primo sguardo a 100 casi."""
    D, A, no, _ = pronti(); R = serie(D, A); info = json.loads((CACHE / "ei.json").read_text()); rng = np.random.default_rng(11)
    for n, usdt in ((10, 6), (10, 10), (20, 6)):
        medie = []; L = []
        for e in A:
            l = []
            for s in e["pan"]:
                p = D.O[s][e["i"]]
                if s in info and p == p and info[s]["min"] <= 5 and round(usdt / p / info[s]["passo"]) * info[s]["passo"] * p >= 5:
                    l.append(s)
            L.append(l)
        for _ in range(200):
            z = []
            for e, q, l in zip(A, R, L):
                k = cesto(D, list(rng.choice(l, n, replace=False)), e["i"], q["x"]); z.append(q["rv"] + k[0] - .0024 + q["fv"] - k[1])
            medie.append(np.mean(z))
        print(f"{n} a sorte da {usdt} USDT: media {np.mean(medie):+.4f}, dal 5% al 95% {np.quantile(medie, .05):+.4f} {np.quantile(medie, .95):+.4f}, sotto +1%: {np.mean(np.array(medie) < .01):.3f}; monete ammesse per caso, minimo {min(map(len, L))}")
    c = pickle.loads((CACHE / "contro.pkl").read_bytes()); x = c["x"]; ex = x - c["mc"]
    g = np.unique(blocchi(A, 3), return_inverse=True)[1]; B = [np.flatnonzero(g == k) for k in range(g.max() + 1)]
    for nome, s in (("pieno", 0), ("metà", -ex.mean() / 2), ("nullo", -ex.mean())):
        p, q = [], []
        for _ in range(6000):
            i = np.concatenate([B[k] for k in rng.integers(len(B), size=len(B) * 3)])[:100]; m = x[i].mean() + s
            p.append(m > 0 and (m - c["mc"][i].mean()) / (.0095 * np.sqrt(1.48)) >= 1); q.append(m < -.01)
        print("primo sguardo a 100 casi, vantaggio", nome, "passa", np.mean(p), "sotto -1%", np.mean(q))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
