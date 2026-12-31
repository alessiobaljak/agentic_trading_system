"""Audit della prova 255 (monete di tendenza di CoinGecko), 31 dicembre 2026. Tutto riscritto da zero: non importa niente dalla prova.

Uso, dalla radice del repo:  python3 -I audits/repro/prova255_2026-12-31.py <comando> --cache <cartella>
  scarica   file pubblici di data.binance.vision (candele, mark, premio, funding di novembre) in <cache>; un processo solo
  eventi    prime entrate, ora vera, abbinamento e volume rifatti; confronto con misura.json
  casi      i casi a 24/72/168 ore rifatti (mark, Bitcoin, spese, funding con l'intervallo vero di ogni moneta)
  ore       monete e ore a caso negli stessi giorni, concentrazione, Bitcoin su e giu'
  caso      quanto e' probabile per caso: monete a caso alle stesse ore, blocchi di giorni, spostamento delle ore
  soglia    quanto spesso la regola del punto 9 dice «serve» senza nessun effetto (guardata ogni giorno, ogni lunedi', una volta)
  calibra   la stima del funding dal premio contro il funding vero di novembre
  anteprima magma stop commit esclusi   (vedi i commenti accanto a ogni comando)
  tenuta    senza i migliori, a meta', costi piu' alti, ritardi, soglia del volume, movimento contrario massimo
Legge solo tendenze.csv, nomi_2026-12.json e misura.json del repo. Non scrive fuori da <cache> e audits/repro/."""
import csv, io, json, math, os, statistics as st, subprocess, sys, urllib.request, urllib.error, zipfile
from bisect import bisect_left
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import numpy as np

U = timezone.utc
H = timedelta(hours=1)
RAD = os.getcwd()
NOT = os.path.join(RAD, "research", "notizie")
CACHE = sys.argv[sys.argv.index("--cache") + 1]
B = "https://data.binance.vision/data/futures/um"
ESCL = {"BTC", "ETH", "USDT", "USDC", "USDE", "FDUSD", "DAI", "TUSD", "USDD", "USD1", "PYUSD", "BUSD", "USDS", "FRAX", "USDG", "RLUSD", "USDP",
        "GUSD", "WBTC", "WETH", "STETH", "WSTETH", "WEETH", "CBBTC", "CBETH", "RETH", "WBETH", "WBNB", "BETH", "TBTC"}
DAL = datetime(2026, 12, 18, tzinfo=U)
GG = [(datetime(2026, 12, 9, tzinfo=U) + timedelta(days=k)) for k in range(22)]      # 9 - 30 dicembre


def prendi(url, dove):
    if os.path.exists(dove):
        return os.path.getsize(dove) > 0
    os.makedirs(os.path.dirname(dove), exist_ok=True)
    for giro in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                b = r.read()
            with open(dove + ".p", "wb") as f:
                f.write(b)
            os.replace(dove + ".p", dove)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
        except Exception:
            pass
    raise RuntimeError(url)


def righe(dove):
    with zipfile.ZipFile(dove) as z:
        t = z.read(z.namelist()[0]).decode("utf-8-sig")
    r = [x.split(",") for x in t.splitlines() if x.strip()]
    return r if r[0][0].lstrip("-").isdigit() else r[1:]


def percorso(tipo, s, g):
    n = f"{s}-1h-{g:%Y-%m-%d}.zip"
    return f"{B}/daily/{tipo}/{s}/1h/{n}", os.path.join(CACHE, tipo, s, n)


def elenco():
    return json.load(open(os.path.join(NOT, "nomi_2026-12.json")))["elenco"]


