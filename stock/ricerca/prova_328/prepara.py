"""Prova 328: universo, scelte e tavole dei prezzi. Nessun rendimento della strategia.
Uso: python3 -m stock.ricerca.prova_328.prepara"""
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from stock.ricerca import vault
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.prova_282.universo import classifica          # codice riusato
from stock.ricerca.prova_328.comune import DATI, D, QUI, FINE, ANNI, sedute


def carica():
    t = pq.read_table(DATI / "barre_tutte.parquet", read_dictionary=["col", "simbolo"])
    b = t.to_pandas()
    del t
    return b[(b.dollari > 0) & (b.data <= FINE)].reset_index(drop=True)


def main():
    K = sedute()
    b = carica()
    colonne = b.col.cat.categories
    pos = K.get_indexer(b.data)
    assert (pos >= 0).all(), "giorni fuori dal calendario"
    j = b.col.cat.codes.to_numpy()
    M = {}
    for n in ("o_a", "c_a", "c_r", "dollari"):
        M[n] = np.full((len(K), len(colonne)), np.nan, "float64")
        M[n][pos, j] = b[n].to_numpy()
    simbolo = np.empty(len(colonne), object)
    simbolo[j] = b.simbolo.astype(str).to_numpy()
    del b
    # rettifiche degli scorpori sbagliati, serie per serie col simbolo
    R = pd.read_csv(ELENCO, keep_default_na=False)
    fatte = 0
    for s in sorted(set(R.simbolo)):
        for c in np.nonzero(simbolo == {"UTX": "RTX"}.get(s, s))[0]:
            C = pd.DataFrame({s: M["c_a"][:, c]}, index=K)
            O = pd.DataFrame({s: M["o_a"][:, c]}, index=K)
            C2 = correggi(C, O)[0]
            fatte += int(not C2[s].equals(C[s]))
            M["c_a"][:, c] = C2[s].to_numpy()
    print("serie rettificate", fatte)

    mese = K.to_period("M")
    ultima = {p: int(np.nonzero(mese == p)[0].max()) for p in mese.unique()}
    prima = {p: int(np.nonzero(mese == p)[0].min()) for p in mese.unique()}
    date_segnale = []
    for a in ANNI:
        ott, nov, mag, giu, set_ = (pd.Period(f"{a}-{m:02d}", "M") for m in (10, 11, 5, 6, 9))
        date_segnale += [(a, "V1", ultima[ott] - 1, ultima[ott], ultima[nov]),
                         (a, "maggio", ultima[mag] - 1, ultima[mag], ultima[giu]),
                         (a, "V2", ultima[set_], prima[ott], ultima[ott] - 1)]
    dol = np.nan_to_num(M["dollari"])
    parti = []
    for a, cosa, g, e, u in date_segnale:
        med = dol[max(0, g - 59):g + 1].sum(0) / 60
        vivi = np.nonzero(~np.isnan(M["c_r"][g]) & (M["c_r"][g] >= 5) & (med > 0))[0]
        if a == 2016:
            base = M["c_a"][0, vivi]
        else:
            k = int(np.nonzero(K.year == a - 1)[0].max())
            base = pd.DataFrame(M["c_a"][k - 9:k + 1, vivi]).ffill().iloc[-1].to_numpy()
        x = pd.DataFrame(dict(anno=a, cosa=cosa, g=g, e=e, u=u, data=K[g], j=vivi, col=colonne[vivi], simbolo=simbolo[vivi],
                              med=med[vivi], c_r=M["c_r"][g, vivi], dollari=M["dollari"][g, vivi], ytd=M["c_a"][g, vivi] / base - 1))
        parti.append(x)
    u = pd.concat(parti, ignore_index=True)
    u = attacca_serie(u, L=pd.read_parquet(DATI / "legame_tutte.parquet"))
    u["motivo"] = classifica(u)
    u = u[u.motivo == ""].copy()
    u["_d"], u["_c"] = u.dollari.round(-2), u.c_r.round(3)
    u = u.sort_values(["anno", "cosa", "med", "col"], ascending=[True, True, False, True]).drop_duplicates(["anno", "cosa", "_d", "_c"])
    u["posto"] = u.groupby(["anno", "cosa"]).cumcount() + 1
    u = u[u.posto <= 1500].drop(columns=["_d", "_c", "motivo"])
    senza = u.ytd.isna().groupby([u.anno, u.cosa]).sum()
    u = u[u.ytd.notna()].reset_index(drop=True)
    u.to_parquet(D / "universo.parquet", index=False)
    quanti = {"V1": 40, "maggio": 40, "V2": 20}
    s = pd.concat([g.sort_values(["ytd", "col"]).head(quanti[c]) for (a, c), g in u.groupby(["anno", "cosa"])])
    s.to_parquet(D / "scelte.parquet", index=False)
    s[["anno", "cosa", "data", "simbolo", "col", "posto", "c_r", "ytd"]].to_csv(QUI / "scelte.csv", index=False)
    jj = np.sort(u.j.unique())
    np.savez_compressed(D / "tavole.npz", j=jj, c_a=M["c_a"][:, jj], c_r=M["c_r"][:, jj])
    n = u.groupby(["anno", "cosa"]).size()
    print("universo V1 per anno", n.xs("V1", level=1).to_dict())
    print("senza base di inizio anno (V1)", senza.xs("V1", level=1).to_dict())
    # controllo dei dati: salti giornalieri enormi nell'anno fra le scelte
    strani = []
    for x in s.itertuples():
        a0 = int(np.nonzero(K.year == x.anno)[0].min())
        c = pd.Series(M["c_a"][max(a0 - 1, 0):x.g + 1, x.j]).dropna()
        r = c.pct_change()
        if (r.abs() > 0.6).any():
            strani.append((x.anno, x.cosa, x.simbolo, round(float(r[r.abs().idxmax()]), 2), str(K[max(a0 - 1, 0) + r.abs().idxmax()].date())))
    pd.DataFrame(strani, columns=["anno", "cosa", "simbolo", "salto", "giorno"]).to_csv(QUI / "salti.csv", index=False)
    print("scelte con un salto oltre 60% in un giorno:", len(strani), "di", len(s))


if __name__ == "__main__":
    main()
