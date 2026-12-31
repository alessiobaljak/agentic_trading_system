"""Prova 284: controlli prima dei rendimenti. Uso: python3 -m stock.ricerca.prova_284.controlli fuso | casi [seme] [etichetta] | soglia | usciti"""
import random, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_284")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p284"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def sec(url, **kw):
    while True:
        r = requests.get(url, headers=UA, timeout=60, **kw)
        time.sleep(2)
        if r.status_code in (429, 403):
            print("troppe richieste, aspetto 10 minuti", flush=True); time.sleep(600); continue
        r.raise_for_status()
        return r


def fuso():
    C = pd.read_parquet(D / "comunicati.parquet")
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet").set_index("acc")
    random.seed(284)
    R = []
    for k, i in enumerate(random.sample(range(len(C)), 10)):
        x = C.iloc[i]
        a = x.acc.replace("-", "")
        t = sec(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{a}/{x.acc}-index.htm").text
        pag = re.search(r'Accepted</div>\s*<div class="info">([\d\- :]+)<', t).group(1)
        ny = x.ora_ny.strftime("%Y-%m-%d %H:%M:%S")
        R.append((x.simbolo, x.acc, str(d.utc.loc[[x.acc]].iloc[0]), ny, pag, ny == pag, str(x.r0.date())))
    R = pd.DataFrame(R, columns=["simbolo", "deposito", "ora_del_file", "new_york_calcolata", "pagina_SEC", "uguale", "R0"])
    R.to_csv(QUI / "controllo_fuso.csv", index=False)
    print("uguali", int(R.uguale.sum()), "su", len(R))


def casi(seme, etichetta):
    C = pd.read_parquet(D / "comunicati.parquet")
    v = C[C.S.notna()]
    alto = v[v.alto]
    primi = v.sort_values("S", ascending=False).head(20)
    caso = alto.sample(20, random_state=int(seme))
    n = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    R = []
    for gruppo, x in (("primi", primi), ("caso", caso)):
        for r in x.itertuples():
            R.append(f"{gruppo} {r.simbolo} {n.get(r.simbolo, '')[:28]} | {r.giorno.date()} S {r.S:.3f} sbc {r.sbc/1e6:.1f}M [{r.modo}: anno {r.anno/1e6:.1f} al {str(r.anno_fine)[:10]}, prog {r.prog/1e6:.1f} - prima {r.prog_prima/1e6:.1f}] "
                     f"| azioni {r.azioni/1e6:.1f}M ({r.fonte[:5]} {str(r.azioni_data)[:10]}) media {r.media_pesata/1e6:.1f}M prezzo {r.c_r:.2f} valore {r.azioni*r.c_r/1e9:.2f}mld cik {r.cik}")
    (QUI / f"casi_{etichetta}.txt").write_text("\n".join(R) + "\n")
    print("scritti", len(R))


def soglia():
    C = pd.read_parquet(D / "comunicati.parquet")
    q = C[(C.trim == "2019Q2") & C.S.notna()]
    p = C[(C.trim == "2019Q1") & C.S.notna()]
    s = np.sort(p.S.to_numpy())
    h = 0.8 * (len(s) - 1); k = int(h)
    a_mano = s[k] + (h - k) * (s[k + 1] - s[k])
    print("comunicati 2019Q1", len(s), "dal", p.giorno.min().date(), "al", p.giorno.max().date())
    print(f"posto {k} e {k+1}: {s[k]:.6f} {s[k+1]:.6f} -> a mano {a_mano:.6f}; usata nel 2019Q2 {q.soglia.iloc[0]:.6f}, valori distinti {q.soglia.nunique()}")
    print("primo giorno 2019Q2", q.giorno.min().date(), "> ultimo giorno usato", p.giorno.max().date(), q.giorno.min() > p.giorno.max())


def frazionamenti():
    """Solo per informare: quanti del quinto alto hanno un salto fra prezzo vero e corretto fra la data del numero di azioni e il comunicato."""
    C = pd.read_parquet(D / "comunicati.parquet")
    a = C[C.alto].copy()
    B = pd.read_parquet(DATI / "barre_complete.parquet", columns=["col", "data", "c_a", "c_r"])
    B = B[B.col.isin(set(a.col))]
    B["f"] = B.c_r / B.c_a
    F = B.pivot(index="data", columns="col", values="f").ffill().bfill()
    R = []
    for r in a.itertuples():
        x = F[r.col]
        prima = x[:r.azioni_data]
        R.append((prima.iloc[-1] if len(prima) else x.iloc[0]) / x[:r.prima].iloc[-1])
    a["salto"] = R
    s = a[(a.salto > 1.4) | (a.salto < 0.72)]
    s[["simbolo", "giorno", "S", "salto", "azioni", "c_r"]].to_csv(QUI / "salti_nel_quinto_alto.csv", index=False)
    print("quinto alto", len(a), "con un salto oltre 1,4 volte fra data del numero di azioni e comunicato:", len(s), "| frazionamenti (>1,4):", int((s.salto > 1.4).sum()), "raggruppamenti (<0,72):", int((s.salto < 0.72).sum()))


def usciti():
    C = pd.read_parquet(D / "comunicati.parquet")
    u = pd.read_parquet(DATI / "barre_complete.parquet", columns=["col", "data"]).groupby("col").data.max()
    a = C[C.alto]
    via = u.reindex(a.col).to_numpy() < np.datetime64("2024-12-20")
    print("comunicati nel quinto alto", len(a), "di società la cui serie finisce prima del 20/12/2024:", int(via.sum()), "| titoli", a.col.nunique(), "usciti", a.col[via].nunique())


if __name__ == "__main__":
    {"fuso": fuso, "casi": lambda: casi(*sys.argv[2:4]), "soglia": soglia, "usciti": usciti, "frazionamenti": frazionamenti}[sys.argv[1]]()