def serie(tipo, s):
    """{ora dall'epoca: (apertura, massimo, minimo, chiusura, volume in USDT)}"""
    out = {}
    for g in GG:
        d = percorso(tipo, s, g)[1]
        if os.path.exists(d):
            for r in righe(d):
                ts = int(r[0]);  ts = ts // 1000 if ts > 10 ** 14 else ts
                out[ts // 3600000] = (float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]))
    return out


def ep(t):
    return int(t.timestamp()) // 3600


# ------------------------------------------------------------------ eventi
def eventi():
    giri = {}
    with open(os.path.join(NOT, "archivio", "tendenze.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            giri.setdefault(datetime.strptime(r["ora"], "%Y-%m-%d %H:%M").replace(tzinfo=U), []).append(r)
    fc = os.path.join(CACHE, "commit.json")
    if not os.path.exists(fc):
        o = subprocess.run(["gh", "api", "--paginate", "repos/alessiobaljak/agentic_trading_system/commits?path=research/notizie/archivio/tendenze.csv&per_page=100",
                            "--jq", ".[]|.commit.committer.date"], capture_output=True, text=True, check=True).stdout.split()
        json.dump(sorted(o), open(fc, "w"))
    comm = [datetime.fromisoformat(x.replace("Z", "+00:00")) for x in json.load(open(fc))]
    nomi, ultimo, ev = elenco(), {}, []
    per_sigla = {}
    for s, x in nomi.items():
        per_sigla.setdefault(x["sigla"].upper(), []).append(s)
    for ora in sorted(giri):
        for r in giri[ora]:
            i = r["id"]
            if (i not in ultimo) or (ora - ultimo[i] > timedelta(days=7)):
                k = bisect_left(comm, ora)
                vera = max(ora, comm[k]) if k < len(comm) else None
                if vera and vera >= DAL:
                    sig, rg = r["sigla"].upper(), r["rango_capitalizzazione"]
                    c = per_sigla.get(sig, [])
                    mot = ""
                    if sig in ESCL or "wrapped" in i or "bridged" in i: mot = "esclusa"
                    elif not rg.isdigit(): mot = "senza rango"
                    elif int(rg) > 1000: mot = "rango oltre 1000"
                    elif not c: mot = "senza perpetuo"
                    elif len(c) > 1: mot = "ambigua"
                    elif nomi[c[0]]["nome"].lower().split()[0].split("(")[0] != r["nome"].lower().split()[0].split("(")[0]: mot = "nome diverso"
                    ev.append(dict(ora=ora, vera=vera, id=i, sigla=sig, pos=int(r["posizione"]), rango=int(rg) if rg.isdigit() else None,
                                   s=None if mot else c[0], motivo=mot, prima=ultimo.get(i)))
        for r in giri[ora]:
            ultimo[r["id"]] = ora
    for e in ev:
        e["ing"] = e["vera"].replace(minute=0, second=0, microsecond=0) + 2 * H
    return ev, giri, comm


def volume(k, vera):
    f = ep(vera)
    v = [k.get(h) for h in range(f - 24, f)]
    return None if any(x is None for x in v) else sum(x[4] for x in v)


def ammessi(ev, minimo=5e6):
    out = []
    for e in ev:
        if e["s"]:
            e["k"] = serie("klines", e["s"])
            e["vol"] = volume(e["k"], e["vera"])
            if e["vol"] is not None and e["vol"] >= minimo:
                out.append(e)
    return out


def intervallo(s):
    d = os.path.join(CACHE, "funding", f"{s}-11.zip")
    if not os.path.exists(d):
        return None
    r = righe(d)
    return [int(x[1]) for x in r][-1], float(np.mean([float(x[-1]) for x in r]))


MANCA = set()


def funding(s, a, b, ore):
    """Somma dei tassi ai regolamenti in [a, b), formula di Binance: (premio medio + (interesse - premio) entro 0,05%) / (8 / ore).
    ore = intervallo del simbolo. Formula scelta sul funding VERO di novembre di 40 monete (comando calibra): errore medio nel mese
    0,29 punti con la divisione, 4,57 senza; la stima della prova (sempre 8 ore) 0,21 punti."""
    p = serie("premiumIndexKlines", s)
    tot, h = 0.0, a
    while h < b:
        if h % ore == 0:
            x = [p.get(q) for q in range(h - ore, h)]
            if any(y is None for y in x):                 # mai per i 34 casi della misura; succede solo fra gli scartati per volume
                MANCA.add(s);  x = [y for y in x if y is not None]
                if not x: h += 1;  continue
            m = sum(y[3] for y in x) / len(x)
            tot += (m + max(-0.0005, min(0.0005, 0.0001 - m))) * ore / 8
        h += 1
    return tot


def tst(x):
    x = np.asarray(x, float)
    return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 1 else float("nan")


def rifai(ev, ore=72, ritardo=0, prezzo="markPriceKlines", campo_funding="vero"):
    """[(evento, lordo verso giu', funding moneta, funding Bitcoin)]"""
    btc = serie(prezzo, "BTCUSDT")
    out = []
    for e in ev:
        m = e.setdefault("m_" + prezzo, serie(prezzo, e["s"]))
        a = ep(e["ing"]) + ritardo;  b = a + ore
        if not all(x in m and x in btc for x in (a, b)):
            continue
        r, rb = m[b][0] / m[a][0] - 1, btc[b][0] / btc[a][0] - 1
        iv = intervallo(e["s"])
        ft = funding(e["s"], a, b, 8 if campo_funding == "otto" else (iv[0] if iv else 8))
        fb = funding("BTCUSDT", a, b, 8)
        out.append((e, rb - r, ft, fb, r, rb, iv))
    return out


def giorni(c, val):
    g = {}
    for x, v in zip(c, val):
        g.setdefault(x[0]["vera"].date(), []).append(v)
    return g


def soglia(n):
    return st.NormalDist().inv_cdf(1 - 0.0228 * min(1, n / 60) ** 2 / 2)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "scarica":
        ev, _, _ = eventi()
        ss = sorted(elenco())
        lav = [percorso("klines", s, g) for s in ss for g in GG]
        es = sorted({e["s"] for e in ev if e["s"]} | {"BTCUSDT"})
        lav += [percorso(t, s, g) for t in ("markPriceKlines", "premiumIndexKlines") for s in es for g in GG if g >= datetime(2026, 12, 16, tzinfo=U)]
        lav += [(f"{B}/monthly/fundingRate/{s}/{s}-fundingRate-2026-11.zip", os.path.join(CACHE, "funding", f"{s}-11.zip")) for s in es]
        lav += [percorso("premiumIndexKlines", s, g) for s in ss for g in GG if g >= datetime(2026, 12, 17, tzinfo=U)]
        with ThreadPoolExecutor(24) as p:
            r = list(p.map(lambda x: prendi(*x), lav))
        print("file chiesti", len(lav), "avuti", sum(r))
    elif cmd == "eventi":
        ev, giri, comm = eventi()
        d = json.load(open(os.path.join(NOT, "tendenze_coingecko", "misura.json")))
        o = sorted(giri)
        print("giri", len(o), "salto massimo fra due giri (ore)", max((b - a).total_seconds() / 3600 for a, b in zip(o, o[1:])),
              "dal 11 dic", max((b - a).total_seconds() / 3600 for a, b in zip(o, o[1:]) if b > datetime(2026, 12, 11, tzinfo=U)))
        print("giri con meno di 15 righe", sum(len(v) < 15 for v in giri.values()), "id doppi nello stesso giro", sum(len({r["id"] for r in v}) != len(v) for v in giri.values()))
        print("eventi", len(ev), "abbinati", sum(bool(e["s"]) for e in ev), "ritardo del commit (minuti) max", max((e["vera"] - e["ora"]).total_seconds() / 60 for e in ev))
        mio = {(e["id"], e["vera"].isoformat()): e for e in ev if e["s"]}
        suo = {(c["id"], c["ora_vera"]): c for c in d["casi"]}
        print("abbinati uguali", set(mio) == set(suo), "solo miei", set(mio) - set(suo), "solo suoi", set(suo) - set(mio))
        am = ammessi(ev)
        sa = {k for k, c in suo.items() if c.get("misure")}
        print("ammessi miei", len(am), "suoi", len(sa), "uguali", {(e["id"], e["vera"].isoformat()) for e in am} == sa)
        dv = [abs(e["vol"] / suo[(e["id"], e["vera"].isoformat())]["volume_24h"] - 1) for e in am]
        print("differenza massima del volume", max(dv))
        print("ingresso almeno 1 ora dopo l'ora vera, minimo (minuti)", min((e["ing"] - e["vera"]).total_seconds() / 60 for e in ev))
        for e in ev:
            if e["prima"] and e["s"]:
                print("  gia' vista prima:", e["sigla"], e["ora"].strftime("%m-%d %H:%M"), "ultima volta", e["prima"].strftime("%m-%d %H:%M"), "giorni", round((e["ora"] - e["prima"]).total_seconds() / 86400, 2))
        print("scartati:", "; ".join(f"{e['sigla']} ({e['id']}, {e['rango']}): {e['motivo']}" for e in ev if not e["s"]))
        n = elenco()
        for e in ev:
            if e["s"] and e.get("vol") is None: print("  volume assente", e["sigla"], e["vera"])
    elif cmd == "casi":
        ev, _, _ = eventi();  am = ammessi(ev)
        d = json.load(open(os.path.join(NOT, "tendenze_coingecko", "misura.json")))
        suo = {(c["id"], c["ora_vera"]): c for c in d["casi"]}
        for ore in (24, 72, 168):
            c = rifai(am, ore)
            dl, df = [], []
            net = []
            for e, l, ft, fb, r, rb, iv in c:
                m = suo[(e["id"], e["vera"].isoformat())]["misure"][str(ore)]
                n = l - 0.0014 + ft - fb
                net.append(n);  dl.append(abs(l - m["giù"]["lordo"]));  df.append(n - m["giù"]["netto"])
            g = giorni(c, net)
            print(f"{ore} ore: casi {len(c)}, netto giu' {np.mean(net):+.4%} (suo {d['per_orizzonte_ore'][str(ore)]['giù']['media']:+.4%}), t {tst(net):.2f}, giorni {len(g)}, t giorni {tst([np.mean(v) for v in g.values()]):.2f}, "
                  f"giuste {sum(x[1] > 0 for x in c)}, lordo diverso al massimo {max(dl):.1e}, netto diverso al massimo {max(map(abs, df)):.3%} media {np.mean(df):+.4%}")
            if ore == 72:
                for i in (0, 6, 9, 14, 25, 29):
                    e, l, ft, fb, r, rb, iv = c[i]
                    a = ep(e["ing"]);  m = e["m_markPriceKlines"]
                    print(f"   {e['sigla']} ingresso {e['ing']:%m-%d %H:%M} mark {m[a][0]:.6g} -> {m[a + 72][0]:.6g} = {r:+.3%}; Bitcoin {rb:+.3%}; lordo giu' {l:+.3%}; funding moneta {ft:+.3%} (ogni {iv[0] if iv else '?'} ore), Bitcoin {fb:+.3%}; netto {l - 0.0014 + ft - fb:+.3%}")
    elif cmd == "caso":
        rng = np.random.default_rng(255)
        ev, _, _ = eventi();  am = ammessi(ev);  c = rifai(am, 72)
        spesa = 0.0014
        oss_l = np.array([x[1] for x in c]);  oss = np.array([x[1] - spesa + x[2] - x[3] for x in c])
        nomi = [s for s, x in elenco().items() if x["sigla"].upper() not in ESCL]
        K = {s: serie("klines", s) for s in nomi};  K = {s: k for s, k in K.items() if len(k) > 200}
        btc = serie("klines", "BTCUSDT")
        entrate = {}
        for e in ev:
            if e["s"]: entrate.setdefault(e["s"], []).append(ep(e["ing"]))
        print("monete con le candele", len(K))

        def carat(s, a):
            """volume 24 ore prima dell'evento, salita 24 ore, oscillazione oraria dei 7 giorni prima, rendimento 72 ore verso giu'"""
            k = K[s]
            q = [k.get(h) for h in range(a - 2 - 24, a - 2)]
            if any(x is None for x in q) or a not in k or a + 72 not in k or a - 24 not in k: return None
            v = sum(x[4] for x in q)
            if v < 5e6: return None
            z = [k[h][3] / k[h][0] - 1 for h in range(a - 168, a) if h in k and k[h][0] > 0]
            r = k[a + 72][0] / k[a][0] - 1;  rb = btc[a + 72][0] / btc[a][0] - 1
            return (math.log(v), k[a][0] / k[a - 24][0] - 1, float(np.std(z)), rb - r)
        gr, med, vicini = [], [], []
        for x, l in zip(c, oss_l):
            a = ep(x[0]["ing"]);  s0 = x[0]["s"]
            io = carat(s0, a)
            P = []
            for s in K:
                if s == s0 or any(abs(b - a) < 168 for b in entrate.get(s, [])): continue
                f = carat(s, a)
                if f: P.append(f)
            P = np.array(P);  gr.append(P[:, 3]);  med.append(P[:, 3].mean())
            q = np.array(io[:3]);  sd = P[:, :3].std(0)
            # la salita conta su una scala di logaritmo per non farsi dominare da un solo valore
            dist = (((P[:, :3] - q) / sd) ** 2).sum(1)
            vicini.append(P[np.argsort(dist)[:15], 3])
        med = np.array(med)
        print(f"monete a caso alla stessa ora (volume da 5 milioni): da {min(map(len, gr))} a {max(map(len, gr))}; media verso giu' {med.mean():+.2%} lordo; quota giusta {np.mean([ (g > 0).mean() for g in gr]):.0%}")
        ec = oss_l - med
        gx = giorni(c, ec)
        print(f"osservato lordo {oss_l.mean():+.2%}, di cui comune a tutte le monete {med.mean():+.2%}, IN PIU' {ec.mean():+.2%} (t {tst(ec):.2f}, t giorni {tst([np.mean(v) for v in gx.values()]):.2f}), mediana in piu' {np.median(ec):+.2%}, quota {np.mean(ec > 0):.0%}")
        mv = np.array([v.mean() for v in vicini]);  ev2 = oss_l - mv;  gx = giorni(c, ev2)
        print(f"contro le 15 monete piu' simili (volume, salita 24 ore, oscillazione): loro {mv.mean():+.2%}, IN PIU' {ev2.mean():+.2%} (t {tst(ev2):.2f}, t giorni {tst([np.mean(v) for v in gx.values()]):.2f})")
        # la stessa cosa al netto del funding (il lato venduto delle monete di tendenza lo paga molto)
        PR = {s: serie("premiumIndexKlines", s) for s in K}
        def fu(s, a):
            tot = 0.0
            for h in range(a, a + 72):
                if h % 8 == 0:
                    x = [PR[s][q][3] for q in range(h - 8, h) if q in PR[s]]
                    if len(x) < 6: return None
                    m = sum(x) / len(x);  tot += m + max(-5e-4, min(5e-4, 1e-4 - m))
            return tot
        mn, G2 = [], []
        for x in c:
            a = ep(x[0]["ing"]);  P = []
            for s in K:
                if s == x[0]["s"] or any(abs(b - a) < 168 for b in entrate.get(s, [])): continue
                f = carat(s, a)
                if f:
                    y = fu(s, a)
                    if y is not None: P.append(f[3] - spesa + y - x[3])
            G2.append(np.array(P));  mn.append(np.mean(P))
        mn = np.array(mn);  en = oss - mn;  gx = giorni(c, en)
        print(f"AL NETTO di spese e funding: osservato {oss.mean():+.2%}, monete a caso {mn.mean():+.2%} (da {min(map(len, G2))} a {max(map(len, G2))} monete), IN PIU' {en.mean():+.2%} (t {tst(en):.2f}, t giorni {tst([np.mean(v) for v in gx.values()]):.2f}), mediana {np.median(en):+.2%}")
        Mn = np.stack([rng.choice(g, 20000) for g in G2], 1);  mm = Mn.mean(1);  tc = mm / (Mn.std(1, ddof=1) / math.sqrt(len(c)))
        gg = [x[0]["vera"].date() for x in c];  u = sorted(set(gg));  D = np.stack([Mn[:, [i for i, z in enumerate(gg) if z == w]].mean(1) for w in u], 1)
        tm = np.minimum(tc, D.mean(1) / (D.std(1, ddof=1) / math.sqrt(D.shape[1])))
        print(f"  20.000 estrazioni a caso al netto: media almeno quella vera {np.mean(mm >= oss.mean()):.1%}; la regola del punto 9 direbbe «serve» {np.mean((mm >= .01) & ((Mn > 0).mean(1) >= .55) & (tm >= soglia(len(c)))):.1%}")
        N = 20000
        for nome, G in (("a caso", gr), ("simili", vicini)):
            M = np.stack([rng.choice(g, N) for g in G], 1)
            net = M - spesa
            m = net.mean(1);  tc = m / (net.std(1, ddof=1) / math.sqrt(net.shape[1]))
            gg = [x[0]["vera"].date() for x in c];  u = sorted(set(gg));  D = np.stack([net[:, [i for i, z in enumerate(gg) if z == w]].mean(1) for w in u], 1)
            tg = D.mean(1) / (D.std(1, ddof=1) / math.sqrt(D.shape[1]));  tm = np.minimum(tc, tg)
            q = (M > 0).mean(1)
            regola = (m >= .01) & (q >= .55) & (tm >= soglia(len(c)))
            print(f"  20.000 estrazioni {nome}: media almeno quella vera {np.mean(M.mean(1) >= oss_l.mean()):.2%}; t minimo almeno quello vero {np.mean(tm >= 2.75):.2%}; la regola del punto 9 direbbe «serve» (giu') {regola.mean():.2%}; media delle medie {M.mean():+.2%}, 95 per cento {np.quantile(M.mean(1), .95):+.2%}")
        # blocchi di giorni: media con giorni vicini legati (finestre di 72 ore)
        for et, val in (("netto", oss), ("in piu' delle altre", ec)):
            n = len(val);  a = np.array([ep(x[0]["ing"]) for x in c]);  d = val - val.mean()
            W = np.clip(1 - np.abs(a[:, None] - a[None, :]) / 72, 0, None)
            se = math.sqrt((W * np.outer(d, d)).sum()) / n
            g = giorni(c, val);  u = sorted(g);  dm = np.array([np.sum(g[x]) for x in u]);  dn = np.array([len(g[x]) for x in u])
            bs = []
            for _ in range(N):
                i = np.concatenate([(np.arange(3) + rng.integers(0, len(u))) % len(u) for _ in range(3)])
                bs.append(dm[i].sum() / dn[i].sum())
            bs = np.array(bs)
            b3 = [np.concatenate([g[x] for x in u[i:i + 3]]).mean() for i in (0, 3, 6)]
            print(f"{et}: media {val.mean():+.2%}, t con le finestre sovrapposte {val.mean() / se:.2f}; blocchi di 3 giorni: media sotto zero {np.mean(bs <= 0):.2%}, 5-95 per cento {np.quantile(bs, .05):+.2%} {np.quantile(bs, .95):+.2%}; i tre blocchi {', '.join(f'{x:+.2%}' for x in b3)} (t {tst(b3):.2f} con 2 gradi)")
        # stesse monete, ore spostate a caso nello stesso periodo
        amm = [x[0]["s"] for x in c]
        lo, hi = min(ep(x[0]["ing"]) for x in c), max(ep(x[0]["ing"]) for x in c)
        ris = []
        for s in amm:
            v = [btc[a + 72][0] / btc[a][0] - K[s][a + 72][0] / K[s][a][0] for a in range(lo - 72, hi + 1) if a in K[s] and a + 72 in K[s]]
            ris.append(v)
        M = np.stack([rng.choice(v, N) for v in ris], 1).mean(1)
        print(f"stesse monete, ora d'ingresso a caso fra {lo - 72} e {hi}: media {M.mean():+.2%}, almeno quella vera {np.mean(M >= oss_l.mean()):.2%}")
        g = giorni(c, list(zip(oss, med, ec)))
        for x in sorted(g): print("  ", x, len(g[x]), "netto %+.2f%%  comune %+.2f%%  in piu' %+.2f%%" % tuple(100 * np.mean(g[x], 0)))
    elif cmd == "soglia":
        # quanto spesso il punto 9 dice «serve» con monete A CASO (nessuna informazione): 2021-2024, pannello di sviluppo in <cache>/../pan.npz
        rng = np.random.default_rng(255)
        z = np.load(os.path.join(CACHE, "..", "pan.npz"));  O, V, F = z["open"], z["quote_volume"], np.nan_to_num(z["funding"])
        sim = [str(x) for x in z["simboli"]];  jb = sim.index("BTCUSDT");  via = [sim.index("ETHUSDT"), jb]
        T0 = 18628 - int(z["t0"]);  T = O.shape[0]
        R = np.full(O.shape, np.nan);  R[:-3] = O[3:] / O[:-3] - 1
        cF = np.cumsum(np.vstack([np.zeros((1, O.shape[1])), F]), 0);  FF = np.full(O.shape, np.nan);  FF[:-3] = cF[3:-1] - cF[:-4]
        ok = np.zeros(O.shape, bool);  ok[1:] = (V[:-1] >= 5e6) & np.isfinite(R[1:]) & np.isfinite(O[1:]);  ok[:, via] = False
        lor = R[:, [jb]] - R;  net = lor + FF - FF[:, [jb]]
        print("media di tutte le monete da 5 milioni, vendute contro Bitcoin per 72 ore, 2021-2024: %+.2f%% lordo" % (100 * np.mean([lor[t][ok[t]].mean() for t in range(T0, T - 3) if ok[t].any()])))

        def dice(vals, lordi, gio, verso, casi_min=30, pari=False):
            n = len(vals)
            m = vals.mean()
            if n < casi_min or m < .01 or (lordi > 0).mean() < .55: return False
            u, inv = np.unique(gio, return_inverse=True);  dm = np.bincount(inv, vals) / np.bincount(inv)
            return min(tst(vals), tst(dm)) >= soglia(n)
        for et, scarto in (("come le regole (contro Bitcoin)", False), ("contro la media delle altre monete ammesse", True)):
            esiti = {k: [] for k in ("una volta, a 34 casi", "ogni lunedi' da 30 a 150 casi", "ogni giorno da 30 a 150 casi")}
            chi = {"su": 0, "giu'": 0}
            for t0 in range(T0, T - 60, 5):
                for rip in range(4):
                    v, l, gg = [], [], []
                    for t in range(t0, min(T - 3, t0 + 60)):
                        J = np.flatnonzero(ok[t])
                        if len(J) < 20: continue
                        k = max(1, rng.poisson(3.8))
                        c = rng.choice(J, min(k, len(J)), replace=False)
                        b = (lor[t][J].mean(), net[t][J].mean()) if scarto else (0.0, 0.0)
                        l += list(lor[t][c] - b[0]);  v += list(net[t][c] - b[1]);  gg += [t] * len(c)
                    v, l, gg = map(np.array, (v, l, gg))
                    if len(v) < 60: continue
                    hit = {}
                    for freq in (1, 7):
                        h = False
                        for t in range(t0 + 3, t0 + 60, freq):
                            q = gg <= t - 3;  n = q.sum()
                            if n < 30: continue
                            for ver, sg in (("su", -1), ("giu'", 1)):
                                if dice(sg * v[q] - 0.0014, sg * l[q], gg[q], ver):
                                    h = True
                                    if freq == 7 and not hit.get("c"): chi[ver] += 1;  hit["c"] = True
                            if h or n >= 150: break
                        hit[freq] = h
                    q = np.arange(len(v)) < 34
                    esiti["una volta, a 34 casi"].append(any(dice(sg * v[q] - 0.0014, sg * l[q], gg[q], "") for sg in (-1, 1)))
                    esiti["ogni lunedi' da 30 a 150 casi"].append(hit[7]);  esiti["ogni giorno da 30 a 150 casi"].append(hit[1])
            print(et + ":", "; ".join(f"{k} {np.mean(x):.1%}" for k, x in esiti.items()), "corse", len(esiti["una volta, a 34 casi"]), "versi (ogni lunedi')", chi)
    elif cmd == "tenuta":
        ev, _, _ = eventi();  am = ammessi(ev);  c = rifai(am, 72)
        def riga(et, c, val):
            g = giorni(c, val);  n = len(val)
            print(f"{et}: casi {n}, media {np.mean(val):+.2%}, mediana {np.median(val):+.2%}, giuste {np.mean([x[1] > 0 for x in c]):.0%}, t {tst(val):.2f}, t giorni {tst([np.mean(v) for v in g.values()]):.2f}, soglia {soglia(n):.2f}")
        f = lambda c, sp=0.0014: np.array([x[1] - sp + x[2] - x[3] for x in c])
        v = f(c);  o = np.argsort(-v)
        riga("base", c, v)
        for k in (1, 3, 5): riga(f"senza i {k} migliori ({', '.join(c[i][0]['sigla'] for i in o[:k])})", [c[i] for i in o[k:]], v[o[k:]])
        riga(f"senza i 3 peggiori ({', '.join(c[i][0]['sigla'] for i in o[-3:])})", [c[i] for i in o[:-3]], v[o[:-3]])
        me = [i for i, x in enumerate(c) if x[0]["vera"] < datetime(2026, 12, 22, 12, tzinfo=U)]
        riga("prima meta' (fino al 22 dicembre)", [c[i] for i in me], v[me]);  al = [i for i in range(len(c)) if i not in me];  riga("seconda meta'", [c[i] for i in al], v[al])
        for sp in (0.003, 0.005, 0.01): riga(f"spese {sp:.1%}", c, f(c, sp))
        # spese secondo il volume: 0,14% sopra 100 milioni, 0,3% fra 20 e 100, 0,6% sotto 20
        riga("spese 0,14 / 0,3 / 0,6 per volume", c, np.array([x[1] + x[2] - x[3] - (0.0014 if x[0]["vol"] > 1e8 else 0.003 if x[0]["vol"] > 2e7 else 0.006) for x in c]))
        for r in (-1, 1, 2, 4, 8, 12, 24):
            q = rifai(am, 72, r);  riga(f"ingresso {r:+d} ore", q, f(q))
        for h in (12, 24, 36, 48, 60, 65, 79, 84, 86, 96, 120, 168):
            q = rifai(am, h);  riga(f"uscita a {h} ore", q, f(q))
        for m in (0, 1e6, 2e6, 4e6, 4.5e6, 5.5e6, 6e6, 1e7, 2e7, 5e7):
            a2 = ammessi(ev, m);  q = rifai(a2, 72);  riga(f"volume da {m / 1e6:g} milioni", q, f(q))
        a2 = [e for e in ammessi(ev, 0) if e["vol"] < 5e6];  q = rifai(a2, 72);  riga("SOLO gli scartati per il volume", q, f(q))
        q = rifai(am, 72, 0, "klines");  riga("prezzo degli scambi al posto del mark", q, f(q))
        solo = np.array([-x[4] - 0.0014 + x[2] for x in c]);  print(f"solo la gamba venduta (senza Bitcoin): media {solo.mean():+.2%}, t {tst(solo):.2f}, giuste {np.mean([x[4] < 0 for x in c]):.0%}; Bitcoin nella finestra {np.mean([x[5] for x in c]):+.2%}")
        print("funding pagato in media dal lato venduto %+.2f%%, i peggiori: %s" % (100 * np.mean([x[2] - x[3] for x in c]), ", ".join(f"{x[0]['sigla']} {x[2]:+.2%}" for x in sorted(c, key=lambda z: z[2])[:5])))
        peg = []
        for x in c:
            k = x[0]["k"];  a = ep(x[0]["ing"]);  peg.append((max(k[h][1] for h in range(a, a + 72)) / k[a][0] - 1, x[0]["sigla"]))
        peg.sort(reverse=True);  print("salita massima contro il venduto nelle 72 ore:", ", ".join(f"{s} {p:+.0%}" for p, s in peg[:8]), "| oltre +20%:", sum(p > .2 for p, _ in peg), "oltre +33%:", sum(p > .333 for p, _ in peg), "su", len(peg))
        ap = [];  a = np.array([ep(x[0]["ing"]) for x in c]);  print("posizioni aperte insieme al massimo", max(((a <= h) & (a + 72 > h)).sum() for h in range(a.min(), a.max() + 72)), "; finestre di 72 ore senza sovrapposizione nel periodo", round((a.max() + 72 - a.min()) / 72, 1))
        tutti = [e for e in ev if e["s"] and e.get("vol") is not None and e["vol"] < 5e6];  print("scartati per volume:", ", ".join(f"{e['sigla']} {e['vol'] / 1e6:.1f}" for e in tutti))
        print("premio con ore mancanti:", MANCA)
    elif cmd == "anteprima":      # casi finiti o in corso senza il file di Binance: prezzi di un'altra borsa, solo informazione
        ev,_,_=eventi(); am=ammessi(ev)
        def gate(s):
            u=f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract={s[:-4]}_USDT&interval=1h&from={ep(datetime(2026,12,26,tzinfo=U))*3600}&to={ep(datetime.now(U))*3600}"
            return {int(x['t'])//3600:float(x['o']) for x in json.loads(urllib.request.urlopen(u,timeout=30).read())}
        b=gate('BTCUSDT'); ora=max(b)
        fatti=[]
        for e in am:
            a=ep(e['ing'])
            if a+72 <= ep(datetime(2026,12,29,23,tzinfo=U)): continue
            try: g=gate(e['s'])
            except Exception as x: print(e['s'],x); continue
            k=e['k']
            if a in k and a in g: ctr=g[a]/k[a][0]-1
            else: ctr=float('nan')
            f=min(a+72,ora)
            l=(b[f]/b[a]-1)-(g[f]/g[a]-1)
            print(e['sigla'],e['ing'].strftime('%m-%d %H:%M'),'ore passate',f-a,'verso giù lordo %+.2f%%'%(100*l),'scarto da Binance all ingresso %+.2f%%'%(100*ctr))
            fatti.append((e['sigla'],e['vera'].date(),f-a,l-0.0014))
        c=rifai(am,72); base=[(x[0]['vera'].date(),x[1]-.0014+x[2]-x[3]) for x in c]
        for nome,F in (('solo le 72 ore finite',[z for z in fatti if z[2]>=72]),('tutti, a oggi',fatti)):
            v=base+[(z[1],z[3]) for z in F]; g={}
            for d,x in v: g.setdefault(d,[]).append(x)
            q=[x for _,x in v]; print(nome,len(v),'media %+.2f%%'%(100*np.mean(q)),'t %.2f'%tst(q),'t giorni %.2f'%tst([np.mean(z) for z in g.values()]),'soglia %.2f'%soglia(len(v)))
    elif cmd == "magma":          # il caso MAGMA su tre borse, ora per ora
        k=serie('klines','MAGMAUSDT'); m=serie('markPriceKlines','MAGMAUSDT'); a=ep(datetime(2026,12,27,8,tzinfo=U))
        def j(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research/1.0'}),timeout=30).read())
        bg={}
        for q in range(3):
            fine=(a+100-q*60)*3600*1000
            for r in j(f"https://api.bitget.com/api/v2/mix/market/candles?symbol=MAGMAUSDT&productType=usdt-futures&granularity=1H&limit=100&endTime={fine}")['data']: bg[int(r[0])//3600000]=(float(r[1]),float(r[2]),float(r[6]))
        gt={int(x['t'])//3600:(float(x['o']),float(x['h']),float(x['sum'])) for x in j(f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract=MAGMA_USDT&interval=1h&from={(a-5)*3600}&to={(a+95)*3600}")}
        print('ora  Binance mark/candela  Bitget  Gate')
        for h in [0,6,12,18,24,30,36,42,48,54,60,63,66,70,72,76,80,84,88,92]:
            f=lambda d: d.get(a+h,('-',))[0]
            print(h, f(m), f(k), f(bg), f(gt))
        print('massimo Binance fino al 29:', max(v[1] for h,v in k.items() if h>=a), 'volume 24h ultime', sum(v[4] for h,v in sorted(k.items())[-24:])/1e6,'mln')
        print('massimo Bitget nelle 72 ore', max(v[1] for h,v in bg.items() if a<=h<a+72), 'Gate', max(v[1] for h,v in gt.items() if a<=h<a+72))
        p=serie('premiumIndexKlines','MAGMAUSDT'); print('ultimo premio', max(p) - a, p[max(p)], 'intervallo novembre', intervallo('MAGMAUSDT'))
        print('funding Binance stimato fino al 29:', funding('MAGMAUSDT',a,max(p)//4*4+1,4))
    elif cmd == "stop":           # uno stop a posteriori (informazione) e quante volte una moneta sale di molto in 3 giorni
        ev,_,_=eventi(); am=ammessi(ev); c=rifai(am,72); btc=serie('klines','BTCUSDT')
        def gate(s,a):
            u=f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract={s[:-4]}_USDT&interval=1h&from={a*3600}&to={(a+73)*3600}"
            return {int(x['t'])//3600:(float(x['o']),float(x['h'])) for x in json.loads(urllib.request.urlopen(u,timeout=30).read())}
        casi=[(x[0],ep(x[0]['ing']),x[0]['k'],btc,x[2]-x[3]) for x in c]
        for e in am:
            if e['sigla'] in('MAGMA','PIEVERSE','DOT','ICP') and e['vera']>datetime(2026,12,27,tzinfo=U):
                a=ep(e['ing']); casi.append((e,a,gate(e['s'],a),gate('BTCUSDT',a),0.0))
        for liv in (None,1.0,.5,.3,.2):
            v=[]; n=0
            for e,a,k,b,f in casi:
                u=a+72; p=k[u][0]/k[a][0]-1
                if liv:
                    for h in range(a,a+72):
                        if k[h][1]/k[a][0]-1>=liv: p=max(liv,k[h][0]/k[a][0]-1)*1.02; u=h+1; n+=1; break
                v.append(b[u][0]/b[a][0]-1-p-.0014+f)
            g={}
            for x,y in zip(casi,v): g.setdefault(x[0]['vera'].date(),[]).append(y)
            for et,m in (('34',34),('38 con MAGMA PIEVERSE DOT ICP',38)):
                g={}
                for x,y in list(zip(casi,v))[:m]: g.setdefault(x[0]['vera'].date(),[]).append(y)
                print('stop',liv,'casi',et,'media %+.2f%% t %.2f t giorni %.2f'%(100*np.mean(v[:m]),tst(v[:m]),tst([np.mean(z) for z in g.values()])),'giuste',sum(q>0 for q in v[:m]),'scattati',n, 'soglia %.2f'%soglia(m))
        z=np.load(os.path.join(CACHE,'..','pan.npz')); O,V=z['open'],z['quote_volume']; T0=18628-int(z['t0'])
        R=np.full(O.shape,np.nan); R[:-3]=O[3:]/O[:-3]-1; ok=np.zeros(O.shape,bool); ok[1:]=(V[:-1]>=5e6)&np.isfinite(R[1:]); ok[:T0]=False
        x=R[ok]; 
        for s in (.5,1,2,5,10): print('2021-2024: salite in 3 giorni oltre +%d%%: una ogni %s casi (%d)'%(100*s, int(len(x)/max(1,(x>s).sum())),(x>s).sum()))
    elif cmd == "commit":         # tendenze.csv solo in coda, ora vera, fogli solo in aggiunta
        P='research/notizie/archivio/tendenze.csv'
        g=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True).stdout
        log=[l.split() for l in g('log','--format=%H %cI','--',P).splitlines()][::-1]
        cm=[(datetime.fromisoformat(d).astimezone(U),h) for h,d in log]
        ev,_,_=eventi()
        ora_testo=open(P).read()
        usa=[c for c in cm if c[0]>=datetime(2026,12,10,tzinfo=U)]
        prec=None; ok=0
        for d,h in usa:
            t=g('show',f'{h}:{P}')
            if not ora_testo.startswith(t): print('NON in coda',h,d)
            else: ok+=1
        print('versioni dal 10 dic che sono l inizio esatto del file di oggi:',ok,'su',len(usa))
        buone=0
        for e in ev:
            i=next(k for k,(d,h) in enumerate(usa) if d==e['vera'])
            riga=f"{e['ora']:%Y-%m-%d %H:%M},{e['pos']},{e['id']},"
            if riga in g('show',f'{usa[i][1]}:{P}') and riga not in g('show',f'{usa[i-1][1]}:{P}'): buone+=1
            else: print('riga non portata da quel commit',e['sigla'],e['vera'])
        print('eventi portati proprio dal commit dell ora vera:',buone,'su',len(ev))
        # fogli solo in aggiunta
        for l in g('log','--numstat','--format=%h %ci','--','research/notizie/tendenze_coingecko').splitlines():
            q=l.split('\t')
            if len(q)==3 and '2026-' in q[2].split('/')[-1] and q[1]!='0': print('righe tolte in un foglio:',l)
    elif cmd == "esclusi":        # le prime entrate scartate dalla lettura che un perpetuo ce l'hanno
        ev,_,_=eventi(); btc=serie('klines','BTCUSDT')
        tr=[]
        for e in ev:
            if e['s']: continue
            for s in (e['sigla']+'USDT','1000'+e['sigla']+'USDT'):
                lav=[percorso('klines',s,g) for g in GG if e['vera']-timedelta(days=2)<=g<=e['vera']+timedelta(days=4)]
                r=[prendi(*x) for x in lav]
                if any(r):
                    k=serie('klines',s); v=volume(k,e['vera']); a=ep(e['ing'])
                    l=None if not(a in k and a+72 in k) else (btc[a+72][0]/btc[a][0]-k[a+72][0]/k[a][0])
                    print(e['sigla'],e['id'],e['motivo'],e['vera'].strftime('%m-%d'),s,'volume',None if v is None else round(v/1e6,1),'giù lordo',None if l is None else f'{l:+.2%}')
        for s in ('RAYUSDT','PNUTUSDT','BTTUSDT'):
            k=serie('klines',s); print(s,len(k),sum(x[4] for x in k.values())/1e6)
    elif cmd == "calibra":
        d=json.load(open(RAD+'/research/notizie/tendenze_coingecko/misura.json'))
        ss=sorted({c['simbolo'] for c in d['casi'] if c.get('misure')}|{'BTCUSDT'})
        tot=[]
        for s in ss:
            f=os.path.join(CACHE,'funding',f'{s}-11.zip')
            if not prendi(f"{B}/monthly/fundingRate/{s}/{s}-fundingRate-2026-11.zip",f): print(s,'senza funding di novembre'); continue
            p=os.path.join(CACHE,'premioM',f'{s}.zip')
            if not prendi(f"{B}/monthly/premiumIndexKlines/{s}/1h/{s}-1h-2026-11.zip",p): print(s,'senza premio'); continue
            pr={int(r[0])//3600000:float(r[4]) for r in righe(p)}
            v=[(round(int(r[0])/3600000),int(r[1]),float(r[-1])) for r in righe(f)]
            x=[]
            for h,iv,t in v:
                q=[pr.get(k) for k in range(h-iv,h)]
                if None in q: continue
                m=sum(q)/iv
                a=m+max(-5e-4,min(5e-4,1e-4*iv/8-m))        # senza dividere
                b=(m+max(-5e-4,min(5e-4,1e-4-m)))/(8/iv)       # diviso per 8/N
                x.append((t,a,b))
            x=np.array(x)
            # stima della prova: 8 ore
            x8=[]
            hh=sorted({h//8 for h in pr})
            for k in hh:
                q=[pr.get(z) for z in range(k*8,k*8+8)]
                if None in q: continue
                m=sum(q)/8; x8.append(m+max(-5e-4,min(5e-4,1e-4-m)))
            tot.append((s,sorted({z[1] for z in v}),x[:,0].sum()*100,x[:,1].sum()*100,x[:,2].sum()*100,sum(x8)*100))
        for t in sorted(tot,key=lambda z:-abs(z[2]))[:16]: print(t[0],t[1],*['%.2f'%q for q in t[2:]])
        a=np.array([t[2:] for t in tot]); print('n',len(a),'errore medio assoluto sul mese: senza dividere %.2f, diviso %.2f, 8 ore della prova %.2f'%tuple(np.abs(a[:,1:]-a[:,:1]).mean(0)))
        print('somma vera media %.3f, prova %.3f'%(a[:,0].mean(),a[:,3].mean()))
        from collections import Counter; print(Counter(str(t[1]) for t in tot))
    elif cmd == "ore":            # monete E ore a caso negli stessi giorni, stesso filtro; concentrazione; Bitcoin su o giu'
        rng = np.random.default_rng(255)
        ev, _, _ = eventi();  am = ammessi(ev);  c = rifai(am, 72);  oss = np.array([x[1] for x in c]);  net = np.array([x[1] - .0014 + x[2] - x[3] for x in c])
        K = {s: serie("klines", s) for s, x in elenco().items() if x["sigla"].upper() not in ESCL};  btc = serie("klines", "BTCUSDT")
        pg = []
        for x in c:
            g0 = ep(x[0]["vera"].replace(hour=0, minute=0, second=0, microsecond=0));  P = []
            for h in range(24):
                a = g0 + h + 2
                if a + 72 not in btc: continue
                for s, k in K.items():
                    if a in k and a + 72 in k and a - 26 in k and sum(k[q][4] for q in range(a - 26, a - 2) if q in k) >= 5e6:
                        P.append(btc[a + 72][0] / btc[a][0] - k[a + 72][0] / k[a][0])
            pg.append(np.array(P))
        M = np.stack([rng.choice(q, 20000) for q in pg], 1).mean(1)
        print(f"monete e ore a caso negli stessi giorni: media {M.mean():+.2%} lordo, almeno quella vera ({oss.mean():+.2%}) {np.mean(M >= oss.mean()):.1%}")
        o = np.sort(net)[::-1];  print("quota del guadagno dei 3 e dei 5 casi migliori: %.0f%% %.0f%%; dei 3 giorni migliori %.0f%%" % (100 * o[:3].sum() / o.sum(), 100 * o[:5].sum() / o.sum(), 100 * sum(sorted([np.sum(v) for v in giorni(c, net).values()])[-3:]) / o.sum()))
        rb = np.array([x[5] for x in c]);  print("Bitcoin in salita nella finestra: casi %d media %+.2f%%; in discesa: casi %d media %+.2f%%" % ((rb > 0).sum(), 100 * net[rb > 0].mean(), (rb <= 0).sum(), 100 * net[rb <= 0].mean()))
        a = [btc[ep(DAL) + 24 * k][0] for k in range(12)];  print("Bitcoin all'apertura dei giorni dal 18 al 29 dicembre:", " ".join(f"{v:.0f}" for v in a))
