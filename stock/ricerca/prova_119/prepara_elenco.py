"""Prova 119: scrive elenco.csv (prima di ogni calcolo). NON calcola rendimenti: legge solo i nomi di file e colonne di
prova_076/universo.csv, la tabella di CHIUSO_TUTTE.md e i nomi delle varianti di prove 86-118 (scelte a mano qui sotto, per regola scritta in REGOLE.md).
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_119.prepara_elenco"""
import csv
import glob
import os
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
QUI = Path(__file__).parent
u = list(csv.DictReader(open(R / "prova_076/universo.csv")))
tab = []
for l in open(R / "CHIUSO_TUTTE.md"):
    m = re.match(r"\| (\S+) \| (.+?) \|$", l.strip())
    if m and m.group(1) not in ("Prova", "SPY"):
        tab.append((m.group(1), m.group(2)))

def pid(p):
    return p if ("->" in p or not p.isdigit()) else f"{int(p):03d}"

TIPO_CORRETTO = {  # nota «Controllo dei tipi» di ELENCO_PROVE.md e CHIUSO_TUTTE.md (17 dicembre)
    "020": "C0", "028": "C0", "054": "E", "057": "E",
    "063": "C1", "064": "C1", "066": "C1", "067": "C1",
    "017": "C0", "034": "C0", "035": "C0", "036": "C0", "040": "C0", "041": "C0", "042": "C0", "049": "C0", "050": "C0",
    "053": "C0", "055": "C0", "056": "C0", "058": "C0",
    "060": "C1", "062": "C1", "065": "C1", "069": "C1", "071": "C1", "074": "C1", "075": "C1",
    "078": "C1", "080": "C1", "081": "C1", "082": "C1", "083": "C1", "084": "C1", "085": "C1",
    "013": "E", "027": "E", "061": "E", "073": "E",
}
GIORNATA = {"008", "014", "019", "037", "038", "054", "057", "068", "089", "100"}   # nessuna posizione a fine seduta (titolo della prova)
ESCLUSE = {"076": "miscela di serie già nell'elenco (66, 67) rifatta dopo i tipi: non è una serie nuova",
           "077": "nessuna serie giornaliera salvata", "079": "nessuna serie giornaliera salvata"}
righe = []
for p, v in tab:
    if p in ("76", "77", "79"):
        continue
    if "·" not in v:
        continue
    f, c = [x.strip() for x in v.split("·", 1)]
    c0 = c.split(" (")[0]
    base = lambda r: re.sub(r"\.csv(\.gz)?$", "", os.path.basename(r["file"]))
    cand = [r for r in u if r["prova"] == pid(p) and base(r) == f and r["colonna"] == c0] or \
           [r for r in u if r["prova"] == pid(p) and base(r) == f and c0 in r["colonna"]]
    if not cand and pid(p) in ("078", "080", "081", "082", "083", "084", "085"):
        d = f"prova_{int(p):03d}/risultati"
        gf = glob.glob(str(R / d / f"{f}.csv"))
        righe.append(dict(prova=pid(p), file=f"{d}/{f}.csv", colonna=c0, tipo=TIPO_CORRETTO.get(pid(p), "C1"),
                          orizzonte="notte", stato="risolta (file della prova, non nell'universo)", n_candidate=1, fonte="CHIUSO_TUTTE.md"))
        continue
    tipo = TIPO_CORRETTO.get(pid(p)) or (cand[0]["tipo"] if cand else "?")
    righe.append(dict(prova=pid(p), file=cand[0]["file"] if cand else "?", colonna=cand[0]["colonna"] if len(cand) == 1 else c0,
                      tipo=tipo, orizzonte="giornata" if pid(p) in GIORNATA else "notte",
                      stato="risolta" if len(cand) == 1 else f"da risolvere: Sharpe massimo 2016-2024 fra {len(cand)} colonne che iniziano con la chiave (regola di CHIUSO_TUTTE.md, programma chiuso_scegli_a.py)",
                      n_candidate=len(cand), fonte="CHIUSO_TUTTE.md"))

