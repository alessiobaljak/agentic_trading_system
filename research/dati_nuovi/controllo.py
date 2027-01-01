"""Il controllo degli scarichi: giorni presenti e mancanti, doppioni, unità, valori impossibili. Nessun rendimento, nessun incrocio con i prezzi.
Qualità e numeri solo fino al 31 dicembre 2024; del 2025 e del 2026 si contano soltanto i giorni. Uso: python3 controllo.py [annunci coinmetrics trimestrali saldi tassi]
Scrive in copertura/ un file per dato (moneta x anno) e stampa il riassunto."""
import calendar, collections, csv, datetime as dt, gzip, io, json, re, sys, zipfile
from pathlib import Path

import comune as c

COP = Path(__file__).resolve().parent / "copertura"
ANNI = [str(a) for a in range(2018, 2027)]
nel_anno = lambda a: 366 if calendar.isleap(int(a)) else 365


def tabella(nome, testa, righe):
    COP.mkdir(exist_ok=True)
    with open(COP / f"{nome}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(testa)
        w.writerows(righe)


def buchi(giorni):
    """(giorni mancanti fra il primo e l'ultimo, buco più lungo)."""
    g = sorted({dt.date.fromisoformat(x) for x in giorni})
    salti = [(b - a).days - 1 for a, b in zip(g, g[1:]) if (b - a).days > 1]
    return sum(salti), max(salti, default=0)


def annunci():
    el = [json.loads(r) for r in open(c.GREZZI / "annunci" / "elenco.jsonl", encoding="utf-8")]
    t = [json.loads(r) for r in open(c.GREZZI / "annunci" / "testi_fino_2024.jsonl", encoding="utf-8")]
    t25 = [json.loads(r) for r in open(c.GREZZI / "annunci" / "testi_chiuso.jsonl", encoding="utf-8")]
    sez = sorted({x["sezione"] for x in el})
    conta = collections.Counter((x["sezione"], c.giorno(x["ms"])[:4]) for x in el)
    gg = collections.defaultdict(set)
    for x in el:
        gg[(x["sezione"], c.giorno(x["ms"])[:4])].add(c.giorno(x["ms"]))
    anni = ["2017"] + ANNI
    tabella("annunci", ["sezione"] + [f"annunci_{a}" for a in anni if a < "2025"] + [f"giorni_con_annunci_{a}" for a in ("2025", "2026")],
            [[s] + [conta[(s, a)] for a in anni if a < "2025"] + [len(gg[(s, a)]) for a in ("2025", "2026")] for s in sez])
    cod = [x["codice"] for x in t + t25]
    ora = re.compile(r"20\d\d-\d\d-\d\d\D{0,12}\d{1,2}:\d\d")
    print("ANNUNCI: in elenco", len(el), "| codici doppi", len(el) - len({x["codice"] for x in el}), "| testi", len(t), "+", len(t25), "| testi doppi", len(cod) - len(set(cod)),
          "| testi vuoti fino al 2024", sum(len(x["testo"]) < 40 for x in t), "| con una data e un'ora nel testo", sum(bool(ora.search(x["testo"])) for x in t),
          "| corretti dopo più di un giorno", sum(bool(x.get("ultima_modifica")) and x["ultima_modifica"] - x["ms"] > 86_400_000 for x in t))
    # quante date ci sono per ogni idea che aspetta un conteggio (fino al 2024; conta gli annunci, non le monete)
    IDEE = {
        "299 e 396, tagli del valore in garanzia": lambda x: re.search(r"collateral ratio|collateral.*haircut|haircut", x["titolo"] + " " + x["testo"], re.I) and re.search(r"updat|adjust|chang|reduc|lower", x["titolo"], re.I),
        "347, limiti di leva": lambda x: re.search(r"margin tier|leverage.*(tier|margin)", x["titolo"], re.I) and not re.search(r"will (launch|list)", x["titolo"], re.I),
        "355, quotazioni a pronti di una moneta nuova": lambda x: re.match(r"Binance Will (List|Add) .*\([A-Z0-9]+\)", x["titolo"]) and not re.search("futures|margin", x["titolo"], re.I),
        "358, distribuzioni gratuite con fotografia dei possessori": lambda x: re.search(r"airdrop|snapshot", x["titolo"], re.I) and re.search(r"snapshot", x["testo"], re.I),
        "383, monete rese vendibili allo scoperto a pronti (margine)": lambda x: re.search(r"\b(adds?|added|list)\b.*\bmargin\b", x["titolo"], re.I) and not re.search(r"futures|leverage|collateral", x["titolo"], re.I),
        "406, coppie a margine tolte": lambda x: re.search(r"(delist|remov|cease|discontinu).*margin|margin.*(delist|remov|cease)", x["titolo"], re.I) and not re.search(r"futures|perpetual|tiers", x["titolo"], re.I),
        "408, passo di prezzo dei perpetui": lambda x: re.search(r"tick size", x["titolo"], re.I) and re.search(r"futures|perpetual", x["titolo"], re.I),
        "334, perpetui chiusi a forza": lambda x: re.search(r"delist|remov|settle", x["titolo"], re.I) and re.search(r"perpetual|futures", x["titolo"], re.I),
    }
    righe = []
    for k, f in IDEE.items():
        n = collections.Counter(c.giorno(x["ms"])[:4] for x in t if f(x))
        righe.append([k] + [n[a] for a in anni if a < "2025"])
        print("   ", k, {a: n[a] for a in anni if a < "2025" and n[a]})
    tabella("annunci_per_idea", ["idea"] + [a for a in anni if a < "2025"], righe)


def coinmetrics():
    for tipo in ("valore_al_costo", "borse"):
        monete = collections.defaultdict(dict)
        doppi = imp = vuoti = 0
        for p in ("fino_2024", "chiuso"):
            for f in sorted((c.GREZZI / "coinmetrics" / tipo / p).glob("*.csv.gz")):
                r = list(csv.DictReader(io.StringIO(gzip.open(f, "rt").read())))
                g = [x["giorno"] for x in r]
                doppi += len(g) - len(set(g))
                monete[f.stem[:-4]][p] = r
                if p == "fino_2024":
                    for x in r:
                        v = [x[k] for k in x if k != "giorno" and not k.endswith("_stato")]
                        vuoti += sum(y == "" for y in v)
                        n = [float(y) for y in v if y]
                        imp += sum(y < 0 or (tipo == "valore_al_costo" and (y == 0 or y > 50)) for y in n)
        righe = []
        for m, d in sorted(monete.items()):
            g = [x["giorno"] for p in d.values() for x in p]
            n = collections.Counter(x[:4] for x in g)
            righe.append([m, min(g), max(g)] + [n[a] for a in ANNI] + list(buchi(g)))
        tabella(f"coinmetrics_{tipo}", ["moneta", "dal", "al"] + [f"giorni_{a}" for a in ANNI] + ["giorni_mancanti", "buco_piu_lungo"], righe)
        pieni = {a: sum(r[3 + i] >= nel_anno(a) - 3 for r in righe) for i, a in enumerate(ANNI)}
        print(f"COINMETRICS {tipo}: monete", len(righe), "| doppioni", doppi, "| caselle vuote", vuoti, "| valori impossibili fino al 2024", imp, "| monete con buchi", sum(r[-2] > 0 for r in righe), "| monete con l'anno intero", pieni)


def trimestrali():
    dati, doppi, imp, dopo, ripetuti = collections.defaultdict(lambda: collections.defaultdict(set)), 0, 0, 0, 0
    minuti = collections.Counter()
    for f in sorted((c.GREZZI / "trimestrali" / "binance").rglob("*.zip")):
        pezzi = f.relative_to(c.GREZZI / "trimestrali" / "binance").parts          # parte, um|cm, 1h|1m, file
        s = re.match(r"(.+_\d{6})-", f.name)[1]
        scad = "20" + s[-6:-4] + "-" + s[-4:-2] + "-" + s[-2:]
        z = zipfile.ZipFile(f)
        if z.testzip():
            imp += 1
        visti = set()
        for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if not r or not r[0].isdigit():
                continue
            t = int(r[0])
            g = c.giorno(t if t < 10 ** 14 else t // 1000)
            if t in visti:
                doppi += 1
            visti.add(t)
            if g > scad:
                dopo += 1
                continue
            if pezzi[0] == "fino_2024":
                o, h, l, k, v = map(float, r[1:6])
                if not (l <= min(o, k) and h >= max(o, k) and l > 0 and v >= 0):
                    imp += 1
            if pezzi[2] == "1h" and float(r[5]) > 0:
                dati[(pezzi[1], s.split("_")[0])][g[:4]].add(g)
            if pezzi[2] == "1m":
                minuti[(s.split("_")[0], g[:4])] += 1
    righe = [["binance " + k[0], k[1]] + [len(v[a]) for a in ANNI] for k, v in sorted(dati.items())]
    for m in ("BTC", "ETH"):
        gg = collections.defaultdict(set)
        for f in (c.GREZZI / "trimestrali" / "deribit").glob(f"{m}-*.json"):
            d = json.loads(f.read_text())["1D"]
            x = re.search(r"-(\d{1,2})([A-Z]{3})(\d\d)$", f.stem)
            scad = dt.datetime.strptime(f"{x[1]}{x[2].title()}{x[3]}", "%d%b%y").date().isoformat()
            for t, v in zip(d["ticks"], d["volume"]):
                g = c.giorno(t)
                if v > 0 and g <= scad:
                    gg[g[:4]].add(g)
        righe.append(["deribit", m] + [len(gg[a]) for a in ANNI])
    tabella("trimestrali", ["borsa", "moneta"] + [f"giorni_con_scambi_{a}" for a in ANNI], righe)
    print("TRIMESTRALI: righe doppie", doppi, "| valori impossibili fino al 2024", imp, "| righe dopo la scadenza (da buttare)", dopo)
    for r in righe:
        if r[1][:3] in ("BTC", "ETH"):
            print("   ", r)
    print("    minuti BTC+ETH in USDT per anno (righe):", {a: sum(n for (k, y), n in minuti.items() if y == a) for a in ANNI if a < "2025"})


def saldi():
    b = c.GREZZI / "saldi_ethereum"
    gett, port = json.loads((b / "gettoni.json").read_text()), json.loads((b / "portafogli.json").read_text())
    r = [json.loads(x) for p in ("fino_2024", "chiuso") for x in open(b / f"saldi_{p}.jsonl")]
    r.sort(key=lambda x: x["giorno"])
    g = [x["giorno"] for x in r]
    conf = [x["uguale_su_un_altro_nodo"] for x in r if "uguale_su_un_altro_nodo" in x]
    dec = {k: 10 ** (v["decimali"] if v["decimali"] is not None else 18) for k, v in gett.items()}
    n, primo, ultimo, tot = collections.defaultdict(collections.Counter), {}, {}, collections.defaultdict(dict)
    for x in r:
        for k, v in x["saldi"].items():
            t = sum(map(int, v.values())) / dec[k]
            n[k][x["giorno"][:4]] += 1
            primo.setdefault(k, x["giorno"])
            ultimo[k] = x["giorno"]
            if x["giorno"] < c.CHIUSO:
                tot[k][x["giorno"]] = t
    righe = [[k, gett[k]["contratto"], gett[k]["fonte"], primo.get(k), ultimo.get(k)] + [n[k][a] for a in ANNI] for k in sorted(gett)]
    tabella("saldi_ethereum", ["moneta", "contratto", "fonte_contratto", "primo_giorno_non_vuoto", "ultimo"] + [f"giorni_{a}" for a in ANNI], righe)
    enormi = [k for k, v in tot.items() if max(v.values(), default=0) > 1e16]
    buco = [k for k, v in tot.items() for m in [buchi(v)] if m[0] > 0]
    ill = collections.Counter(y.split("|")[0] for x in r for y in x.get("illeggibili", []))
    print("SALDI: giorni", len(g), "doppi", len(g) - len(set(g)), "| mancanti", buchi(g), "| dal", g[0], "al", g[-1], "| portafogli", len(port), "| gettoni letti", len(gett), "di cui mai in un portafoglio", sum(k not in primo for k in gett))
    print("    giorni riletti da un altro nodo", len(conf), "uguali", sum(conf), "| monete con giorni a zero in mezzo fino al 2024", len(buco), buco[:12], "| quantità impossibili", enormi, "| illeggibili", dict(ill.most_common(6)))
    salti = collections.Counter()                          # il totale che cambia di oltre metà in un giorno: un portafoglio fuori elenco, o un cambio di contratto
    for k, v in tot.items():
        gg = sorted(v)
        salti[k] = sum(abs(v[y] - v[x]) > 0.5 * max(v[x], v[y]) for x, y in zip(gg, gg[1:]))
    print("    salti di oltre metà in un giorno fino al 2024: monete senza nessuno", sum(salti[k] == 0 for k in tot), "| con più di 10", sum(n > 10 for n in salti.values()), "| USDT, USDC, ETH", [salti[k] for k in ("USDT", "USDC", "ETH")])
    tabella("saldi_ethereum_salti", ["moneta", "salti_oltre_meta_fino_al_2024", "giorni_con_saldo_fino_al_2024"], [[k, salti[k], len(tot[k])] for k in sorted(tot)])
    print("    monete con l'anno intero:", {a: sum(q[5 + i] >= nel_anno(a) - 2 for q in righe) for i, a in enumerate(ANNI)})


def tassi():
    b = c.GREZZI / "tassi_ethereum"
    a24, a25 = json.loads((b / "tassi_fino_2024.json").read_text()), json.loads((b / "tassi_chiuso.json").read_text())
    voci = sorted({k for v in [*a24.values(), *a25.values()] for k in v})
    righe = []
    for k in voci:
        g = [d for d, v in [*a24.items(), *a25.items()] if k in v]
        n = collections.Counter(x[:4] for x in g)
        righe.append([k, min(g), max(g)] + [n[a] for a in ANNI] + list(buchi(g)))
    tabella("tassi_ethereum", ["voce", "dal", "al"] + [f"giorni_{a}" for a in ANNI] + ["giorni_mancanti", "buco_piu_lungo"], righe)
    strani = [(d, k, round(x, 3)) for d, v in a24.items() for k, x in v.items() if not 0 < x < 1]
    print("TASSI: giorni", len(a24), "+", len(a25), "| serie", len(voci), "| valori fuori da 0-100% l'anno fino al 2024", len(strani), strani[:5])
    for q in righe:
        print("   ", q)


if __name__ == "__main__":
    for x in sys.argv[1:] or ["annunci", "coinmetrics", "trimestrali", "saldi", "tassi"]:
        {"annunci": annunci, "coinmetrics": coinmetrics, "trimestrali": trimestrali, "saldi": saldi, "tassi": tassi}[x]()
