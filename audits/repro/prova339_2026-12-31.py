"""Audit del PROGRAMMA della prova 339 (vendere le monete di tendenza contro le altre), 31 dicembre 2026, prima dell'apertura del primo gruppo.

Uso, dalla radice del repo:  python3 audits/repro/prova339_2026-12-31.py <comando> --cache <cartella>
  nomi      primo gruppo SOLO nomi, ore e volumi (colonna 7), riscritto da zero: eventi, ammessi, esclusi e perche', panieri, buchi della raccolta
  presenza  i file dei prezzi del primo gruppo: solo se esistono (HEAD), e le ore a volume zero;  vecchi  monete tolte che mancano dai tipi
  finto     archivio di Binance inventato (stop, salto oltre lo stop, moneta tolta, buco, file mancante): `apri` e `avanti` dall'inizio alla fine
            contro un motore scritto da zero; nessun prezzo vero
  correzione  la correzione proposta per le monete tolte, provata sull'archivio inventato
  calibra   quanto si muovono le monete di tendenza rispetto alle altre, solo casi gia' visti
  funding   stima dal premio contro il funding vero, solo casi gia' visti (dopo `visti`)
  visti     `apri` e `avanti` dall'inizio alla fine sui casi gia' visti della 255 (18-27 dicembre), cartelle dirottate, giudizio rifatto da zero
  registro  il funding dal registro pubblico contro il file mensile, ottobre 2026
  ricontrollo, tolte_nel_gruppo  il programma corretto (254e4611) contro la correzione dell'auditor sulla versione vecchia; `finto`, `correzione` erano per e008870f
  dopo_tolta  cosa pubblica Binance dopo la cancellazione (cinque monete di ottobre);  ore  prepara <cache>/ore.npz per `forza`
  forza     quante volte il giudizio direbbe «passa» a vantaggio nullo e a +1,9 punti (candele 2021-2024, stesse ore e stessi giorni dei 148 casi)
Non apre mai il primo gruppo, non crea APERTURA.json, non scrive fuori da <cache> e audits/repro/."""
import csv, json, re, sys, zipfile
from bisect import bisect_left
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import numpy as np

RAD = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAD))
U = timezone.utc
H = timedelta(hours=1)
CACHE = Path(sys.argv[sys.argv.index("--cache") + 1])
CACHE.mkdir(parents=True, exist_ok=True)
NOT = RAD / "research" / "notizie"
KL = RAD / "research" / "data" / "notizie_tendenze" / "klines"
ESCL = {"BTC", "ETH", "USDT", "USDC", "USDE", "FDUSD", "DAI", "TUSD", "USDD", "USD1", "PYUSD", "BUSD", "USDS", "FRAX", "USDG", "RLUSD", "USDP",
        "GUSD", "WBTC", "WETH", "STETH", "WSTETH", "WEETH", "CBBTC", "CBETH", "RETH", "WBETH", "WBNB", "BETH", "TBTC"}


def commit():
    import subprocess
    f = CACHE / "commit.json"
    if not f.exists():
        o = subprocess.run(["gh", "api", "--paginate", "repos/alessiobaljak/agentic_trading_system/commits?path=research/notizie/archivio/tendenze.csv&per_page=100",
                            "--jq", ".[]|.commit.committer.date"], capture_output=True, text=True, check=True).stdout.split()
        f.write_text(json.dumps(sorted(o)))
    return sorted(datetime.fromisoformat(x.replace("Z", "+00:00")) for x in json.loads(f.read_text()))


