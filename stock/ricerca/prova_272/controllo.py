"""Primo passo, prima di ogni rendimento: titoli con le barre necessarie mese per mese, usciti dalla borsa, e 20 giorni rovesciati contro l'asta.
Uso: python3 -m stock.ricerca.prova_272.controllo"""
import os, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_272.dati import tavole, universo, C
from stock.ricerca.prova_272.aste_scarica import prezzi


def main():
    T, nome, cal = tavole()
    U, rov = universo(T, nome)
    U.to_parquet(C / "universo.parquet")
    Cc = T["c_a"]; K = Cc.index; mese = K.to_period("M")
    fine = {c: Cc[c].last_valid_index() for c in U.col.unique()}
    U["uscito"] = [fine[c] < pd.Timestamp("2024-12-24") for c in U.col]
    con = (Cc.notna().astype(int).groupby(mese).sum() > 0).astype(int).cumsum()
    ultimi = pd.Series(K, index=K).groupby(mese).max()
    righe = []
    for m, x in U.groupby("mese"):
        p = pd.Period(m, "M"); g = ultimi[p]
        righe.append((m, int(((T["c_r"].loc[g] >= 5) & (con.loc[p] >= 13)).sum()), len(x), int(x.seg.notna().sum()), int(x.uscito.sum())))
    d = pd.DataFrame(righe, columns=["mese", "con_barre_e_prezzo_nel_pannello_ridotto", "universo", "con_segnale", "di_societa_uscite"])
    d.to_csv(C / "conteggi_mese.csv", index=False)
    d["anno"] = d.mese.str[:4]
    print(d.groupby("anno")[["universo", "con_segnale", "di_societa_uscite"]].mean().round(0).astype(int).T.to_string())
    print("minimo con segnale", d.con_segnale.min(), "| uscite nell'universo: min", d.di_societa_uscite.min(), "max", d.di_societa_uscite.max(), "| titoli diversi", U.col.nunique(), "di cui usciti", U[U.uscito].col.nunique())
    print("quota di giorni rovesciati nell'universo", round(float(U.F.mean()), 3))
    # 20 giorni rovesciati a caso fra i titoli dell'universo del loro mese
    coppie = []
    for m, x in U.groupby("mese"):
        r = rov.loc[mese == pd.Period(m, "M"), list(x.col)]
        s = r.stack(); coppie += list(s[s].index)
    rng = np.random.default_rng(272)
    scelti = [coppie[i] for i in rng.choice(len(coppie), 20, replace=False)]
    servono = {}
    for g, c in scelti:
        servono.setdefault(g, []).append(c)
    E = prezzi(servono, T, nome)
    prima = Cc.ffill().shift(1)
    out = []
    for g, c in sorted(scelti):
        ap, barra, fonte = E[g, c]
        k = Cc.at[g, c] / T["c_r"].at[g, c]
        nb = T["o_a"].at[g, c] / prima.at[g, c] - 1
        na = ap * k / prima.at[g, c] - 1 if ap > 0 else np.nan
        out.append((str(g.date()), c, round(float(nb), 5), round(float(na), 5) if ap > 0 else None, fonte))
    o = pd.DataFrame(out, columns=["giorno", "col", "notte_barra", "notte_asta", "fonte"])
    o.to_csv(C / "venti_rovesciati.csv", index=False)
    print("giorni rovesciati in tutto", len(coppie), "| 20 a caso: con asta", int(o.notte_asta.notna().sum()), "| segno cambiato", int((o.notte_asta <= 0).sum()), "| senza asta", int(o.notte_asta.isna().sum()))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
