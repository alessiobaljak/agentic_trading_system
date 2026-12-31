"""P74: quante volte paper e demo hanno deciso in ritardo o con dati non freschi. Legge solo le risposte della macchina
(`ops/results/*.md`, senza gli archivi); non tocca bot né dati. Uso: python3 research/miglioramenti/misure_f5/dati_freschi.py"""
import csv, datetime as dt, re
from pathlib import Path

QUI = Path(__file__).resolve().parent
RIS = QUI.parents[2] / "ops" / "results"
MESI = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
RIB = re.compile(r"^(\w{3}) +(\d+) (\d\d):(\d\d):(\d\d) .*?\[(paper_\w+|demo_binance\w*)\] (?:ribilancio|decisione [^:\[]*?) del (\d{4}-\d\d-\d\d):")
GUASTI = {"funding 00:00 non pubblicato": r"non ancora pubblicato per", "ribilancio rimandato": r"ribilancio rimandato",
          "scarico di un paper fallito": r"\[paper_\w+\] GET .* fallito", "prova a secco non riuscita": r"prova a secco non riuscita",
          "decisione vecchia non eseguita": r"niente ordini nuovi"}
SEZ = {"## Paper F5 (": "F5", "## Paper G1 (": "G1", "## Paper G11": "G11", "## Paper G1N": "G1N"}

dec, guasti, stati = {}, {k: set() for k in GUASTI}, {}
for f in sorted(RIS.glob("*.md")):
    testo = f.read_text(errors="replace")
    for riga in testo.splitlines():
        m = RIB.match(riga)
        if m:
            d = dt.date.fromisoformat(m[7])
            anno = d.year + (1 if MESI[m[1]] < d.month - 6 else 0)
            t = dt.datetime(anno, MESI[m[1]], int(m[2]), int(m[3]), int(m[4]), int(m[5]))
            k = (m[6], d)
            dec[k] = min(t, dec.get(k, t))
        for k, rx in GUASTI.items():
            if re.search(rx, riga):
                guasti[k].add(riga)
    g = re.search(r"_Generato: (\d{4}-\d\d-\d\d \d\d:\d\d) UTC_", testo)
    if g:
        t, sez = dt.datetime.strptime(g[1], "%Y-%m-%d %H:%M"), None
        for riga in testo.splitlines():
            if riga.startswith("## "):
                sez = next((v for p, v in SEZ.items() if riga.startswith(p)), None)
            u = re.search(r"ultimo ribilancio (\d{4}-\d\d-\d\d)", riga)
            if sez and u:
                atteso = (t - dt.timedelta(minutes=45)).date()
                if sez == "F5":
                    atteso -= dt.timedelta(days=atteso.weekday())
                stati[(sez, t)] = (dt.date.fromisoformat(u[1]), atteso)

righe = sorted((p, d, t, (t - dt.datetime.combine(d, dt.time())).total_seconds() / 60) for (p, d), t in dec.items())
with open(QUI / "dati_freschi.csv", "w", newline="") as h:
    w = csv.writer(h); w.writerow(["conto", "decisione", "eseguita_utc", "minuti_dopo_le_00"])
    w.writerows([p, d, t.isoformat(), round(x, 1)] for p, d, t, x in righe)
conti = sorted({r[0] for r in righe})
print(f"decisioni viste nei registri: {len(righe)} ({len(conti)} conti), dal {min(r[1] for r in righe)} al {max(r[1] for r in righe)}")
for soglia, nome in ((30, "entro 30 minuti"),):
    print(f"{nome}: {sum(r[3] <= soglia for r in righe)}; oltre: {sum(r[3] > soglia for r in righe)}")
tardi = [r for r in righe if r[3] > 30]
for p, d, t, x in tardi[:12]:
    print(f"  tardi: {p} del {d} eseguita {t:%d/%m %H:%M} ({x/60:.1f} ore)")
vecchi = {k: v for k, v in stati.items() if v[0] < v[1]}
print(f"istantanee di stato controllate: {len(stati)}; con l'ultimo ribilancio indietro: {len(vecchi)}")
for (s, t), (u, a) in sorted(vecchi.items(), key=lambda kv: kv[0][1])[:8]:
    print(f"  indietro: {s} alle {t:%d/%m %H:%M}: {u} invece di {a}")
for k, v in guasti.items():
    print(f"{k}: {len(v)}")
