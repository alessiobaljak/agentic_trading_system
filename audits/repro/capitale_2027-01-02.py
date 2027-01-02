"""Le prove con il conto da 1.000 USDT rifatte con 10.000 e 100.000 (2 gennaio 2027, domanda del proprietario). Solo 2021-2024.

Uso (dalla radice del repository):
    python3 audits/repro/capitale_2027-01-02.py prepara <cartella>           # copie del codice: <cartella>/c1000, c10000, c100000
    python3 audits/repro/capitale_2027-01-02.py corri <cartella> <K> <prova> # un programma vero, con il capitale K
    python3 audits/repro/capitale_2027-01-02.py tutte <cartella> <processi> <K,K,..> [prova,prova,..]
    python3 audits/repro/capitale_2027-01-02.py tabella <cartella>
    CAP_OGGI=46843 python3 ... corri <cartella> <K> 348                       # la 348 con il Bitcoin al prezzo di oggi e la regola del paper

`c1000` è un `git worktree` (da creare prima, senza dashboard, ops, stock e forex); le altre due sono copie sue. In ogni copia si cambia solo:
1. il capitale di partenza (e, dove l'ordine è scritto in USDT fissi, l'ordine in proporzione: 328, 341, 345, 346);
2. `asticella.esame`, avvolta: scrive su file le serie settimanali e il voto in vigore; il mazzo delle altre prove non si legge (non conta nel voto);
3. le estrazioni a caso, ridotte a 2; il programma si ferma quando il voto delle sue versioni è scritto.
Ogni programma gira in uno spazio separato in cui il repository vero è di sola lettura: niente può cambiare `research/data` né il registro.
"""
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERO = Path("/home/user/agentic_trading_system")
P7 = "research/programma7/"
K0 = (1000, 10000, 100000)
M = "1000.0"      # si scrive così nei programmi

