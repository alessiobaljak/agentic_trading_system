"""Prova 315: abbinamento datore di lavoro - societa per nome ripulito, segnale e scelta delle 50. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_315.abbina          (abbina e scrive conteggi)
     python3 -m stock.ricerca.prova_315.abbina casi N   (stampa i 100 casi da controllare, pagina N da 0 a 4)"""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_288.legami import nucleo, vecchio_nome          # codice riusato

QUI = Path(__file__).parent
D = DATI / "p315"
SEME = 315


def richieste(solo_pieno=False):
    """Posti certificati H-1B per anno fiscale e datore. solo_pieno: toglie le righe segnate non a tempo pieno (il file 2016 non lo dice)."""
    R = []
    for f in sorted(glob.glob(str(D / "*_Disclosure_Data_*.parquet"))):
        x = pd.read_parquet(f)
        if solo_pieno:
            x = x[x.pieno.isin(["Y", "YES", "1", ""])]
        R.append(x)
    d = pd.concat(R, ignore_index=True)
    d = d.drop_duplicates(["anno", "caso"], keep="last")
    d["posti"] = d.posti.fillna(0.0)
    return d.groupby(["anno", "datore"], as_index=False).posti.sum()


def nomi():
    N = {}
    b = pd.read_csv(D / "nomi_bilanci.csv")
    for c, n in zip(b.cik, b.name):
        N.setdefault(int(c), set()).add(nucleo(n))
    for x in (D / "nomi_sec.jsonl").read_text().splitlines():
        c, L = json.loads(x)
        N.setdefault(c, set()).update(nucleo(n) for n in L if n)
    return N


def abbina(solo_pieno=False):
    """Una riga per societa dell'universo e anno della scelta, con i posti (0 se non abbinata); e le coppie datore - societa."""
    U = pd.read_parquet(D / "universo.parquet")
    H = richieste(solo_pieno)
    N = nomi()
    chiave = {s: nucleo(s).replace(" ", "") for s in H.datore.dropna().unique()}
    vecchia = {s: vecchio_nome(s).replace(" ", "") for s in chiave}
    H["k"], H["kv"] = H.datore.map(chiave), H.datore.map(vecchia)
    tutte, coppie, doppi = [], [], 0
    for anno, u in U.groupby("anno"):
        h = H[H.anno == anno - 1]
        if h.empty:
            raise ValueError(f"manca l'anno fiscale {anno - 1}")
        m = {}
        for c in u.sort_values("dollari").cik:                    # a parita di nome vince la piu scambiata
            for n in N.get(int(c), ()):
                k = n.replace(" ", "")
                if len(k) >= 2:
                    doppi += int(k in m and m[k] != c)
                    m[k] = int(c)
        cik = h.k.map(m).fillna(h.kv.map(m))
        y = h.assign(cik=cik).dropna(subset=["cik"])
        y = y.assign(cik=y.cik.astype("int64"), scelta=anno)
        coppie.append(y[["scelta", "datore", "cik", "posti"]])
        p = y.groupby("cik").posti.sum()
        tutte.append(u.assign(posti=u.cik.map(p).fillna(0.0), totale_datori=len(h)))
    return pd.concat(tutte, ignore_index=True), pd.concat(coppie, ignore_index=True), doppi


def scegli(u, posti, k_max=50):
    """u: societa abbinate di un anno (col, attivo, settore); posti: vettore allineato. Rende le posizioni (in u) delle scelte."""
    q = posti / (u.attivo.to_numpy() / 1e6)
    alte = []
    for _, idx in u.groupby("settore", sort=True).indices.items():
        if len(idx) >= 5:
            o = idx[np.argsort(-q[idx], kind="stable")]
            alte.extend(o[: len(idx) // 5])
    alte = np.array(alte)
    return alte[np.argsort(-q[alte], kind="stable")][:k_max]


def abbinate(T):
    """{anno: tabella delle societa abbinate, ordinata per cik}."""
    T = T[T.posti > 0].copy()
    T["settore"] = T.sic.astype(str).str.zfill(4).str[:2]
    return {int(a): g.sort_values("cik").reset_index(drop=True) for a, g in T.groupby("scelta" if "scelta" in T else "anno")}


if __name__ == "__main__":
    T, C, doppi = abbina()
    if sys.argv[1:2] == ["casi"]:
        v = C.drop_duplicates(["datore", "cik"]).sort_values(["cik", "datore"]).reset_index(drop=True)
        s = v.sample(100, random_state=SEME).sort_values("datore").reset_index(drop=True)
        nom = T.drop_duplicates("cik").set_index("cik").nome
        s["societa"] = s.cik.map(nom)
        s[["datore", "cik", "societa"]].to_csv(QUI / "casi_100.csv", index=False)
        n = int(sys.argv[2]) * 20
        for i, r in s.iloc[n:n + 20].iterrows():
            print(i, str(r.datore)[:60], "->", str(r.societa)[:50])
    else:
        T.to_parquet(D / "segnale.parquet", index=False)
        C.to_parquet(D / "coppie.parquet", index=False)
        S = abbinate(T)
        print("abbinate per anno", {a: len(g) for a, g in S.items()})
        print("settori con almeno 5", {a: int((g.settore.value_counts() >= 5).sum()) for a, g in S.items()})
        print("scelte", {a: len(scegli(g, g.posti.to_numpy())) for a, g in S.items()})
        print("coppie distinte", len(C.drop_duplicates(["datore", "cik"])), "nomi contesi", doppi)
        q = C.groupby("scelta").posti.sum()
        H = richieste()
        print("quota dei posti di tutti i datori finiti in societa dell'universo", {int(a): round(float(q[a] / H[H.anno == a - 1].posti.sum()), 3) for a in q.index})