# prove dalla 86 in poi: variante con lo Sharpe più alto del 2016-2024 nel loro varianti.csv, escluse le varianti «controllo a caso»,
# «placebo» e «contrario» scritte come controlli. Scelte fatte il 21/12 leggendo solo varianti.csv (nessun calcolo nuovo).
N86 = [  # prova, file, colonna, tipo, orizzonte, nota
 ("086", "prova_086/risultati/rendimenti_giornalieri.csv", "V4", "C1", "notte", "SPY quote 1,0/0,5 fra prima e seconda metà del mese; V4 0,784"),
 ("087", "prova_087/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V1", "E", "notte", "lungo il quinto, corto SPY; V1 -0,12"),
 ("088", "prova_088/risultati/rendimenti_giornalieri.csv", "V3_sul_conto", "E", "notte", "tipo E fissato in CHIUSO_TUTTE.md (nonostante il nome della colonna); V3 1,00"),
 ("089", "RIFARE: prova_089/chiuso_2025_2026.py (carica_minuti QQQ, esegui, serie_netta, variante 2)", "netto", "E", "giornata", "fissata in CHIUSO_TUTTE.md: V2 (QQQ). La serie giornaliera di V2 NON è salvata (nota di prova_089/risultati/chiuso_2025_2026.csv): si rifà col codice della 089; deve tornare a 0,93 del 2016-2024 (controllo di quadratura); se non torna, la 089 è esclusa e si scrive"),
 ("090", "prova_090/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V3", "E", "notte", "V3 0,13"),
 ("091", "prova_091/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V1", "E", "notte", "fissata in CHIUSO_TUTTE.md: V1 0,76"),
 ("092", "prova_092/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V2", "E", "notte", "momento dosato, in pari; V2 0,44"),
 ("093", "prova_093/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V2", "E", "notte", "V2 -0,59 (migliore delle non di controllo)"),
 ("094", "prova_094/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V4", "E", "notte", "V4 0,02"),
 ("095", "prova_095/risultati/rendimenti_giornalieri.csv", "V1_sul_conto", "C1", "notte", "V6 è il controllo a caso: si prende V1 0,603 (ha leva interna alla volatilità: da leggere in REGOLE.md della 95)"),
 ("096", "prova_096/risultati/rendimenti_giornalieri.csv", "V4", "C0", "notte", "fissata in CHIUSO_TUTTE.md"),
 ("097", "prova_097/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V5", "E", "notte", "V5 -8,97 (bocciata dai costi): inclusa per regola"),
 ("098", "prova_098/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V2", "E", "notte", "V2 0,66"),
 ("099", "prova_099/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V2", "E", "notte", "V2 0,66"),
 ("100", "prova_100/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V2", "E", "giornata", "V2 -0,05 (bocciata dai costi)"),
 ("101", "prova_101/risultati/rendimenti_giornalieri.csv", "V5", "C0", "notte", "EEM se il dollaro scende; V5 0,419 (V6 controllo escluso)"),
 ("102", "prova_102/risultati/rendimenti_giornalieri.csv", "V5", "C0", "notte", "V5 0,63"),
 ("103", "prova_103/risultati/rendimenti_giornalieri.csv", "V4", "C0", "notte", "V4 0,05"),
 ("104", "prova_104/risultati/rendimenti_giornalieri.csv", "V2_sul_conto", "C0", "notte", "V2 0,57"),
 ("105", "prova_105/risultati/rendimenti_giornalieri.csv", "V4", "C0", "notte", "V4 0,62"),
 ("106", "prova_106/risultati/rendimenti_giornalieri.csv", "V2", "C0", "notte", "V2 0,707 (V6 controllo escluso); il file ha righe doppie di varianti.csv: si usa il file rendimenti_giornalieri.csv"),
 ("108", "prova_108/risultati/rendimenti_giornalieri.csv", "V6", "C0", "notte", "fissata in CHIUSO_TUTTE.md: SPY sopra la media a 200 giorni, senza leva"),
 ("110", "prova_110/risultati/serie_giornaliere_2016_2024.csv.gz", "V4", "C0", "notte", "fuori dalla borsa se il debito di margine sale oltre +40%; V4 0,72"),
 ("111", "prova_111/risultati/serie_V3.csv", "rendimento_netto", "C1", "notte", "V3 0,73"),
 ("112", "prova_112/risultati/rendimenti_giornalieri.csv", "oltre_contanti_V4", "E", "notte", "V4 0,33"),
 ("113", "prova_113/risultati/rendimenti_giornalieri.csv", "V6", "C0", "notte", "fissata in CHIUSO_TUTTE.md"),
 ("114", "prova_114/risultati/conto_V4.csv", "rendimento_conto", "C1", "notte", "V4 0,03 (nuove quotate, lungo)"),
 ("115", "prova_115/risultati/serie_V5.csv", "rendimento", "C1", "notte", "V5 0,09 (IEF dopo le aste)"),
 ("116", "prova_116/risultati/rendimenti_giornalieri.csv", "V5", "C0", "notte", "fissata in CHIUSO_TUTTE.md; la serie ha già il prestito al 3% oltre il 100%: si toglie e si rimette al 6,75% come nella 118"),
 ("117", "prova_117/risultati/serie_V2.csv", "netto", "E", "notte", "la 13 neutra per settore a 2 cifre (V2 1,218 nella lettura corretta); V6 1,427 è il controllo a settori mescolati: escluso"),
]
for p, f, c, t, o, n in N86:
    righe.append(dict(prova=p, file=f, colonna=c, tipo=t, orizzonte=o, stato="scelta il 21/12 (tipo e colonna da confermare sul file, vedi REGOLE.md passo 0)", n_candidate=1, fonte=n))
campi = ["prova", "file", "colonna", "tipo", "orizzonte", "stato", "n_candidate", "fonte"]
with open(QUI / "elenco.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=campi); w.writeheader(); w.writerows(righe)
print(len(righe), "righe;", sum(1 for r in righe if r["file"] == "?"), "senza file")
