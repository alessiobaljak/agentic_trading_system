"""Prova 368, passo 5: un solo programma che fa tutto in fila e riparte da dove era.
Uso: python3 corri.py            (il programma intero)
     python3 corri.py giro N     (un giro contro il caso, lanciato dal programma stesso)
Nel diario (SCARICO.md) non si scrive nessun rendimento."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "2"
import json, resource, shutil, subprocess, sys, time, traceback
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
import allena, conto as C
from misure import primo_a_morire

OUT = allena.OUT
DIARIO = QUI / "SCARICO.md"
NULLI = QUI / "nulli.csv"
ALTRA = QUI.parent / "prova_365" / "SCARICO.md"
N_MESCOLATI = 1000


def diario(s):
    with open(DIARIO, "a") as f:
        f.write(time.strftime("%H:%M:%S UTC ", time.gmtime()) + s + "\n")


def mercato(d):
    z = np.load(OUT / "conto.npz")
    return C.Mercato({k: z[k] for k in z.files}, d.righe)


def misure_conto(M, ris):
    """Serie contro lo SPY degli stessi giorni."""
    from stock.ricerca.contanti import contanti_giornalieri
    x = ris["rend"]; spy = pd.Series(M.spy_r, index=M.cal).reindex(x.index)
    cont = contanti_giornalieri(x.index)

    def m(s):
        eq = (1 + s).cumprod(); ex = s - cont
        return float(eq.iloc[-1] ** (252 / len(s)) - 1), float((eq / np.maximum(eq.cummax(), 1) - 1).min()), float(ex.mean() / ex.std() * np.sqrt(252))
    a, dd, sh = m(x); sa, sdd, ssh = m(spy)
    return dict(annuo=a, discesa=dd, sharpe=sh, spy_annuo=sa, spy_discesa=sdd, spy_sharpe=ssh, batte_spy=bool(a > sa and dd >= sdd),
                ricambio=ris["st"]["ricambio_annuo"])


def permuta_obiettivi(d, giro):
    """Per ogni blocco di 21 sedute una permutazione dei titoli: la riga (i, t) riceve l'obiettivo di π(i) nello stesso giorno."""
    rng = np.random.default_rng(368000 + giro)
    t, j = d.t, d.righe.j.to_numpy(); blocco = t // 21
    chiave = t.astype(np.int64) * 100_000 + j                    # crescente: righe ordinate per (t, titolo)
    assert (np.diff(chiave) > 0).all()
    nuovo_j = np.empty_like(j)
    for b in np.unique(blocco):
        m = blocco == b
        titoli = np.unique(j[m]); pi = rng.permutation(titoli)
        nuovo_j[m] = pi[np.searchsorted(titoli, j[m])]
    cerca = t.astype(np.int64) * 100_000 + nuovo_j
    i = np.minimum(np.searchsorted(chiave, cerca), len(chiave) - 1); c_e = chiave[i] == cerca
    y = {}
    for H in (5, 21):
        orig = d.righe[f"y{H}"].to_numpy(float)
        y[H] = np.where(c_e, orig[i], np.nan)
    usc = {H: np.where(c_e, d.righe[f"usc{H}"].to_numpy()[i], -1) for H in (5, 21)}
    return y, usc


def un_giro(giro):
    primo_a_morire()
    t0 = time.time()
    d = allena.Dati()
    y, usc = permuta_obiettivi(d, giro)
    for H in (5, 21):
        d.righe[f"usc{H}"] = usc[H]
    cart = OUT / "giri" / f"g{giro:02d}"
    allena.procedimento(d, y, cart)
    s, _ = allena.unisci(d, cart)
    M = mercato(d)
    r = misure_conto(M, C.simula(M, s, "A"))
    r.update(tipo="riallenato", giro=giro, minuti=(time.time() - t0) / 60)
    (OUT / "giri" / f"g{giro:02d}.json").write_text(json.dumps(r))
    shutil.rmtree(cart)


def procedimento_vero(d):
    diario("passo 1: procedimento vero")
    y = {H: d.righe[f"y{H}"].to_numpy(float) for H in (5, 21)}
    secondi = allena.procedimento(d, y, OUT / "vero", diario=diario)
    t0 = time.time(); s, parti = allena.unisci(d, OUT / "vero")
    f = OUT / "giri.json"
    if not f.exists():
        totale = secondi + time.time() - t0
        n = 40 if totale <= 20 * 60 else 20
        f.write_text(json.dumps(dict(secondi_procedimento=totale, giri=n, deciso=time.strftime("%F %T UTC", time.gmtime()))))
        diario(f"procedimento intero: {totale / 60:.1f} minuti -> {n} giri riallenati (deciso prima di ogni rendimento)")
    return s, parti


