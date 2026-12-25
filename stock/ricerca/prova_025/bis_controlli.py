"""Prova 25 bis: controlli 2 (50 documenti riscaricati) e 3 (20 ore di accettazione). Al massimo 3 richieste al secondo alla SEC.
Uso: python3 -m stock.ricerca.prova_025.bis_controlli campione | ore"""
import glob, random, re, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca import scarica_bilanci as S, estrai_voci as V

QUI = Path(__file__).parent; RIS = QUI / "risultati_bis"; DATI = QUI.parent / "dati"; NY = "America/New_York"


def documenti():
    d = pd.concat([pd.read_parquet(f, columns=["cik", "acc", "utc", "parte", "n"]) for f in sorted(glob.glob(str(DATI / "bilanci2" / "pezzo_*.parquet")))])
    return d


def prendi(url):
    for k in range(5):
        time.sleep(0.35)
        r = requests.get(url, headers=S.UA, timeout=90)
        if r.status_code == 200: return r.text
        time.sleep(5 * 2 ** k)
    raise RuntimeError(f"{r.status_code} {url}")


def campione():
    """Dal testo ripulito salvato (dati/bilanci_testi), senza richieste alla SEC. Stesso seme, stessi 50 documenti del primo giro."""
    d = documenti(); n = d[d.parte == "R"].set_index("acc").n
    accs = sorted(d.acc.unique()); random.seed(25); scelti = random.sample(accs, 50)
    x = pd.concat([v[v.acc.isin(scelti)] for v in (pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "bilanci_testi" / "testi_*.parquet"))))]).drop_duplicates("acc").set_index("acc")
    out, T = [], []
    for i, a in enumerate(scelti):
        r = x.loc[a]; p = V.voce(r.testo, "R"); k, c = S.conta(p)
        out.append({"i": i, "cik": int(r.cik), "acc": a, "utc": str(r.utc), "n_salvato": int(n[a]), "n_rifatto": int(c.sum())})
        T.append(f"### {i} cik {r.cik} {str(r.utc)[:10]} parole {int(c.sum())}\n" + (f"INIZIO: {p[:200]}\nFINE: {p[-200:]}\n" if p else "VOCE NON TROVATA\n"))
    RIS.mkdir(exist_ok=True); pd.DataFrame(out).to_csv(RIS / "controllo2_campione.csv", index=False)
    (RIS / "controllo2_campione_testi.txt").write_text("\n".join(T), encoding="utf-8")
    r = pd.DataFrame(out); print("uguali al salvato", int((r.n_salvato == r.n_rifatto).sum()), "su", len(r), "non trovate", int((r.n_rifatto == 0).sum()))


def campione2014():
    """10 documenti del 2014 a caso (seme 2014), dal testo salvato."""
    x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "bilanci_testi_2014" / "testi_*.parquet")))]).drop_duplicates("acc").set_index("acc")
    random.seed(2014); scelti = random.sample(sorted(x.index), 10); T = []
    for i, a in enumerate(scelti):
        r = x.loc[a]; p = V.voce(r.testo, "R"); k, c = S.conta(p)
        T.append(f"### {i} cik {r.cik} {str(r.utc)[:10]} parole {int(c.sum())} acc {a}\n" + (f"INIZIO: {p[:200]}\nFINE: {p[-200:]}\n" if p else "VOCE NON TROVATA\n"))
    (RIS / "controllo2_2014_testi.txt").write_text("\n".join(T), encoding="utf-8"); print("documenti 2014", len(x), "\n".join(T))


def ore():
    d = documenti(); d = d[d.parte == "T"].sort_values("acc"); random.seed(25); R = []
    for i in random.sample(range(len(d)), 20):
        x = d.iloc[i]; a = x.acc.replace("-", "")
        pag = re.search(r'Accepted</div>\s*<div class="info">([\d\- :]+)<', prendi(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{a}/{x.acc}-index.htm")).group(1)
        ny = x.utc.tz_localize("UTC").tz_convert(NY).strftime("%Y-%m-%d %H:%M:%S"); R.append((x.cik, x.acc, str(x.utc), ny, pag, ny == pag))
    R = pd.DataFrame(R, columns=["cik", "acc", "file_utc", "file_new_york", "pagina_accepted", "uguale"]); RIS.mkdir(exist_ok=True); R.to_csv(RIS / "controllo_ore.csv", index=False)
    print("ore uguali", int(R.uguale.sum()), "su 20"); print(R[~R.uguale].to_string(index=False))
    print("file di errore:", glob.glob(str(DATI / "bilanci2" / "errori_*.csv")))


if __name__ == "__main__": {"campione": campione, "campione2014": campione2014, "ore": ore}[sys.argv[1]]()