def eventi(da, a):
    giri = {}
    with open(NOT / "archivio" / "tendenze.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            giri.setdefault(datetime.strptime(r["ora"], "%Y-%m-%d %H:%M").replace(tzinfo=U), []).append(r)
    comm, ultimo, ev = commit(), {}, []
    elenchi = {m: json.loads((NOT / f"nomi_{m}.json").read_text())["elenco"] for m in ("2026-10", "2026-11", "2026-12")}
    for ora in sorted(giri):
        for r in giri[ora]:
            i = r["id"]
            if i not in ultimo or ora - ultimo[i] > timedelta(days=7):
                k = bisect_left(comm, ora)
                vera = max(ora, comm[k]) if k < len(comm) else None
                if vera and da <= vera < a:
                    nomi = elenchi[f"{vera:%Y-%m}"]
                    sig, rg = r["sigla"].strip().upper(), r["rango_capitalizzazione"].strip()
                    c = [s for s, x in nomi.items() if x["sigla"].upper() == sig]
                    mot = ""
                    if sig in ESCL or any(p in i for p in ("wrapped", "bridged", "staked-ether", "usd-coin", "stablecoin")): mot = "esclusa"
                    elif not rg.isdigit(): mot = "senza rango"
                    elif int(rg) > 1000: mot = "rango oltre 1000"
                    elif not c: mot = "senza perpetuo"
                    elif len(c) > 1: mot = "ambigua"
                    elif nomi[c[0]]["nome"].lower().split()[0].split("(")[0] != r["nome"].lower().split()[0].split("(")[0]: mot = "nome diverso"
                    ev.append(dict(ora=ora, vera=vera, id=i, sigla=sig, pos=int(r["posizione"]), s=None if mot else c[0], motivo=mot,
                                   rango=int(rg) if rg.isdigit() else None))
        for r in giri[ora]:
            ultimo[r["id"]] = ora
    for e in ev:
        e["ing"] = e["vera"].replace(minute=0, second=0, microsecond=0) + 2 * H
    return ev, giri


def volumi(s):
    """{ora dall'epoca: volume in USDT}: solo le colonne 0 e 7."""
    out = {}
    for p in sorted((KL / s).glob("*.zip")) if (KL / s).exists() else []:
        with zipfile.ZipFile(p) as z:
            for riga in z.read(z.namelist()[0]).decode("utf-8-sig").splitlines():
                r = riga.split(",")
                if r[0].isdigit():
                    t = int(r[0]); t = t // 1000 if t > 10 ** 14 else t
                    out[t // 3_600_000] = float(r[7])
    return out


def nomi():
    ev, giri = eventi(datetime(2026, 11, 7, 16, 23, tzinfo=U), datetime(2026, 12, 18, tzinfo=U))
    o = sorted(giri)
    salti = [(b - a, a) for a, b in zip(o, o[1:]) if b - a > timedelta(hours=8)]
    print("giri", len(o), "primo", o[0], "salti oltre 8 ore:", [(f"{a:%m-%d %H:%M}", round(d.total_seconds() / 3600, 1)) for d, a in salti])
    print("eventi", len(ev), "abbinati", sum(bool(e["s"]) for e in ev), Counter(e["motivo"] for e in ev))
    d = json.loads((RAD / "research/programma7/risultati_trecentotrentanovesima/cancello.json").read_text())
    suoi = {(c["simbolo"], c["ora_vera"]): c for c in d["casi"]}
    tipi = json.loads((RAD / "research/programma6/tipi_contratto.json").read_text())["simboli"]
    VOL = {}
    def v24(s, vera):
        if s not in VOL: VOL[s] = volumi(s)
        f = int(vera.timestamp()) // 3600
        x = [VOL[s].get(h) for h in range(f - 24, f)]
        return (None if any(y is None for y in x) else sum(x)), sum(y is not None for y in x)
    miei, fuori = {}, []
    for e in ev:
        if not e["s"]: continue
        e["vol"], ore = v24(e["s"], e["vera"])
        if e["vol"] is not None and e["vol"] >= 5e6: miei[(e["s"], str(e["vera"]))] = e
        else: fuori.append((e["s"], f"{e['vera']:%m-%d %H:%M}", None if e["vol"] is None else round(e["vol"] / 1e6, 2), ore))
    print("ammessi miei", len(miei), "suoi", len(suoi), "uguali", set(miei) == set(suoi), "solo miei", set(miei) - set(suoi), "solo suoi", set(suoi) - set(miei))
    com = set(miei) & set(suoi)
    print("differenza massima del volume", max(abs(miei[k]["vol"] / suoi[k]["volume_24h"] - 1) for k in com), "ingressi uguali",
          all(str(miei[k]["ing"]) == suoi[k]["ingresso"] for k in com))
    print("esclusi con il volume non calcolabile:", [x for x in fuori if x[2] is None])
    print("esclusi sotto 5 milioni:", [x for x in fuori if x[2] is not None])
    print("ammessi per giorno", dict(sorted(Counter(f"{e['vera']:%m-%d}" for e in miei.values()).items())))
    print("abbinati ambigui o con nome diverso", [(e["sigla"], e["id"], e["motivo"]) for e in ev if e["motivo"] in ("ambigua", "nome diverso", "senza rango")])
    def moneta(t):
        so = t.get("underlyingSubType") or []
        return t.get("contractType") == "PERPETUAL" and "TradFi" not in so and (t.get("underlyingType", "COIN") == "COIN" or (t.get("underlyingType") == "PREMARKET" and "Pre-IPO" not in so))
    uni = sorted(s for s, t in tipi.items() if s.endswith("USDT") and "_" not in s and moneta(t))
    fp = (ESCL - {"BTC", "ETH"}) | {"PAXG", "XAUT"}
    diff, casi = [], []
    for k, e in sorted(miei.items(), key=lambda x: x[1]["vera"]):
        nl = json.loads((NOT / f"nomi_{e['vera']:%Y-%m}.json").read_text())["elenco"] if False else None
        lista = {r["sigla"].strip().upper() for g, rr in giri.items() if e["ora"] - timedelta(days=7) <= g <= e["ora"] for r in rr}
        el = ELENCO[f"{e['vera']:%Y-%m}"]
        p = []
        for s in uni:
            v, _ = v24(s, e["vera"])
            nudo = re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", s[:-4])
            sg = {nudo, el[s]["sigla"].upper()} if s in el else {nudo}
            if v is not None and v >= 5e6 and not sg & lista and not sg & fp: p.append(s)
        diff.append(len(p) - suoi[k]["paniere_monete"] if k in suoi else None)
        casi.append(dict(s=e["s"], vera=e["vera"].isoformat(), ing=e["ing"].isoformat(), n=len(p), paniere=p))
    print("paniere: differenza con il suo numero di monete", Counter(diff), "minimo", min(c["n"] for c in casi), "mediana", np.median([c["n"] for c in casi]))
    print("sempre nel paniere, le prime:", Counter(s for c in casi for s in c["paniere"]).most_common(8))
    (CACHE / "gruppo_nomi.json").write_text(json.dumps(casi))


ELENCO = {m: json.loads((NOT / f"nomi_{m}.json").read_text())["elenco"] for m in ("2026-10", "2026-11", "2026-12")}


# ------------------------------------------------------------------ archivio inventato
class Finto:
    """Un Binance inventato: prezzi mark, volumi, funding e premio per 60 monete finte + BTC ed ETH; serve i file con gli stessi nomi dell'archivio."""

    def __init__(self, da, a, seme=1, n=60, fund_ore=8):
        self.r = np.random.default_rng(seme)
        self.da, self.n = da, int((a - da) / H)
        self.s = ["BTCUSDT", "ETHUSDT"] + [f"FX{k:02d}USDT" for k in range(n)]
        self.t0 = int(da.timestamp()) // 3600
        m = self.r.normal(0, .004, self.n)
        self.O, self.Hi, self.C = {}, {}, {}
        for s in self.s:
            sg = .004 if s[:3] in ("BTC", "ETH") else .012
            lp = np.cumsum(np.concatenate([[0], m + self.r.normal(0, sg, self.n)]))
            p = 10 * np.exp(lp)
            self.O[s], self.C[s] = p[:-1].copy(), p[1:].copy()
            self.Hi[s] = np.maximum(self.O[s], self.C[s]) * (1 + abs(self.r.normal(0, .002, self.n)))
        self.V = {s: np.full(self.n, 1e6) for s in self.s}
        self.fine = {s: self.n for s in self.s}                      # ora in cui la moneta e' tolta dal listino
        self.zombi = {}                                              # ora in cui la moneta e' tolta ma l'archivio continua (volume zero, mark e premio vivi)
        self.senza = set()                                           # (genere, simbolo, giorno) mancanti nell'archivio
        self.premio = {s: self.r.normal(.0002, .0004, self.n) for s in self.s}
        self.fund_ore = {s: (4 if k % 3 == 0 else 8) for k, s in enumerate(self.s)}
        self.mesi_funding_mancanti = set()
        self.chiesti = Counter()

    def tasso(self, s, h):
        """funding vero al regolamento dell'ora h (indice)"""
        x = self.premio[s][max(0, h - 8):h]
        m = float(x.mean()) if len(x) else 0.0
        return m + max(-.0005, min(.0005, .0001 - m))

    def zip(self, nome, righe):
        import io
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z: z.writestr(nome + ".csv", "\n".join(righe))
        return b.getvalue()

    muti = frozenset()                                               # monete per cui il registro pubblico del funding non risponde ("*" = tutte)

    def registro(self, url, params=None, **k):
        from types import SimpleNamespace
        s, i, j = params["symbol"], params["startTime"], params["endTime"]; self.chiesti["registro"] += 1
        if "*" in self.muti or s in self.muti: return SimpleNamespace(status_code=451, json=lambda: [])
        n, q = min(self.n, self.fine[s], self.zombi.get(s, self.n)), self.fund_ore[s]
        r = [dict(fundingTime=(self.t0 + h) * 3600000 + 3, fundingRate=repr(self.tasso(s, h) * q / 8)) for h in range(max(0, -(-i // 3600000) - self.t0 - 1), n) if (self.t0 + h) % q == 0]
        return SimpleNamespace(status_code=200, json=lambda: [x for x in r if i <= x["fundingTime"] <= j][:1000])

    def http(self, url):
        if url.endswith(".CHECKSUM"): return None
        m = re.search(r"/um/(daily|monthly)/(\w+)/(\w+)/(?:1h/)?\3-(?:1h|fundingRate)-([\d-]+)\.zip$", url)
        assert m, url
        tipo, genere, s, per = m.groups()
        self.chiesti[genere] += 1
        if s not in self.O: return None
        if tipo == "daily": giorni = [date.fromisoformat(per)]
        else:
            g = date.fromisoformat(per + "-01"); giorni = []
            while f"{g:%Y-%m}" == per: giorni.append(g); g += timedelta(days=1)
        ore = []
        for g in giorni:
            if (genere, s, g) in self.senza: continue
            h0 = int(datetime(g.year, g.month, g.day, tzinfo=U).timestamp()) // 3600 - self.t0
            ore += [h for h in range(h0, h0 + 24) if 0 <= h < min(self.n, self.fine[s])]
        if genere == "fundingRate":
            if per in self.mesi_funding_mancanti: return None
            k = self.fund_ore[s]
            return self.zip("f", ["calc_time,funding_interval_hours,last_funding_rate"] +
                            [f"{(self.t0 + h) * 3600000 + 3},{k},{self.tasso(s, h) * k / 8!r}" for h in ore if (self.t0 + h) % k == 0 and h < self.zombi.get(s, self.n)])
        if not ore: return None
        if genere == "premiumIndexKlines": rr = [f"{(self.t0 + h) * 3600000},0,0,0,{float(self.premio[s][h])!r},0,0,0,0,0,0,0" for h in ore]
        elif genere == "klines": rr = [f"{(self.t0 + h) * 3600000},9,9,9,9,1,0,{float(self.V[s][h]) if h < self.zombi.get(s, self.n) else 0.0!r},0,0,0,0" for h in ore]
        else: rr = [f"{(self.t0 + h) * 3600000},{float(self.O[s][h])!r},{float(self.Hi[s][h])!r},{float(min(self.O[s][h], self.C[s][h]))!r},{float(self.C[s][h])!r},0,0,0,0,0,0,0" for h in ore]
        return self.zip("k", ["open_time,open,high,low,close,volume,close_time,quote_volume,count,a,b,ignore"] + rr)


def modulo(cart, finto=None, vecchia=False):
    """Il programma della prova con uscite, consenso, registro e (se finto) rete e dati dirottati. L'apertura e' un file finto fuori dal repo."""
    import importlib
    T = importlib.import_module("research.programma7.trecentotrentanovesima")
    if vecchia:                                                      # la versione di e008870f, in <cache>/vecchio/vecchia.py (git show)
        import importlib.util as iu
        sp = iu.spec_from_file_location("vecchia339", CACHE / "vecchio" / "vecchia.py"); T = iu.module_from_spec(sp); sp.loader.exec_module(T); T._committato = lambda: True
    from research.programma6.paper import aggiorna
    cart.mkdir(parents=True, exist_ok=True)
    T.RIGHE = []
    T.USCITA, T.CONSENSO = cart / "ris", cart / "consenso_finto"
    T.CONSENSO.write_text("prova dell'auditor")
    T.registra = lambda *a, **k: T.RIGHE.append((a, k)) or json.dumps(a[5], sort_keys=True, ensure_ascii=False)
    if finto is not None:
        T.DATI = T.mis.CARTELLA_DATI = cart / "dati"
        T._http = finto.http
        from types import SimpleNamespace
        T.requests = SimpleNamespace(get=finto.registro, RequestException=OSError); T.time = SimpleNamespace(sleep=lambda x: None, monotonic=lambda: 0.0)
        def niente(url): raise OSError("rete chiusa dall'auditor")
        T.fg._http = niente
        aggiorna.premio_ore = lambda s: __import__("pandas").Series(dtype=float)
        T.universo = lambda: sorted(finto.s)
        T.let.carica_elenco = lambda mese: {s: {"sigla": s[:-4], "nome": s[:-4] + " moneta"} for s in finto.s}
    return T


def giri_finti(T, quando):
    """quando: [(ora scritta, [simboli])]; aggiunge giri vuoti (una moneta senza perpetuo) ogni 4 ore."""
    righe = {}
    for ora, ss in quando:
        righe[ora] = [dict(posizione=k + 1, id=s.lower(), sigla=s[:-4], nome=s[:-4] + " moneta", rango=100 + 250 * k) for k, s in enumerate(ss)]
    g = [{"ora": o, "righe": righe[o]} for o in sorted(righe)]
    T.let.leggi_giri = lambda: g
    T.let._orari_commit_gh = lambda: [(o + timedelta(minutes=3)).isoformat() for o in sorted(righe)]
    return g


def motore(F, s, ing, membri, stop=True, scarto=.01, funding=None):
    """Un caso rifatto sui prezzi inventati, senza guardare i file: (netto, lordo, stop, ore)."""
    a = int(ing.timestamp()) // 3600 - F.t0
    fund = funding or (lambda x, i, j: sum(F.tasso(x, h) * F.fund_ore[x] / 8 for h in range(i, j) if (F.t0 + h) % F.fund_ore[x] == 0 and h < F.fine[x]))
    def px(x, h): return F.O[x][h] if h < F.fine[x] else F.C[x][F.fine[x] - 1]
    p0, u, x, fermo, ff = F.O[s][a], None, a + 72, False, a + 72
    for h in range(a, a + 72):
        if h >= F.fine[s]: u, x, ff = F.C[s][F.fine[s] - 1], h, h; break
        if stop and F.O[s][h] >= 1.25 * p0: u, x, ff, fermo = F.O[s][h] * (1 + scarto), h + 1, h, True; break
        if stop and F.Hi[s][h] >= 1.25 * p0: u, x, ff, fermo = 1.25 * p0 * (1 + scarto), h + 1, h + 1, True; break
    if u is None:
        u = px(s, a + 72)
        if stop and u >= 1.25 * p0: u, fermo = u * (1 + scarto), True
    rb = [px(m, x) / F.O[m][a] - 1 for m in membri]
    lordo = 1 - u / p0 + float(np.mean(rb))
    netto = lordo - .0014 - .0010 + fund(s, a, ff) - float(np.mean([fund(m, a, x) for m in membri]))
    return netto, lordo, fermo, x - a


def finto():
    import contextlib, io, shutil
    if (CACHE / "finto").exists(): shutil.rmtree(CACHE / "finto")
    da = datetime(2026, 7, 1, tzinfo=U)
    def lancia(T, modo):
        b = io.StringIO()
        try:
            with contextlib.redirect_stdout(b): e = T.main([modo])
        except SystemExit as x: e = f"uscita: {x}"
        except Exception as x: e = f"ERRORE {type(x).__name__}: {str(x)[:160]}"
        f = T.USCITA / f"{modo}.json"
        return e, (json.loads(f.read_text()) if f.exists() else None), b.getvalue()

    def mondo(nome, prepara=None, seme=1):
        F = Finto(da, datetime(2026, 12, 30, tzinfo=U), seme)
        T = modulo(CACHE / "finto" / nome, F)
        T.PRIMO_DA, T.PRIMO_A = datetime(2026, 8, 3, tzinfo=U), datetime(2026, 9, 14, tzinfo=U)
        T.AVANTI_DA = datetime(2026, 10, 5, tzinfo=U)
        r = np.random.default_rng(7)
        q, coda = [], [s for s in F.s[2:]]
        for g in range(60):                                          # una o due monete a giro, 1-2 giri al giorno; nessun doppione in 7 giorni
            for ora in ((6, 20), (14, 20)) if g % 2 else ((10, 19),):
                ss = [coda.pop(0) for _ in range(1 + int(r.integers(2)))]
                coda += ss
                q.append((datetime(2026, 8, 3, tzinfo=U) + timedelta(days=g, hours=ora[0], minutes=ora[1]), ss))
        giri = giri_finti(T, q)
        ev = [(s, o + timedelta(minutes=3), (o + timedelta(minutes=3)).replace(minute=0, second=0) + 2 * H) for o, ss in q for s in ss
              if o < datetime(2026, 9, 14, tzinfo=U)]
        if prepara: prepara(F, ev)
        return T, F, ev, giri

    def ix(F, t): return int(t.timestamp()) // 3600 - F.t0

    # 1) tutto presente: stop dentro l'ora, salto oltre lo stop, stop all'ora 0 e alla 72, moneta venduta tolta, moneta del paniere tolta
    def scena(F, ev):
        def alza(k, h, tipo):
            s, _, ing = ev[k]; a = ix(F, ing); p0 = F.O[s][a]
            if tipo == "dentro": F.Hi[s][a + h] = 1.4 * p0; F.O[s][a + h + 1:] *= 1.2; F.C[s][a + h:] *= 1.2; F.Hi[s][a + h + 1:] *= 1.2
            if tipo == "salto":
                f = 1.9 * p0 / F.O[s][a + h]
                F.O[s][a + h:] *= f; F.Hi[s][a + h:] *= f; F.C[s][a + h:] *= f
        alza(3, 20, "dentro"); alza(6, 30, "salto"); alza(9, 0, "dentro"); alza(12, 72, "salto"); alza(15, 71, "dentro")
        F.fine[ev[20][0]] = ix(F, ev[20][2]) + 40                    # la venduta sparisce dopo 40 ore
        usate = {e[0] for e in ev[24:40]}
        x = [s for s in F.s[2:] if s not in usate and s != ev[20][0]][0]
        F.fine[x] = ix(F, ev[30][2]) + 10                            # una del paniere sparisce
    T, F, ev, giri = mondo("pieno", scena)
    e, d, _ = lancia(T, "apri")
    g = d["giudizio"]
    print("1. apri, archivio pieno:", e, g["esito"], g["punti"], "casi", len(d["casi"]))
    diff, stops, tolte, ore = [], 0, 0, []
    M = {}
    for c in d["casi"]:
        ing = datetime.fromisoformat(c["ingresso"]); vera = datetime.fromisoformat(c["ora_vera"])
        lista = {r["sigla"] + "USDT" for z in giri if vera - timedelta(days=7, minutes=3) <= z["ora"] <= vera for r in z["righe"]}
        b = ix(F, vera.replace(minute=0, second=0))
        membri = [s for s in F.s if s not in lista and F.fine[s] >= b]
        assert len(membri) == c["paniere_monete"], (len(membri), c["paniere_monete"])
        M[(c["simbolo"], c["ora_vera"])] = membri
        n, l, st, o = motore(F, c["simbolo"], ing, membri)
        diff.append(abs(n - c["netto"])); stops += st; tolte += c["tolta"]; ore.append(o == c["ore"])
    print("   differenza massima del netto dal motore da zero", max(diff), "stop", stops, "suoi", d["a_parte"]["stop"], "tolte", tolte, "ore uguali", all(ore))
    x = np.array([c["netto"] for c in d["casi"]])
    print("   media", g["media"] - x.mean(), "senza tre", g["media_senza_tre_migliori"] - np.sort(x)[:-3].mean(), "doppie", g["media_spese_doppie"] - (x.mean() - .0024),
          "conto", round(d["conto"]["guadagno_usdt"], 3), "casi", d["conto"]["casi"], "saltati", d["conto"]["saltati"])
    # estrazioni rifatte da zero (altro seme), stessa regola: giorno, monete diverse
    r = np.random.default_rng(99); per = {}
    for c in d["casi"]:
        k = (c["simbolo"], c["ora_vera"])
        per.setdefault(c["ora_vera"][:10], []).append({s: motore(F, s, datetime.fromisoformat(c["ingresso"]), M[k])[0] for s in M[k] if s[:3] not in ("BTC", "ETH")})
    med = []
    for _ in range(2000):
        t = 0
        for gg in per.values():
            u = set()
            for k in r.permutation(len(gg)):
                z = [s for s in gg[k] if s not in u]; s = z[r.integers(len(z))]; u.add(s); t += gg[k][s]
        med.append(t / len(d["casi"]))
    cc = g["contro_il_caso"]
    print(f"   estrazioni mie: media {np.mean(med):+.5f}, 97,7% {np.quantile(med, .977):+.5f}, battute {np.mean(x.mean() > np.array(med)):.3f}; sue: {cc['media_delle_estrazioni']:+.5f}, {cc['percentile_97_7']:+.5f}, {cc['quota_battuta']:.3f}")
    print("   secondo lancio di apri:", lancia(T, "apri")[0])

    prove = {}
    def dopo(nome, prep, modo="apri"):
        T, F, ev, giri = mondo(nome, prep)
        e, d, testo = lancia(T, modo)
        g = (d or {}).get("giudizio", {})
        r = {"uscita": e, "esito": g.get("esito"), "completi": g.get("completi"), "senza_dati": g.get("senza_dati"),
             "stato": (d or {}).get("stato"), "ammessi": (d or {}).get("cancello", {}).get("ammessi"), "esclusi": (d or {}).get("cancello", {}).get("sotto_volume_o_non_attivi"),
             "funding_stimato": (d or {}).get("a_parte", {}).get("casi_con_funding_stimato")}
        print(nome, json.dumps(r, ensure_ascii=False, default=str)); prove[nome] = r
        return T, F, ev, giri, d
    giorno = lambda t, k=0: (t + timedelta(days=k)).date()
    print("2. casi che non dovrebbero sparire")
    dopo("prezzi_mancanti_un_giorno_nella_venduta", lambda F, ev: F.senza.add(("markPriceKlines", ev[5][0], giorno(ev[5][2], 1))))
    dopo("volume_mancante_per_la_venduta", lambda F, ev: F.senza.add(("klines", ev[5][0], giorno(ev[5][1], -1))))
    dopo("volume_mancante_per_venti_vendute", lambda F, ev: [F.senza.add(("klines", x[0], giorno(x[1], -1))) for x in ev[5:25]])
    dopo("Bitcoin_senza_un_giorno_d_uscita", lambda F, ev: F.senza.add(("markPriceKlines", "BTCUSDT", giorno(ev[5][2], 3))))
    def ingresso_paniere(F, ev):
        for s in F.s[2:]:
            if s != ev[5][0]: F.senza.add(("markPriceKlines", s, giorno(ev[5][2])))
    dopo("paniere_senza_prezzi_un_giorno", ingresso_paniere)
    def meta(F, ev):
        for s in F.s[2:42]: F.senza.add(("markPriceKlines", s, giorno(ev[5][2], 2)))
        F.senza.discard(("markPriceKlines", ev[5][0], giorno(ev[5][2], 2)))
    dopo("venduta_presente_ma_40_monete_del_paniere_ferme_un_giorno", meta)
    print("3. funding di settembre non ancora uscito")
    T, F, ev, giri, d = dopo("funding_mancante", lambda F, ev: F.mesi_funding_mancanti.add("2026-09"))
    print("4. moneta venduta tolta dal listino con l'archivio che continua (come PNUT, HEI, MOVR)")
    def zombie(F, ev):
        s, _, ing = ev[5]; h = ix(F, ing) + 14
        F.zombi[s] = h
        F.O[s][h + 1:] *= .6; F.C[s][h:] *= .6; F.Hi[s][h + 1:] *= .6; F.Hi[s][h] = max(F.O[s][h], F.C[s][h])   # -40% dopo l'ultimo scambio
    T, F, ev, giri, d = dopo("tolta_ma_archivio_vivo", zombie)
    s, vera, ing = ev[5]
    c = [c for c in d["casi"] if c["simbolo"] == s and c["ingresso"][:13] == f"{ing:%Y-%m-%d %H}"][0]
    F.fine[s] = F.zombi[s]
    lista = {r["sigla"] + "USDT" for z in giri if vera - timedelta(days=7, minutes=3) <= z["ora"] <= vera for r in z["righe"]}
    n, l, st, o = motore(F, s, ing, [x for x in F.s if x not in lista])
    print(f"   programma: venduta {c['venduta_prezzo']:+.2%}, uscita dopo {c['ore']} ore, tolta {c['tolta']}, netto {c['netto']:+.2%}; regola (ultimo prezzo): uscita dopo {o} ore, netto {n:+.2%}")
    print("5. avanti")
    def lungo(nome, prep=None, giorni_ev=75, n_ora=None):
        F = Finto(da, datetime(2026, 12, 30, tzinfo=U), 5)
        T = modulo(CACHE / "finto" / nome, F); T.AVANTI_DA = datetime(2026, 10, 5, tzinfo=U)
        r = np.random.default_rng(3); q, coda = [], list(F.s[2:])
        for g in range(giorni_ev):
            ss = [coda.pop(0) for _ in range(1 + int(r.integers(2)))]; coda += ss
            q.append((datetime(2026, 10, 5, 9, 20, tzinfo=U) + timedelta(days=g), ss))
        giri = giri_finti(T, q); ev = [(s, o + timedelta(minutes=3), (o + timedelta(minutes=3)).replace(minute=0, second=0) + 2 * H) for o, ss in q for s in ss]
        if prep: prep(F, ev)
        e, d, testo = lancia(T, "avanti"); g = (d or {}).get("giudizio", {})
        print("  ", nome, "eventi", len(ev), "->", e, g.get("esito"), "completi", g.get("completi"), "esclusi", (d or {}).get("cancello", {}).get("sotto_volume_o_non_attivi"), "| file mark chiesti", F.chiesti["markPriceKlines"], "|", testo.strip().splitlines()[-1][:110] if testo.strip() else "")
        return T, F, ev, giri, d
    lungo("avanti_pochi", giorni_ev=30)
    T, F, ev, giri, d = lungo("avanti_pieno")
    print("   primi cento per ingresso:", [c["simbolo"] for c in d["casi"]] == [e[0] for e in ev][:100] or sorted(c["simbolo"] + c["ingresso"] for c in d["casi"])[:2], "secondo lancio", lancia(T, "avanti")[0])
    x = np.array([motore(F, c["simbolo"], datetime.fromisoformat(c["ingresso"]), [s for s in F.s if s[:-4] not in {r["sigla"] for z in giri if datetime.fromisoformat(c["ora_vera"]) - timedelta(days=7, minutes=3) <= z["ora"] <= datetime.fromisoformat(c["ora_vera"]) for r in z["righe"]}])[0] for c in d["casi"]])
    print("   differenza massima dal motore da zero", max(abs(x - np.array([c["netto"] for c in d["casi"]]))))
    lungo("avanti_volume_in_ritardo", lambda F, ev: [F.senza.add(("klines", x[0], giorno(x[1], -1))) for x in ev[60:64]])
    lungo("avanti_mark_in_ritardo", lambda F, ev: F.senza.add(("markPriceKlines", ev[60][0], giorno(ev[60][2], 2))))
    (CACHE / "finto_esito.json").write_text(json.dumps(prove, default=str, indent=1, ensure_ascii=False))


def presenza():
    """I file dei prezzi mark che `apri` chiedera': SOLO se esistono (richiesta HEAD, nessun contenuto letto). Piu' i volumi a zero nelle 72 ore."""
    import requests, threading
    from concurrent.futures import ThreadPoolExecutor
    casi = json.loads((CACHE / "gruppo_nomi.json").read_text())
    B = "https://data.binance.vision/data/futures/um/daily"
    ric = {}
    for c in casi:
        ing = datetime.fromisoformat(c["ing"])
        for s in [c["s"]] + c["paniere"]:
            for k in range(((ing + 73 * H).date() - ing.date()).days + 1): ric.setdefault((s, ing.date() + timedelta(days=k)), s == c["s"])
        for g in (ing.date(), (ing - 24 * H).date()): ric[(c["s"], g)] = True
    loc = threading.local()
    def c1(x):
        s, g = x
        if not hasattr(loc, "s"): loc.s = requests.Session()
        for _ in range(4):
            try: return x, loc.s.head(f"{B}/markPriceKlines/{s}/1h/{s}-1h-{g}.zip", timeout=30).status_code
            except requests.RequestException: pass
        return x, -1
    with ThreadPoolExecutor(16) as p: r = dict(p.map(c1, sorted(ric)))
    print("file mark chiesti", len(r), Counter(r.values()))
    man = sorted(k for k, v in r.items() if v != 200)
    print("mancanti:", Counter(s for s, _ in man).most_common(12), "giorni", Counter(str(g) for _, g in man).most_common(6))
    print("mancanti di una moneta venduta:", [(s, str(g)) for s, g in man if ric[(s, g)]][:12])
    V = {}
    zero, buchi = [], []
    for c in casi:
        a = int(datetime.fromisoformat(c["ing"]).timestamp()) // 3600
        for s in [c["s"]] + c["paniere"]:
            if s not in V: V[s] = volumi(s)
            v = [V[s].get(h) for h in range(a, a + 72)]
            if sum(x is None for x in v): buchi.append((s, s == c["s"]))
            if sum(x == 0 for x in v if x is not None) > 5: zero.append((s, s == c["s"], c["ing"][:13]))
    print("ore senza candela nelle 72:", Counter(buchi).most_common(6)); print("piu' di 5 ore a volume zero nelle 72:", len(zero), zero[:12])


def vecchi_simboli():
    """Perpetui in USDT dell'archivio che mancano dall'elenco dei tipi (monete tolte prima del 27 novembre: paniere con le sole sopravvissute?)."""
    import requests
    tipi = json.loads((RAD / "research/programma6/tipi_contratto.json").read_text())["simboli"]
    base = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/daily/klines/"
    nomi_, seg = set(), ""
    while True:
        x = requests.get(base + (f"&marker={seg}" if seg else ""), timeout=60).text
        q = re.findall(r"<Prefix>data/futures/um/daily/klines/([^/<]+)/</Prefix>", x)
        nomi_ |= set(q)
        if "<IsTruncated>true" not in x or not q: break
        seg = "data/futures/um/daily/klines/" + q[-1] + "/"
    man = sorted(s for s in nomi_ if s.endswith("USDT") and s not in tipi)
    print("simboli nell'archivio", len(nomi_), "in USDT fuori dai tipi", len(man))
    vivi = []
    for s in man:
        for g in ("2026-11-08", "2026-11-20", "2026-12-10"):
            if requests.head(f"https://data.binance.vision/data/futures/um/daily/klines/{s}/1h/{s}-1h-{g}.zip", timeout=30).status_code == 200: vivi.append((s, g))
    print("di questi con candele fra il 7 novembre e il 17 dicembre:", vivi[:20])


def visti():
    """`apri` e `avanti` dall'inizio alla fine, dati veri, SOLO casi gia' visti (18-27 dicembre). Copia dei soli file dal 17 dicembre; soglie abbassate."""
    import contextlib, io, shutil
    casa = CACHE / "visti"
    if not (casa / "dati").exists():
        D = RAD / "research" / "data" / "notizie_tendenze"
        for g in ("klines", "mark", "premio"):
            for p in (D / g).rglob("*.zip"):
                m = re.search(r"2026-12-(\d\d)\.zip$", p.name)
                if m and int(m.group(1)) >= 17:
                    q = casa / "dati" / g / p.parent.name / p.name; q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, q)
    T = modulo(casa)
    T.DATI = T.mis.CARTELLA_DATI = casa / "dati"
    for modo in ("apri", "avanti"):
        for f in (T.USCITA / f"{modo}.json",):
            if f.exists(): f.unlink()
        T.PRIMO_DA, T.PRIMO_A, T.CASI_PRIMO = datetime(2026, 12, 18, tzinfo=U), datetime(2026, 12, 28, tzinfo=U), 20
        T.AVANTI_DA, T.CASI_AVANTI = datetime(2026, 12, 18, tzinfo=U), 30
        assert T.PRIMO_DA >= datetime(2026, 12, 18, tzinfo=U) and T.AVANTI_DA >= datetime(2026, 12, 18, tzinfo=U)
        b = io.StringIO()
        try:
            with contextlib.redirect_stdout(b): e = T.main([modo])
        except SystemExit as x: e = f"uscita {x}"
        d = json.loads((T.USCITA / f"{modo}.json").read_text()) if (T.USCITA / f"{modo}.json").exists() else {}
        g = d.get("giudizio", {})
        print(modo, e, "| ammessi", d.get("cancello", {}).get("ammessi"), "esclusi", d.get("cancello", {}).get("sotto_volume_o_non_attivi"), "stato", d.get("stato"), "|", json.dumps(g, ensure_ascii=False)[:900])
        print("   a parte", json.dumps(d.get("a_parte"), ensure_ascii=False)[:1100]); print("   conto", d.get("conto")); print("   righe del registro (finto)", [(r[0][1], r[0][4], r[0][6]) for r in T.RIGHE][-1:])


def calibra():
    """Quanto si muovono di piu' le monete di tendenza di quelle a caso: SOLO casi gia' visti (dal 18 dicembre). Serve a `forza`."""
    casa = CACHE / "visti"
    T = modulo(casa); T.DATI = T.mis.CARTELLA_DATI = casa / "dati"; T.mis._scarica = T._scarica
    ora = datetime.now(U)
    ev, giri, conti = T.leggi_eventi(datetime(2026, 12, 18, tzinfo=U), datetime(2026, 12, 28, tzinfo=U))
    am, es = T.cancello(ev, giri)
    print("esclusi con volume mancante", [e["simbolo"] for e in es if e["volume_24h"] is None], "sotto", len([e for e in es if e["volume_24h"] is not None]))
    am = [e for e in am if e["ingresso"] + 73 * H <= ora]
    m = T.prepara_mercato(am, ora); print(T.calcola(m, am, ora))
    C = [e for e in am if e["r"]]
    n = np.array([e["r"]["netto"] for e in C]); st = [e["r"]["stop"] for e in C]
    ac, sa, mu, sdg = [], [], [], []
    for e in C:
        r = [T.caso(m, s, e["ingresso"], e["paniere"], e["memo"]) for s in e["paniere"] if s not in ("BTCUSDT", "ETHUSDT")]
        r = [x for x in r if x]; v = np.array([x["netto"] for x in r]); ac.append(v); sa += [x["stop"] for x in r]; mu.append(v.mean()); sdg.append(v.std())
    mu = np.array(mu)
    print(f"casi visti {len(C)}: media {n.mean():+.2%}, a caso {mu.mean():+.2%}, in piu' {np.mean(n - mu):+.2%} (t {np.mean(n - mu) / (np.std(n - mu, ddof=1) / len(n) ** .5):.2f}); "
          f"scarto tipo in piu' {np.std(n - mu, ddof=1):.3f} contro {np.sqrt(np.mean(np.square(sdg))):.3f} a caso; stop {np.mean(st):.1%} contro {np.mean(sa):.1%}; giuste {np.mean([e['r']['lordo'] > 0 for e in C]):.0%}")


def forza():
    """Quante volte il giudizio (cinque punti, 148 casi alle stesse ore dei 37 giorni veri) direbbe «passa». Prezzi 2021-2024 (<cache>/ore.npz), senza funding.
    Moneta «di tendenza» finta: pescata con probabilita' exp(beta x rango dell'oscillazione dei 7 giorni prima); vantaggio aggiunto a mano."""
    z = np.load(CACHE / "ore.npz"); O, Hi, Q, s = z["O"], z["H"], z["Q"], [str(x) for x in z["s"]]
    via = [k for k, x in enumerate(s) if x[:-4] in ESCL - {"BTC", "ETH"} or x in ("PAXGUSDT", "XAUTUSDT")]
    grandi = np.array([x in ("BTCUSDT", "ETHUSDT") for x in s])
    v = np.maximum.accumulate(np.where(np.isfinite(O), np.arange(O.shape[1]), 0), 1); OF = np.take_along_axis(O, v, 1)
    HF = np.where(np.isfinite(Hi), Hi, OF)
    lr = np.abs(np.diff(np.log(OF), axis=1, prepend=np.log(OF[:, :1]))); lr[~np.isfinite(lr)] = 0
    c2 = np.cumsum(np.minimum(lr, .5) ** 2, 1); del lr
    casi = json.loads((CACHE / "gruppo_nomi.json").read_text())
    i0 = datetime.fromisoformat(casi[0]["ing"]).replace(hour=0)
    off = np.array([int((datetime.fromisoformat(c["ing"]) - i0) / H) for c in casi]); gio = np.array([datetime.fromisoformat(c["vera"]).date().toordinal() for c in casi])
    _, gio = np.unique(gio, return_inverse=True)
    print("casi", len(off), "giorni", gio.max() + 1, "ore coperte", off.max())
    r = np.random.default_rng(339); D = 1000; T = O.shape[1]
    betas = [0.0, 2.0, 4.0]; ris = {b: [] for b in betas}; memo = {}
    def evento(t):
        d = t // 24
        E = np.flatnonzero((Q[d - 1] >= 5e6) & np.isfinite(O[:, t]) & np.isfinite(O[:, t - 24])); E = E[~np.isin(E, via)]
        if len(E) < 30: return None
        P = OF[E, t:t + 73] / OF[E, t][:, None]; M = HF[E, t:t + 72] / OF[E, t][:, None]
        B = P.mean(0) - 1
        su = (M >= 1.25) | (P[:, :72] >= 1.25); h = np.where(su.any(1), su.argmax(1), 72); q = np.arange(len(E))
        ph = P[q, h]; fermo = su.any(1) | (P[:, 72] >= 1.25)
        u = np.where(ph >= 1.25, ph * 1.01, np.where(fermo, 1.2625, ph)); x = np.where(h < 72, h + 1, 72)
        n = 1 - u + B[x] - .0024
        k = ~grandi[E]
        osc = c2[E, t - 1] - c2[E, max(0, t - 169)]
        return n[k], fermo[k], (osc[k].argsort().argsort() + .5) / k.sum()
    inizi = [w for w in range(24 * 10, T - off.max() - 80, 24 * 4)]
    for w in inizi:
        ee = [evento(w + o) for o in off]
        if any(e is None for e in ee): continue
        dr = np.zeros(D)
        for e in ee: dr += r.choice(e[0], D)
        dr /= len(ee); med = float(np.mean([e[0].mean() for e in ee]))
        for b in betas:
            for rip in range(3):
                j = []
                for e in ee:
                    p = np.exp(b * e[2]); j.append(r.choice(len(p), p=p / p.sum()))
                x = np.array([e[0][k] for e, k in zip(ee, j)]); f = np.mean([e[1][k] for e, k in zip(ee, j)])
                ris[b].append((w, x, dr, med, f, np.mean([e[1].mean() for e in ee]), np.mean([e[0].std() for e in ee])))
    print("finestre", len({q[0] for q in ris[0.0]}), "anni", np.unique([(datetime(2021, 1, 1) + timedelta(hours=q[0])).year for q in ris[0.0]], return_counts=True))
    out = {}
    sg = sorted({(q[0], q[6]) for q in ris[0.0]}, key=lambda x: -x[1]); mosse = {w for w, _ in sg[:len(sg) // 5]}
    print(f"vendute a caso: media netta {np.mean([q[3] for q in ris[0.0]]):+.2%} (dal 10% al 90% delle finestre {np.quantile([q[3] for q in ris[0.0]], .1):+.2%} / {np.quantile([q[3] for q in ris[0.0]], .9):+.2%})")
    for b in betas + ["4 mosse"]:                                    # «mosse»: il quinto di finestre con le monete piu' agitate (come dicembre 2026)
        R = ris[b] if b in betas else [q for q in ris[4.0] if q[0] in mosse]; ecc = np.array([q[1].mean() - q[3] for q in R]); base = ecc.mean()
        print(f"beta {b} ({len(R)} corse, a caso {np.mean([q[3] for q in R]):+.2%}): in piu' medio nei dati {base:+.2%} (tolto), scarto tipo della media in piu' {ecc.std():.2%}, stop {np.mean([q[4] for q in R]):.1%} contro {np.mean([q[5] for q in R]):.1%}, scarto tipo per caso {np.mean([(q[1]).std() for q in R]):.3f} contro {np.mean([q[6] for q in R]):.3f}")
        for v in (0.0, .01, .019, .03, .05):
            P = []
            for w, x, dr, med, f, _, _ in R:
                y = x - base + v; l = y + .0024
                P.append((y.mean() >= .01, (l > 0).mean() >= .55, (y.mean() > dr).mean() >= .977, np.sort(y)[:-3].mean() > 0 and y.mean() - .0024 > 0))
            P = np.array(P); tot = P.all(1); out[f"{b}|{v}"] = float(tot.mean())
            ok = [tot[k::3].mean() for k in range(3)]
            print(f"   vantaggio {v:+.1%}: passa {tot.mean():.1%} (tre ripetizioni {min(ok):.1%}-{max(ok):.1%}) | media>=1% {P[:, 0].mean():.0%}, direzione {P[:, 1].mean():.0%}, contro il caso {P[:, 2].mean():.0%}, senza tre e doppie {P[:, 3].mean():.0%}")
    (CACHE / "forza_esito.json").write_text(json.dumps(out, indent=1))


def correzione():
    """La correzione proposta (fine degli scambi letta dai volumi) provata sull'archivio inventato: la moneta tolta deve valere l'ultimo prezzo."""
    import contextlib, io, shutil
    if (CACHE / "corr").exists(): shutil.rmtree(CACHE / "corr")
    for rimedio in (False, True):
        F = Finto(datetime(2026, 7, 1, tzinfo=U), datetime(2026, 12, 30, tzinfo=U), 11)
        T = modulo(CACHE / "corr" / str(rimedio), F)
        T.PRIMO_DA, T.PRIMO_A = datetime(2026, 8, 3, tzinfo=U), datetime(2026, 9, 14, tzinfo=U)
        q = [(datetime(2026, 8, 3, 9, 20, tzinfo=U) + timedelta(days=g), [F.s[2 + (2 * g) % 60], F.s[2 + (2 * g + 1) % 60]]) for g in range(30)]
        giri = giri_finti(T, q)
        def ix(t): return int(t.timestamp()) // 3600 - F.t0
        for s, h in ((q[5][1][0], ix(q[5][0]) + 16), (q[25][1][0], ix(q[7][0]) + 30)):              # una venduta, una del paniere (tolta il giorno dopo l'evento 7)
            F.zombi[s] = h
            for A, k in ((F.O, h), (F.C, h), (F.Hi, h)): A[s][k:] *= .6
            F.C[s][h - 1] = F.O[s][h] / .6; F.Hi[s][h - 1] = max(F.O[s][h - 1], F.C[s][h - 1])
        if rimedio:
            base = T.Mercato
            class Corretto(base):
                def __init__(self, richieste):
                    super().__init__(richieste)
                    f = T.scarica("klines", richieste); self.fine_scambi = {}
                    for s, j in self.col.items():
                        v = T.colonne(f[s], (7,)); vivi = [t for t, (x,) in v.items() if x > 0]
                        if vivi and max(v) // T.ORA_MS - max(vivi) // T.ORA_MS >= 3:                  # da li' in poi mai piu' uno scambio
                            k = max(vivi) // T.ORA_MS - self.t0; self.fine_scambi[s] = self.quando(k + 1)
                            for A in (self.O, self.H, self.C): A[j, k + 1:] = np.nan
                    visti_ = np.where(~np.isnan(self.C), np.arange(self.n), -1); self.ultimo = np.maximum.accumulate(visti_, axis=1)
                    self.fine_file = np.where((~np.isnan(self.C)).any(axis=1), self.ultimo[:, -1], -1)
                def _registro_funding(self, s, da, a):
                    return super()._registro_funding(s, da, max(da, min(a, self.fine_scambi.get(s, a))))
            T.Mercato = Corretto
        with contextlib.redirect_stdout(io.StringIO()): T.main(["apri"])
        if rimedio: T.Mercato = base
        d = json.loads((T.USCITA / "apri.json").read_text())
        for s, h in F.zombi.items(): F.fine[s] = h
        df = {}
        for c in d["casi"]:
            vera = datetime.fromisoformat(c["ora_vera"]); lista = {r["sigla"] + "USDT" for z in giri if vera - timedelta(days=7, minutes=3) <= z["ora"] <= vera for r in z["righe"]}
            ing = datetime.fromisoformat(c["ingresso"]); b = ix(vera.replace(minute=0, second=0)); a = ix(ing)
            mm = [s for s in F.s if s not in lista and F.zombi.get(s, 10 ** 9) > b - 24 + 4]                # 5 milioni nelle 24 ore prima
            n = motore(F, c["simbolo"], ing, [s for s in mm if F.fine[s] > a])[0]
            df[c["simbolo"] + c["ingresso"][5:10]] = c["netto"] - n
        g = sorted(df.items(), key=lambda x: -abs(x[1]))[:4]
        print("con la correzione" if rimedio else "com'e' il programma", "| casi", len(df), "tolte", sum(c["tolta"] for c in d["casi"]), "| differenze piu' grandi dalla regola:", [(k, f"{x:+.3%}") for k, x in g])


def funding_vero():
    """Stima dal premio (quella del programma) contro il funding vero (www.binance.com, come `programma6/funding_api.py`): SOLO i casi gia' visti."""
    import requests, time
    casa = CACHE / "visti"; T = modulo(casa); T.DATI = T.mis.CARTELLA_DATI = casa / "dati"; T.mis._scarica = T._scarica
    d = json.loads((casa / "ris" / "apri.json").read_text())["casi"]
    m = T.Mercato({c["simbolo"]: set(T.giorni_fra(datetime.fromisoformat(c["ingresso"]), datetime.fromisoformat(c["ingresso"]) + 73 * H)) for c in d} | {"BTCUSDT": set(T.giorni_fra(datetime(2026, 12, 18, tzinfo=U), datetime(2026, 12, 29, tzinfo=U)))})
    fin = {}                                                         # una moneta puo' avere due casi: finestra unita
    for c in d:
        i = datetime.fromisoformat(c["ingresso"]); x = fin.get(c["simbolo"], (i, i)); fin[c["simbolo"]] = (min(x[0], i), max(x[1], i + 73 * H))
    m.prepara_funding(fin)
    r = []
    for c in d:
        a = datetime.fromisoformat(c["ingresso"]); b = a + 72 * H; assert a >= datetime(2026, 12, 18, tzinfo=U)
        x = requests.get("https://www.binance.com/fapi/v1/fundingRate", params=dict(symbol=c["simbolo"], startTime=int(a.timestamp() * 1000), endTime=int(b.timestamp() * 1000) - 1, limit=1000), timeout=30).json(); time.sleep(.2)
        if m.funding(c["simbolo"], a, b)[0] is None: continue
        r.append((c["simbolo"], m.funding(c["simbolo"], a, b)[0], sum(float(y["fundingRate"]) for y in x), len(x)))
    e = np.array([q[1] - q[2] for q in r])
    print("casi", len(r), f"errore medio della stima {e.mean():+.3%}, medio assoluto {abs(e).mean():.3%}, peggiore {e[abs(e).argmax()]:+.2%}"); print(sorted([(q[0], f"{q[1]:+.2%}", f"{q[2]:+.2%}", q[3]) for q in r], key=lambda q: -abs(float(q[1][:-1]) - float(q[2][:-1])))[:6])


def ore():
    """Apertura e massimo orari 2021-2024 (solo sviluppo, funzioni del repo) e volume del giorno, in <cache>/ore.npz per `forza`."""
    from research.src import vault
    p = vault.pannello_sviluppo(); s = [str(x) for x in p["simboli"]]; T0, T1 = 18628 * 24, 20089 * 24      # 1 gennaio 2021 - 31 dicembre 2024
    O, M, n = [], [], []
    for x in s:
        o = vault.ore_sviluppo(x)
        if len(o): o = o[(o.index >= T0) & (o.index < T1)]
        if len(o) < 500: continue
        a = np.full(T1 - T0, np.nan, np.float32); h = a.copy(); a[o.index - T0] = o["open"]; h[o.index - T0] = o["high"]
        O.append(a); M.append(h); n.append(x)
    q = np.asarray(p["quote_volume"])[18628 - int(p["t0"]):20089 - int(p["t0"])][:, [s.index(x) for x in n]]
    np.savez(CACHE / "ore.npz", O=np.array(O), H=np.array(M), Q=q.astype(np.float32), s=np.array(n)); print("monete", len(n))


def dopo_tolta():
    """Cosa pubblica l'archivio dopo l'ultimo scambio: cinque monete tolte a ottobre 2026 (fuori dal primo gruppo)."""
    import io, requests
    B = "https://data.binance.vision/data/futures/um/monthly"
    def leggi(u):
        r = requests.get(u, timeout=60)
        if r.status_code != 200: return []
        z = zipfile.ZipFile(io.BytesIO(r.content)); return [x.split(",") for x in z.read(z.namelist()[0]).decode().splitlines() if x[:1].isdigit()]
    for s in ("1000000BOBUSDT", "MITOUSDT", "PROMPTUSDT", "PTBUSDT", "PUMPBTCUSDT"):
        k, m, f = (leggi(f"{B}/{g}/{s}/{h}{s}-{e}-2026-10.zip") for g, h, e in (("klines", "1h/", "1h"), ("markPriceKlines", "1h/", "1h"), ("fundingRate", "", "fundingRate")))
        t = max(int(r[0]) for r in k if float(r[7]) > 0); c0 = [float(r[4]) for r in m if int(r[0]) <= t][-1]; d = {(int(r[0]) - t) // 3600000: float(r[1]) for r in m if int(r[0]) > t}
        print(s, "ultimo scambio", datetime.fromtimestamp(t / 1000, U), "| ore di mark dopo", len(d), "prezzi diversi", len(set(d.values())), "| dopo 12, 24, 60 ore", [f"{d[h] / c0 - 1:+.1%}" for h in (12, 24, 60)],
              "| ultimo funding", datetime.fromtimestamp(max(int(r[0]) for r in f) / 1000, U).strftime("%m-%d %H"))


def corretta(T):
    """La correzione dell'auditor sopra la versione vecchia (e008870f)."""
    class Corretto(T.Mercato):
        def __init__(self, richieste):
            super().__init__(richieste)
            f = T.scarica("klines", {s: {g + timedelta(days=k) for g in gg for k in range(3)} for s, gg in richieste.items()}); self.fine_scambi = {}
            for s, j in self.col.items():
                v = T.colonne(f[s], (7,)); vivi = [t for t, (x,) in v.items() if x > 0]
                if vivi and max(v) // T.ORA_MS - max(vivi) // T.ORA_MS >= 3:
                    k = max(vivi) // T.ORA_MS - self.t0; self.fine_scambi[s] = self.quando(k + 1)
                    for A in (self.O, self.H, self.C): A[j, k + 1:] = np.nan
            v = np.where(~np.isnan(self.C), np.arange(self.n), -1); self.ultimo = np.maximum.accumulate(v, axis=1)
            self.fine_file = np.where((~np.isnan(self.C)).any(axis=1), self.ultimo[:, -1], -1)

        def _registro_funding(self, s, da, a):
            return super()._registro_funding(s, da, max(da, min(a, self.fine_scambi.get(s, a))))
    T.Mercato = Corretto


def ricontrollo():
    """Il programma corretto (254e4611) contro: la correzione dell'auditor sulla versione vecchia, il motore da zero, e le strade che devono fermarsi."""
    import contextlib, io, shutil
    if (CACHE / "ric").exists(): shutil.rmtree(CACHE / "ric")

    def corsa(nome, prep=None, modo="apri", vecchia=False, patch=None, giorni_ev=45, mancano=(), muti=()):
        F = Finto(datetime(2026, 7, 1, tzinfo=U), datetime(2026, 12, 30, tzinfo=U), 21); F.muti = frozenset(muti); F.mesi_funding_mancanti = set(mancano)
        T = modulo(CACHE / "ric" / nome, F, vecchia); T.PRIMO_DA, T.PRIMO_A, T.AVANTI_DA = datetime(2026, 8, 3, tzinfo=U), datetime(2026, 9, 30, tzinfo=U), datetime(2026, 8, 3, tzinfo=U)
        if patch: patch(T)
        r = np.random.default_rng(4); q, coda = [], list(F.s[2:])
        for g in range(giorni_ev):
            ss = [coda.pop(0) for _ in range(2 + int(r.integers(2)))]; coda += ss; q.append((datetime(2026, 8, 3, 9, 20, tzinfo=U) + timedelta(days=g), ss))
        giri = giri_finti(T, q); ev = [(s, o + timedelta(minutes=3), (o + timedelta(minutes=3)).replace(minute=0, second=0) + 2 * H) for o, ss in q for s in ss]
        if prep: prep(F, ev, lambda t: int(t.timestamp()) // 3600 - F.t0)
        b = io.StringIO()
        try:
            with contextlib.redirect_stdout(b): e = T.main([modo])
        except SystemExit as x: e = f"SI FERMA: {str(x)[:170]}"
        f = T.USCITA / f"{modo}.json"; return F, giri, e, (json.loads(f.read_text()) if f.exists() else None)

    def cinque(F, ev, ix):
        """una venduta tolta dopo 14 ore, una dopo 70, una con lo stop prima della cancellazione, due del paniere (una gia' tolta all'ingresso), una con un buco di 2 ore senza scambi"""
        def muore(s, h, f=.6):
            F.zombi[s] = h
            F.C[s][h - 1] = F.O[s][h]; F.Hi[s][h - 1] = max(F.O[s][h - 1], F.C[s][h - 1])
            for A in (F.O, F.C, F.Hi): A[s][h:] *= f * (1 + .02 * np.sin(np.arange(F.n - h)))
        muore(ev[10][0], ix(ev[10][2]) + 14); muore(ev[21][0], ix(ev[21][2]) + 70, 1.6)
        s, _, i = ev[33]; F.Hi[s][ix(i) + 5] = 1.5 * F.O[s][ix(i)]; muore(s, ix(i) + 40)
        usate = {ev[10][0], ev[21][0], s}; liberi = [x for x in F.s[2:] if x not in usate and x not in {e[0] for e in ev[40:60]}]
        muore(liberi[0], ix(ev[45][2]) + 20); muore(liberi[1], ix(ev[50][1]) - 1)
        F.V[ev[60][0]][ix(ev[60][2]) + 10:ix(ev[60][2]) + 12] = 0
    nuovi = {}
    for nome, kw in (("nuova", {}), ("vecchia_corretta_dall_auditor", dict(vecchia=True, patch=corretta)), ("vecchia", dict(vecchia=True))):
        F, giri, e, d = corsa(nome, cinque, **kw); nuovi[nome] = {c["simbolo"] + c["ingresso"]: c for c in d["casi"]}
        print(nome, "->", e, d["giudizio"]["esito"], "casi", len(d["casi"]), "media", round(d["giudizio"]["media"], 6), "tolte", sum(c["tolta"] for c in d["casi"]), "stop", sum(c["stop"] for c in d["casi"]), "soglia estrazioni", round(d["giudizio"]["contro_il_caso"]["percentile_97_7"], 6))
    a, b, v = nuovi["nuova"], nuovi["vecchia_corretta_dall_auditor"], nuovi["vecchia"]
    print("nuova contro la mia correzione: stesse chiavi", set(a) == set(b), "| differenza massima", {k: max(abs((a[c][k] or 0) - (b[c][k] or 0)) for c in a) for k in ("netto", "lordo", "funding_venduta", "funding_paniere", "ore")}, "| casi cambiati dalla versione vecchia", sum(abs(a[c]["netto"] - v[c]["netto"]) > 1e-9 for c in a), "il piu' grande", f"{max(abs(a[c]['netto'] - v[c]['netto']) for c in a):.1%}")
    for s, h in F.zombi.items(): F.fine[s] = h
    m = 0
    for c in a.values():
        vera, ing = datetime.fromisoformat(c["ora_vera"]), datetime.fromisoformat(c["ingresso"]); ii = lambda t: int(t.timestamp()) // 3600 - F.t0
        lista = {r["sigla"] + "USDT" for z in giri if vera - timedelta(days=7, minutes=3) <= z["ora"] <= vera for r in z["righe"]}
        h0 = ii(vera.replace(minute=0, second=0)); mm = [s for s in F.s if s not in lista and sum(F.V[s][h] for h in range(h0 - 24, h0) if h < F.fine[s]) >= 5e6 and F.fine[s] > ii(ing)]
        m = max(m, abs(c["netto"] - motore(F, c["simbolo"], ing, mm)[0]))
    print("nuova contro il motore da zero: differenza massima", m)
    print("--- dove deve fermarsi")
    giorno = lambda t, k=0: (t + timedelta(days=k)).date()
    ultime = lambda d: None if d is None else d["giudizio"]["esito"]
    for nome, kw in (("settembre assente, registro che risponde", dict(mancano=("2026-09",))), ("settembre assente, registro muto", dict(mancano=("2026-09",), muti=("*",))),
                     ("settembre assente, registro muto per una sola moneta", dict(mancano=("2026-09",), muti=("FX07USDT",))),
                     ("volume mancante per una venduta", dict(prep=lambda F, ev, ix: F.senza.add(("klines", ev[30][0], giorno(ev[30][1], -1))))),
                     ("volume mancante per la prima entrata (nessuna candela prima)", dict(prep=lambda F, ev, ix: F.senza.add(("klines", ev[0][0], giorno(ev[0][1], -1))))),
                     ("prezzi mancanti per una venduta", dict(prep=lambda F, ev, ix: F.senza.add(("markPriceKlines", ev[30][0], giorno(ev[30][2], 1))))),
                     ("avanti, 100 casi, registro che risponde", dict(modo="avanti", mancano=("2026-09",))), ("avanti, volume mancante", dict(modo="avanti", prep=lambda F, ev, ix: F.senza.add(("klines", ev[30][0], giorno(ev[30][1], -1))))),
                     ("avanti, meno di 100", dict(modo="avanti", giorni_ev=20))):
        F, giri, e, d = corsa(re.sub(r"\W+", "_", nome), **kw); print(f"{nome}: {e} | esito scritto: {ultime(d)} | stimati {(d or {}).get('a_parte', {}).get('casi_con_funding_stimato')} | richieste al registro {F.chiesti['registro']}, mark {F.chiesti['markPriceKlines']}")
    a_, b_ = (json.loads((CACHE / "ric" / n / "ris" / "apri.json").read_text())["casi"] for n in ("settembre_assente_registro_che_risponde", "pieno_confronto")) if corsa("pieno_confronto")[3] else ([], [])
    print("funding dal registro contro dal file del mese: differenza massima del netto", max(abs(x["netto"] - y["netto"]) for x, y in zip(a_, b_)))


def tolte_nel_gruppo():
    """Primo gruppo, SOLO volumi: la regola del programma (ultima ora con scambi, tre ore a zero, due giorni in piu') trova le cinque monete giuste e nessun'altra?"""
    casi = json.loads((CACHE / "gruppo_nomi.json").read_text()); gg = {}
    for c in casi:
        i = datetime.fromisoformat(c["ing"])
        for s in [c["s"]] + c["paniere"]: gg.setdefault(s, set()).update((i.date() + timedelta(days=k)) for k in range(((i + 73 * H).date() - i.date()).days + 3))
        gg[c["s"]].add((i - 24 * H).date())
    trovate, vuote, senza = {}, [], []
    for s, giorni in gg.items():
        v = {h: x for h, x in volumi(s).items() if datetime.fromtimestamp(h * 3600, U).date() in giorni}
        if len(v) != 24 * len(giorni): senza.append((s, 24 * len(giorni) - len(v), str(min(set(giorni) - {datetime.fromtimestamp(h * 3600, U).date() for h in v}))))
        w = [h for h, x in v.items() if x > 0]
        if not w: vuote.append(s)
        elif max(v) - max(w) >= 3: trovate[s] = f"{datetime.fromtimestamp((max(w) + 1) * 3600, U):%m-%d %H}"
    print("monete", len(gg), "| tolte trovate:", trovate, "| mai scambiate nei giorni letti:", vuote, "| ore di volume non in archivio locale:", len(senza), Counter(x[2] for x in senza).most_common(3))


def registro():
    """Il funding letto da `funding_dal_registro` contro il file mensile di Binance: ottobre 2026 (fuori dal primo gruppo), monete tolte dal listino comprese."""
    import io, requests
    T = modulo(CACHE / "registro"); T.DATI = CACHE / "registro" / "dati"; B = "https://data.binance.vision/data/futures/um/monthly/fundingRate"
    a, b = datetime(2026, 10, 1, tzinfo=U), datetime(2026, 11, 1, tzinfo=U)
    for s in ("BTCUSDT", "PIEVERSEUSDT", "DIAUSDT", "WLDUSDT", "TOSHIUSDT", "1000000BOBUSDT", "MITOUSDT", "PROMPTUSDT", "PTBUSDT", "PUMPBTCUSDT"):
        r = requests.get(f"{B}/{s}/{s}-fundingRate-2026-10.zip", timeout=60)
        z = zipfile.ZipFile(io.BytesIO(r.content)); f = [(int(x[0]) - int(x[0]) % 1000, float(x[-1])) for x in (y.split(",") for y in z.read(z.namelist()[0]).decode().splitlines()) if x[0].isdigit()]
        g = T.funding_dal_registro(s, a, b)
        print(s, "archivio", len(f), "registro", None if g is None else len(g), "uguali", g is not None and [x[0] for x in g] == [x[0] for x in f] and max(abs(x[1] - y[1]) for x, y in zip(g, f)) < 1e-12)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "nomi": nomi()
    elif c == "finto": finto()
    elif c == "visti": visti()
    elif c == "calibra": calibra()
    elif c == "forza": forza()
    elif c == "correzione": correzione()
    elif c == "funding": funding_vero()
    elif c == "ore": ore()
    elif c == "dopo_tolta": dopo_tolta()
    elif c == "ricontrollo": ricontrollo()
    elif c == "tolte_nel_gruppo": tolte_nel_gruppo()
    elif c == "registro": registro()
    elif c == "presenza": presenza()
    elif c == "vecchi": vecchi_simboli()