def conti(d, M, s, parti):
    diario("passo 2: conti A, B, C e informazioni")
    from stock.ricerca.contanti import contanti_giornalieri
    versioni = [("A", "A", {}), ("B", "B", {}), ("C", "C", {})]
    info = [("A prestito zero", "A", dict(prestito=0.0)), ("A prestito 15%", "A", dict(prestito=0.15)),
            ("A senza difficili da prestare", "A", dict(senza_difficili=True)), ("A spese zero in asta", "A", dict(scarto=0.0)),
            ("A spese 0,10%", "A", dict(scarto=0.001)), ("C debito compensato dal ricavato", "C", dict(compensato=True))]
    serie = {}; tutto = {}
    for nome, v, kw in versioni + info:
        ris = C.simula(M, s, v, registro=nome in ("A", "B", "C"), **kw)
        tutto[nome] = dict(versione=v, informazione=nome not in ("A", "B", "C"), **misure_conto(M, ris), **ris["st"])
        serie[nome] = ris["rend"]
        if nome == "A":
            ris["posizioni"].to_csv(QUI / "operazioni_A.csv.gz", index=False)
            np.save(OUT / "pnl_A.npy", ris["pnl_j"])
    idx = serie["A"].index
    tab = pd.DataFrame(serie, index=idx)
    tab.insert(3, "SPY", pd.Series(M.spy_r, index=M.cal).reindex(idx)); tab.insert(4, "contanti", contanti_giornalieri(idx))
    tab.rename_axis("data").to_csv(QUI / "serie_giornaliere.csv")
    (OUT / "conti.json").write_text(json.dumps(tutto, default=float))
    f = QUI / "varianti.csv"
    righe = pd.DataFrame([dict(quando=time.strftime("%F %T UTC", time.gmtime()), nome=n, tipo="informazione" if x["informazione"] else "versione",
                               annuo=x["annuo"], discesa=x["discesa"], sharpe=x["sharpe"], spy_annuo=x["spy_annuo"], spy_discesa=x["spy_discesa"],
                               aperture=x["aperture"], ricambio=x["ricambio_annuo"]) for n, x in tutto.items()])
    righe.to_csv(f, mode="a", header=not f.exists(), index=False)
    out = d.righe[["t", "j", "data", "simbolo"]].copy()
    for k, v in parti.items():
        out[k] = v.astype(np.float32)
    out[d.anno_esec >= 2019].to_parquet(OUT / "punteggi.parquet", index=False)


def scrivi_nulli(r):
    pd.DataFrame([r])[["tipo", "giro", "annuo", "discesa", "sharpe", "spy_annuo", "spy_discesa", "batte_spy", "ricambio", "minuti"]].to_csv(
        NULLI, mode="a", header=not NULLI.exists(), index=False)


def fatti(tipo):
    if not NULLI.exists():
        return set()
    n = pd.read_csv(NULLI)
    return set(n.giro[n.tipo == tipo])


def mescolati(d, M, s):
    diario(f"passo 3: {N_MESCOLATI} giri con i punteggi rimescolati")
    gia = fatti("mescolato")
    t, j = d.t, d.righe.j.to_numpy(); blocco = t // 21
    usate = np.isfinite(s)
    blocchi = [np.flatnonzero(usate & (blocco == b)) for b in np.unique(blocco[usate])]
    giorni = [[idx[t[idx] == q] for q in np.unique(t[idx])] for idx in blocchi]
    chiave = np.zeros(int(j.max()) + 1)
    for giro in range(1, N_MESCOLATI + 1):
        if giro in gia:
            continue
        t0 = time.time()
        rng = np.random.default_rng(368000 + giro)
        nuovo = np.full(len(s), np.nan)
        for idx, gg in zip(blocchi, giorni):
            titoli = np.unique(j[idx]); chiave[titoli] = rng.permutation(len(titoli))
            for righe in gg:
                nuovo[righe] = s[righe[np.argsort(chiave[j[righe]])]]
        r = misure_conto(M, C.simula(M, nuovo, "A"))
        r.update(tipo="mescolato", giro=giro, minuti=(time.time() - t0) / 60)
        scrivi_nulli(r)
        if giro % 100 == 0:
            diario(f"  rimescolati {giro}/{N_MESCOLATI}")