# prova: (modulo, argomenti, [(file, testo vecchio, testo nuovo con {K} = capitale e {m} = K/1000, quante volte)], quante versioni nell'esame)
T = "trecento"
PROVE = {
    "315": (T + "quindicesima", ["calcola"], [("", "= 0.001, 100, 5, 0.20, 1000.0", "= 0.001, 100, 5, 0.20, {K}", 1)], 3),
    "316": (T + "sedicesima", [], [("", "= 1000.0, 0.0005, 0.5", "= {K}, 0.0005, 0.5", 1)], 3),
    "317": (T + "diciassettesima", ["calcola"], [("", "= 1000.0, 0.0005, 100, 0.1, 0.7", "= {K}, 0.0005, 100, 0.1, 0.7", 1)], 3),
    "319": (T + "diciannovesima", [], [("", "= 0.0005, 1000.0, 0.10, 0.20, 10", "= 0.0005, {K}, 0.10, 0.20, 10", 1)], 3),
    "320": (T + "ventesima", [], [("", "CAPITALE, COMMISSIONE = 1000.0", "CAPITALE, COMMISSIONE = {K}", 1)], 3),
    "321": (T + "ventunesima", [], [("", "1000.0", "{K}", 5)], 3),
    "325": (T + "venticinquesima", ["--senza-registro"], [("", "= 0.0005, 1000.0, 0.10, 10, 0.02", "= 0.0005, {K}, 0.10, 10, 0.02", 1)], 3),
    "327": (T + "ventisettesima", ["--senza-registro"], [("", "= 0.0005, 1000.0, 0.10, 10, 0.02", "= 0.0005, {K}, 0.10, 10, 0.02", 1)], 3),
    "328": (T + "ventottesima", [], [("", "CAPITALE, TAGLIA, POSTI = 1000.0, 50.0, 20", "CAPITALE, TAGLIA, POSTI = {K}, 50.0 * {m}, 20", 1)], 3),
    "329": (T + "ventinovesima", [], [("", "CAPITALE, TAKER = 1000.0", "CAPITALE, TAKER = {K}", 1),
            ("", '{"A": 50.0, "B": 50.0, "C": 10.0}', '{{"A": 50.0 * {m}, "B": 50.0 * {m}, "C": 10.0 * {m}}}', 1)], 3),
    "330": (T + "trentesima", [], [("", "= 50.0, 1000.0, 20, 100.0, 0.0005", "= 50.0 * {m}, {K}, 20, 100.0, 0.0005", 1)], 3),
    "333": (T + "trentatreesima", [], [("", "CAPITALE = 1000.0", "CAPITALE = {K}", 1)], 3),
    "335": (T + "trentacinquesima", [], [("", "CAPITALE = 1000.0", "CAPITALE = {K}", 1), ("", "= 380, 200", "= 380, 2", 1)], 3),
    "334": (T + "trentaquattresima", [], [("", "CAPITALE = 1000.0", "CAPITALE = {K}", 1)], 3),
    "336": (T + "trentaseiesima", [], [("", "= 1000.0, 0.05, 0.001, 50.0", "= {K}, 0.05, 0.001, 50.0", 1)], 3),
    "337": (T + "trentasettesima", [], [("", "= 337, 100, 1000.0", "= 337, 2, {K}", 1)], 3),
    "341": (T + "quarantunesima", ["calcolo", "gemelli"], [("", "= 100.0, 1000.0, 10, 61, 5", "= 100.0 * {m}, {K}, 10, 61, 5", 1)], 3),
    "342": (T + "quarantaduesima", ["calcolo"], [(T + "quarantunesima", "= 100.0, 1000.0, 10, 61, 5", "= 100.0 * {m}, {K}, 10, 61, 5", 1)], 3),
    "343": (T + "quarantatreesima", ["calcolo"], [("", "= 1000.0, 20, 24, 40", "= {K}, 20, 24, 40", 1)], 3),
    "344": (T + "quarantaquattresima", ["calcola"], [("", "= 1000.0, 0.0005, 100", "= {K}, 0.0005, 100", 1)], 3),
    "345": (T + "quarantacinquesima", ["calcola"], [("", "CONTO, ORDINE = 1000.0, 30.0", "CONTO, ORDINE = {K}, 30.0 * {m}", 1)], 3),
    "346": (T + "quarantaseiesima", ["calcola"], [("", "= 1000.0, 25.0, 750.0", "= {K}, 25.0 * {m}, 750.0 * {m}", 1)], 3),
    "348": (T + "quarantottesima", ["esegui"], [("", "= \"BTCUSDT\", 50, 10, 0.10, 1000.0", "= \"BTCUSDT\", 50, 10, 0.10, float(__import__(\"os\").environ[\"CAP_K\"])", 1),
        # «oggi» (CAP_OGGI = prezzo del Bitcoin di oggi): il passo della copertura vale gli stessi dollari di oggi, e sotto il minimo si salta la sola copertura come nel paper
        ("", "qb = _giu(valore / x[\"b0\"], fb[\"passo\"])", "qb = _giu(valore / x[\"b0\"], fb[\"passo\"] * (float(__import__(\"os\").environ.get(\"CAP_OGGI\", 0)) or x[\"b0\"]) / x[\"b0\"])", 1),
        ("", "(scoperta and not solo_copertura)", "(scoperta and not solo_copertura and \"CAP_OGGI\" not in __import__(\"os\").environ)", 1)], 3),
    "349": ("cap349", [], [(T + "quarantanovesima", "eq = 1000.0", "eq = {K}", 1)], 3),       # il motore salvato non ha un lancio suo: `LANCIO_349`
    "350": (T + "cinquantesima", [], [("", "E, q, ultimo = 1000.0", "E, q, ultimo = {K}", 1), ("", "[1000.0], conti", "[{K}], conti", 1), ("", "iloc[-1] / 1000 - 1", "iloc[-1] / {K} - 1", 2)], 3),
    "351": (T + "cinquantunesima", [], [("", "1000.0", "{K}", 4), ("", "iloc[-1] / 1000 - 1", "iloc[-1] / {K} - 1", 1)], 3),
    "352": (T + "cinquantaduesima", [], [("", "352, 1000.0", "352, {K}", 1)], 3),
    "353": (T + "cinquantatreesima", [], [("", "1000.0", "{K}", 2), ("", "= 353, 200", "= 353, 2", 1)], 3),
    "354": (T + "cinquantaquattresima", [], [("", "1000.0", "{K}", 4), ("", "354, 200", "354, 2", 1)], 3),
    "355": (T + "cinquantacinquesima", [], [("", "0.10, 1000.0", "0.10, {K}", 1), ("", "= 355, 200", "= 355, 2", 1)], 3),
    "358": (T + "cinquantottesima", [], [("", "358, 1000.0, 200", "358, {K}, 2", 1)], 3),
    "359": (T + "cinquantanovesima", ["versioni"], [("", "1000.0", "{K}", 4)], 3),
    "362": (T + "sessantaduesima", ["calcola"], [(T + "sessantaduesima_conto", "= 362, 200, 1000.0", "= 362, 2, {K}", 1)], 3),
    "363": (T + "sessantatreesima", [], [("", "1000.0", "{K}", 3), ("", "= 363, 200", "= 363, 2", 1)], 3),
    "364": (T + "sessantaquattresima", [], [("", "CAPITALE = 1000.0", "CAPITALE = {K}", 1)], 3),
    "365": (T + "sessantacinquesima_calcolo", [], [("", "1000.0", "{K}", 3), ("", "= 365, 200", "= 365, 2", 1)], 3),
    "368": (T + "sessantottesima", [], [("", "1000.0", "{K}", 4), ("", "iloc[-1] / 1000 - 1", "iloc[-1] / {K} - 1", 1)], 3),
    "369": (T + "sessantanovesima", ["calcolo"], [("", "= 1000.0", "= {K}", 1)], 3),
    "370": (T + "settantesima", [], [("", "1000.0", "{K}", 2), ("", '370, 200', '370, 2', 1)], 3),
    "371": (T + "settantunesima", ["--senza-registro"], [("", "E = 1000.0", "E = {K}", 1), ("", "ESTRAZIONI = 200", "ESTRAZIONI = 2", 1)], 3),
    "372": (T + "settantaduesima", [], [("", "1000.0", "{K}", 3), ("", "= 372, 200", "= 372, 2", 1)], 3),
    "373": (T + "settantatreesima", [], [("", "1000.0", "{K}", 3), ("", "373, 200", "373, 2", 1), ("", "iloc[-1] - 1000)", "iloc[-1] - {K})", 1), ("", "conto[-1] / 1000 - 1", "conto[-1] / {K} - 1", 1)], 3),
}

