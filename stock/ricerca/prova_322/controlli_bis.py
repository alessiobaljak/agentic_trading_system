"""Prova 322, controlli rifatti sui soli articoli di nasdaq.com (Nota della sessione). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_322.controlli_bis legami | scegli | testo | verifica | controllo3
Lavora in dati/p322/nasdaq (notizie filtrate, coppie); l'universo e' quello gia' fatto. Gli esiti di prima restano in controllo*_prima."""
import sys, shutil
import pandas as pd
from stock.ricerca.prova_322 import dati as D, controlli as C

VECCHIA = D.P
P = VECCHIA / "nasdaq"


def prepara():
    P.mkdir(parents=True, exist_ok=True)
    for a in ("controllo1.csv", "controllo2.csv", "controllo3.json"):
        prima = D.QUI / a.replace(".", "_prima.")
        if not prima.exists():
            shutil.copy(D.QUI / a, prima)
    buoni = set()
    for x in pd.read_csv(D.NOTIZIE, usecols=["Url"], dtype=str, chunksize=1_000_000):
        u = x.Url.dropna()
        u = u[u.str.match(r"(?i)^(?:https?://)?(?:www\.)?nasdaq\.com/")]
        buoni.update(pd.util.hash_pandas_object(u, index=False).to_numpy().tolist())
    n = pd.read_parquet(VECCHIA / "notizie.parquet")
    m = n[n.url.isin(buoni)]
    m.to_parquet(P / "notizie.parquet", index=False, compression="zstd")
    shutil.copy(VECCHIA / "universo.parquet", P / "universo.parquet")
    k = m.groupby("url").sim.size()
    print("righe articolo-simbolo", len(m), "di", len(n), "articoli con 2-5 simboli", int(k.between(2, 5).sum()))


if __name__ == "__main__":
    D.P = P; C.P = P; C.TMP = P / "tmp"; C.SEME = 3222
    if sys.argv[1] == "legami":
        prepara(); D.legami()
    else:
        {"scegli": C.scegli, "testo": C.testo, "verifica": C.verifica, "controllo3": C.controllo3}[sys.argv[1]]()