def senza_D(d, parti):
    diario("passo 4: procedimento senza le misure D (solo correlazione)")
    cols = np.ones(480, bool); cols[allena.D_COL] = False
    y = {H: d.righe[f"y{H}"].to_numpy(float) for H in (5, 21)}
    allena.procedimento(d, y, OUT / "senzaD", cols=cols, diario=diario)
    _, p2 = allena.unisci(d, OUT / "senzaD")
    pd.DataFrame(allena.correlazioni(d, parti, "tutte") + allena.correlazioni(d, p2, "senza D")).to_csv(QUI / "ic.csv", index=False)


def altra_finita():
    try:
        righe = [r.strip().lstrip("*# ") for r in ALTRA.read_text().splitlines()]
        return any(r.startswith("CALCOLO FINITO") or (r[:1].isdigit() and r.rstrip(".").endswith("CALCOLO FINITO")) for r in righe)
    except OSError:
        return False


def memoria_libera_gb():
    for riga in Path("/proc/meminfo").read_text().splitlines():
        if riga.startswith("MemAvailable"):
            return int(riga.split()[1]) / 1e6
    return 0.0


def riallenati():
    n = json.loads((OUT / "giri.json").read_text())["giri"]
    diario(f"passo 5: {n} giri riallenati contro il caso")
    (OUT / "giri").mkdir(exist_ok=True)
    da_fare = [g for g in range(1, n + 1) if g not in fatti("riallenato")]
    attivi = {}; tentativi = {}
    while da_fare or attivi:
        posti = 2 if altra_finita() and (len(attivi) == 0 or memoria_libera_gb() > 5) else 1
        while da_fare and len(attivi) < posti and (attivi or memoria_libera_gb() > 3.5):
            g = da_fare.pop(0)
            if not (OUT / "giri" / f"g{g:02d}.json").exists():
                log = open(OUT / "giri" / f"g{g:02d}.log", "w")
                attivi[g] = subprocess.Popen([sys.executable, str(Path(__file__)), "giro", str(g)], stdout=log, stderr=subprocess.STDOUT)
                diario(f"  giro {g} partito (insieme: {len(attivi)})")
            else:
                attivi[g] = None
        time.sleep(15)
        for g, p in list(attivi.items()):
            if p is not None and p.poll() is None:
                continue
            del attivi[g]
            f = OUT / "giri" / f"g{g:02d}.json"
            if f.exists():
                r = json.loads(f.read_text()); scrivi_nulli(r); diario(f"  giro {g} finito in {r['minuti']:.0f} minuti")
            else:
                tentativi[g] = tentativi.get(g, 0) + 1
                diario(f"  giro {g} fallito (uscita {p.returncode}), tentativo {tentativi[g]}")
                if tentativi[g] >= 5:
                    raise RuntimeError(f"giro {g} fallito 5 volte")
                da_fare.insert(0, g)
                time.sleep(120)


def main():
    primo_a_morire()
    diario(f"programma partito, numero {os.getpid()}")
    d = allena.Dati()
    s, parti = procedimento_vero(d)
    diario(f"memoria massima fin qui {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB")
    M = mercato(d)
    if not (OUT / "conti.json").exists():
        conti(d, M, s, parti)
    mescolati(d, M, s)
    if not (QUI / "ic.csv").exists():
        senza_D(d, parti)
    del d, M, s, parti
    riallenati()
    diario("passo 6: esame")
    subprocess.run([sys.executable, str(QUI / "giudica.py")], check=True, stdout=subprocess.DEVNULL)
    diario("fatto l'esame, risultati in esito.json")
    with open(DIARIO, "a") as f:
        f.write("CALCOLO FINITO\n")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "giro":
        un_giro(int(sys.argv[2]))
    else:
        try:
            main()
        except Exception:
            diario("ERRORE: " + traceback.format_exc().replace("\n", " | "))
            f = QUI / "varianti.csv"
            if not f.exists():
                f.write_text("quando,nome,tipo,annuo,discesa,sharpe,spy_annuo,spy_discesa,aperture,ricambio\n")
            with open(f, "a") as h:
                h.write(time.strftime("%F %T UTC", time.gmtime()) + ",programma interrotto (vedi SCARICO.md),errore,,,,,,,\n")
            raise