AVVOLGI = '''

# --- aggiunta dell'audit del 2 gennaio 2027: scrive le serie e il voto, e non legge il mazzo ---
_esame_vero, _gia_visti = esame, set()


def esame(nuove=None, candidate=None, taglio=TAGLIO, base=None):
    import os as _os
    import pickle as _pk
    import sys as _sys
    base = ({}, []) if base is None else base
    if len({**base[0], **(nuove or {})}) == 1:                   # i gruppi vogliono almeno due serie: una finta accanto, che non entra nel voto
        s0 = pd.Series(next(iter({**base[0], **(nuove or {})}.values())))
        base = ({**base[0], "finta": pd.Series(np.random.default_rng(0).normal(0, 0.01, len(s0)), index=s0.index)}, [])
    r = _esame_vero(nuove, candidate, taglio, base)
    dove = _os.environ.get("CAP_VOTI")
    if dove:
        with open(dove, "ab") as f:
            _pk.dump({"serie": {n: pd.Series(s).copy() for n, s in {**base[0], **(nuove or {})}.items()},
                      "voti": {n: {k: v for k, v in c["in_vigore"].items() if k != "v"} for n, c in r["candidate"].items()}}, f)
        _gia_visti.update(r["candidate"])
        if len(_gia_visti) >= int(_os.environ.get("CAP_QUANTE", "3")):
            _sys.stdout.flush()
            _sys.stderr.flush()
            _os._exit(0)
    return r
'''


LANCIO_349 = '''from research.programma6 import asticella
from research.programma7.trecentoquarantanovesima import V, decisioni, settimane, simula

serie = {f"349{k}": settimane(simula(v, decisioni(v))["serie"]) for k, v in V.items()}
asticella.esame(serie, list(serie), base=({}, []))
'''


