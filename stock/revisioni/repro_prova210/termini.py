"""Revisione della prova 210: tetto, sconto, scadenza e rapporto finale riletti nei documenti riscaricati, con la prima data in cui compaiono."""
import glob, re, rifai as R
D = "/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/sec/"
MESI = "January February March April May June July August September October November December".split()
def data(s): a, m, g = s.split("-"); return rf"{MESI[int(m)-1]} {int(g)} ?, {a}"
SC = {.10: r"10 ?(?:%|percent) discount|discount of (?:approximately )?10|\$1\.11|\$111\.?\d*", .075: r"7\.5(?:%| percent) discount|\$1\.08", .12: r"discount of (?:approximately )?12|12% discount|\$1\.14", .07: r"7(?:%| percent) discount|discount of (?:approximately )?7|\$107\.5\d|\$1\.075", .08: r"8(?:%| percent) discount|\$108\.70|discount of (?:approximately )?8"}
for n, o in R.OFF.items():
    T = {}
    for f in sorted(glob.glob(D + n + "_*")): g = f.split(n + "_")[1][:10]; T[g] = T.get(g, "") + " " + re.sub(r"\s+", " ", open(f).read())
    prima = lambda p: next(((g, re.search(p, t)) for g, t in sorted(T.items()) if re.search(p, t)), (None, None))
    r = []
    for dal, c in o[5]: g, m = prima(rf"(?:limit|maximum)[^.]{{0,140}}(?<![\d.]){c:.4f}(?!\d)|(?<![\d.]){c:.4f}(?!\d)[^.]{{0,100}}(?:limit|maximum)"); r.append(f"tetto {c:.4f} dal {g}")
    for dal, s in o[3]: g, m = prima(rf"(?:expir|extend|midnight)[^.]{{0,200}}{data(s)}|{data(s)}[^.]{{0,120}}(?:expir|unless)"); r.append(f"scadenza {s} dal {g}")
    g, m = prima(SC[o[4]]); r.append(f"sconto {o[4]:.1%} dal {g} «{m.group(0) if m else None}»")
    e = R.prepara(n)["e"].date(); ultimi = [g for g in sorted(T) if g >= str(e)]
    fin = [g for g in ultimi if re.search(rf"(?<![\d.]){o[6]:.4f}(?!\d)", T[g])]; r.append(f"finale {o[6]} in {fin[:3]}")
    altri = sorted({x for g in ultimi for x in re.findall(r"(?:final )?exchange ratio (?:of|is|was|will be|has been set at) (?:approximately )?(\d+\.\d{4})", T[g])}); print(n, "entrata", e, "|", " | ".join(r), "| altri rapporti dopo:", altri)