def prepara(base: Path) -> None:
    uno = base / "c1000"
    for f in (uno / P7).glob("trecento*.py"):           # percorsi assoluti verso il repository vero
        t = f.read_text()
        if 'Path("/home/user/agentic_trading_system' in t:
            f.write_text(t.replace('Path("/home/user/agentic_trading_system', f'Path("{uno}'))
    # la 338 giudica in percentuale, senza minimi: il conto da 1.000 è solo accanto (punto 7), quindi non si rifà
    d = uno / "research/data"
    if not d.is_symlink():
        d.symlink_to(VERO / "research/data")
    for k in K0[1:]:
        dest = base / f"c{k}"
        if not dest.exists():
            subprocess.run(["cp", "-a", str(uno), str(dest)], check=True)
            (dest / ".git").unlink()
            for f in (dest / P7).glob("trecento*.py"):
                t = f.read_text()
                if str(uno) in t:
                    f.write_text(t.replace(str(uno), str(dest)))
    for k in K0:
        a = base / f"c{k}" / "research/programma6/asticella.py"
        s = a.read_text().split("\n# --- aggiunta dell'audit")[0]
        a.write_text(s + AVVOLGI)
        (base / f"c{k}" / P7 / "cap349.py").write_text(LANCIO_349)
        for p, (mod, _, toppe, _) in PROVE.items():
            fatte = set()
            for (file, prima, dopo, n) in toppe:
                f = base / f"c{k}" / P7 / f"{file or mod}.py"
                orig = f.with_suffix(".py.orig")
                if not orig.exists():
                    orig.write_text(f.read_text())
                if f not in fatte:
                    f.write_text(orig.read_text())
                    fatte.add(f)
                t = f.read_text()
                assert t.count(prima) == n, (p, prima, t.count(prima))
                f.write_text(t.replace(prima, dopo.format(K=f"{float(k)}", m=k / 1000)))
    print("pronte", [str(base / f"c{k}") for k in K0])


def corri(base: Path, k: int, p: str) -> tuple:
    mod, arg, _, quante = PROVE[p]
    copia = base / f"c{k}" if k in K0 else base / "c1000"        # capitali in più: solo la 348, che legge il capitale dall'ambiente
    oggi = "oggi" if "CAP_OGGI" in os.environ else ""
    voti = base / "voti" / f"{p}{oggi}_{k}.pkl"
    log = base / "voti" / f"{p}{oggi}_{k}.log"
    voti.parent.mkdir(exist_ok=True)
    voti.unlink(missing_ok=True)
    if p in ("317", "344"):                                      # riprendono da un giro salvato: qui si rifà tutto
        (copia / P7 / f"risultati_{mod}" / "misure.json").unlink(missing_ok=True)
    amb = {**os.environ, "CAP_VOTI": str(voti), "CAP_QUANTE": str(quante), "CAP_K": str(float(k)), "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1",
           "OPENBLAS_NUM_THREADS": "1", "TMPDIR": str(base / "tmp")}
    (base / "tmp").mkdir(exist_ok=True)
    t0 = time.time()
    com = (f"mount --bind {VERO} {VERO} && mount -o remount,bind,ro {VERO} && cd {copia} && exec {sys.executable} -m research.programma7.{mod} {' '.join(arg)}")
    with open(log, "w") as f:
        r = subprocess.run(["unshare", "-m", "bash", "-c", com], env=amb, stdout=f, stderr=subprocess.STDOUT)
    ok = voti.exists()
    print(f"{p} {k}: uscita {r.returncode}, voto {'scritto' if ok else 'ASSENTE'}, {time.time() - t0:.0f}s", flush=True)
    return p, k, ok


if __name__ == "__main__":
    passo, base = sys.argv[1], Path(sys.argv[2])
    if passo == "prepara":
        prepara(base)
    elif passo == "corri":
        corri(base, int(sys.argv[3]), sys.argv[4])
    elif passo == "tutte":
        kk = [int(x) for x in sys.argv[4].split(",")]
        pp = sys.argv[5].split(",") if len(sys.argv) > 5 else list(PROVE)
        with ThreadPoolExecutor(int(sys.argv[3])) as ex:
            list(ex.map(lambda x: corri(base, *x), [(k, p) for k in kk for p in pp]))
    elif passo == "tabella":
        import pickle
        import pandas as pd
        giorno = pd.Timestamp("1970-01-01")
        for p in PROVE:
            righe = {}
            for k in K0:
                f = base / "voti" / f"{p}_{k}.pkl"
                if not f.exists():
                    continue
                with open(f, "rb") as h:
                    while True:
                        try:
                            d = pickle.load(h)
                        except EOFError:
                            break
                        for n, v in d["voti"].items():
                            x = d["serie"].get(n)
                            righe.setdefault(n, {})[k] = (float(x.sum()) if x is not None else None, v)
            for n, kk in righe.items():
                for k, (somma, v) in sorted(kk.items()):
                    anni = " / ".join(f"{100 * float(a):+.1f}" for a in v["per_anno"].values())
                    print(f"{p} | {n} | {k} | {100 * somma:+.1f}% | {anni} | t {v['t']:.2f} | p {v['probabilita']:.2f} | {v['esito'][:14]}")
