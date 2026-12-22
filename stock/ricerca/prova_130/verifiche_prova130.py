"""Prova 130, primo passo obbligatorio: le fotografie sono state salvate nel loro giorno, senza riscritture dopo?
Legge solo date, ore dei salvataggi e conteggi di righe (nessun prezzo, nessun rendimento).
Serve il clone dell'archivio in dati/earnings (dolt clone post-no-preference/earnings) e lo strumento in dati/strumento.
Lanciare:  python3 /home/user/agentic_trading_system/stock/ricerca/prova_130/verifiche_prova130.py
"""
from __future__ import annotations
import io, os, random, subprocess
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
DOLT = DATI / "strumento" / "dolt-linux-amd64" / "bin" / "dolt"
SEME, N, LIMITE = 130, 20, 10          # 20 fotografie a caso del 2018-2024, salvate entro 10 giorni (regole)
TABELLE = ("eps_estimate", "rank_score")


def sql(q: str) -> pd.DataFrame:
    r = subprocess.run([str(DOLT), "sql", "-r", "csv", "-q", q], cwd=DATI / "earnings", capture_output=True, text=True,
                       env={**os.environ, "HOME": str(DATI / "strumento")})
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return pd.read_csv(io.StringIO(r.stdout))


def censimento(tab: str) -> pd.DataFrame:
    """Per ogni salvataggio che tocca la tabella, il confronto col salvataggio prima: righe aggiunte, cambiate, tolte per data.
    (La vista dolt_diff_<tabella> si ferma al cambio di schema del 6/9/2024: si usa la funzione dolt_diff, salvataggio per salvataggio.)"""
    f = DATI / f"storia_{tab}.csv"
    if not f.exists():
        c = sql(f"select commit_hash, date from dolt_diff where table_name='{tab}' and data_change=1 order by date")
        pezzi, falliti = [], []
        for h, quando in zip(c.commit_hash, c.date):
            try:
                d = sql(f"select coalesce(to_date, from_date) as data, diff_type as tipo, count(*) as righe "
                        f"from dolt_diff('{h}~1', '{h}', '{tab}') group by 1,2")
            except (RuntimeError, pd.errors.EmptyDataError) as e:
                falliti.append((h, quando, str(e)[-200:])); continue
            pezzi.append(d.assign(salvata=quando, salvataggio=h))
        pd.concat(pezzi).to_csv(f, index=False)
        pd.DataFrame(falliti, columns=["salvataggio", "quando", "errore"]).to_csv(DATI / f"falliti_{tab}.csv", index=False)
        print(tab, "salvataggi letti", len(pezzi), "falliti", len(falliti))
    return pd.read_csv(f, parse_dates=["data", "salvata"], date_format="mixed")


def per_fotografia(d: pd.DataFrame) -> pd.DataFrame:
    d = d.assign(ritardo=(d.salvata.dt.normalize() - d.data).dt.days)
    righe = []
    for data, g in d.groupby("data"):
        agg = g[g.tipo == "added"]
        tot = agg.righe.sum()
        righe.append({"data": data, "primo_salvataggio": g.salvata.min(), "giorni_al_primo": int(g.ritardo.min()),
                      "righe_aggiunte": int(tot), "aggiunte_entro_10": int(agg[agg.ritardo <= LIMITE].righe.sum()),
                      "righe_cambiate": int(g[g.tipo == "modified"].righe.sum()),
                      "righe_tolte": int(g[g.tipo == "removed"].righe.sum()),
                      "cambiate_o_tolte_oltre_10": int(g[(g.tipo != "added") & (g.ritardo > LIMITE)].righe.sum())})
    return pd.DataFrame(righe)


def quadratura() -> None:
    """Tre fotografie vere, controllate con un metodo diverso dal censimento: la tabella com'era prima e dopo il salvataggio
    (AS OF). Poi la correzione del 18/5/2022 di rank_score: cambia solo il nome di una colonna o anche i valori?"""
    d = censimento("eps_estimate")
    casi = []
    for g in ("2018-02-06", "2021-01-10", "2023-03-05"):
        r = d[(d.data == g) & (d.tipo == "added")].sort_values("salvata").iloc[0]
        prima, dopo = (int(sql(f"select count(*) as n from eps_estimate as of '{x}' where date='{g}'").n[0])
                       for x in (r.salvataggio + "~1", r.salvataggio))
        msg = sql(f"select message from dolt_log where commit_hash='{r.salvataggio}'").message[0]
        casi.append({"fotografia": g, "salvataggio": r.salvataggio, "ora_salvataggio": r.salvata, "messaggio": msg,
                     "righe_prima": prima, "righe_dopo": dopo, "giorni_di_ritardo": (r.salvata.normalize() - pd.Timestamp(g)).days})
    q = pd.DataFrame(casi)
    q.to_csv(RIS / "quadratura_3_casi.csv", index=False)
    assert (q.righe_prima == 0).all() and (q.righe_dopo > 0).all()
    h = "h0hcgieu4g1bnh2f8ck0roug3bckq2u3"
    c = sql(f"select count(*) as righe, sum(not(a.`rank`<=>b.`rank`)) as r, sum(not(a.value<=>b.value)) as v, "
            f"sum(not(a.growth<=>b.growth)) as g, sum(not(a.mometum<=>b.momentum)) as m, sum(not(a.vgm<=>b.vgm)) as vg "
            f"from rank_score as of '{h}~1' a join rank_score as of '{h}' b on a.date=b.date and a.act_symbol=b.act_symbol")
    c.to_csv(RIS / "correzione_2022_rank_score.csv", index=False)
    print("quadratura 3 casi: a posto; correzione 2022 di rank_score, valori diversi:", int(c[["r", "v", "g", "m", "vg"]].sum().sum()),
          "su", int(c.righe[0]), "righe")


def main() -> None:
    RIS.mkdir(exist_ok=True)
    registro = sql("select min(date) as primo, max(date) as ultimo, count(*) as n from dolt_log")
    print("salvataggi:", int(registro.n[0]), "dal", registro.primo[0][:10], "al", registro.ultimo[0][:10])
    for tab in TABELLE:
        f = per_fotografia(censimento(tab))
        f.to_csv(RIS / f"salvataggi_{tab}.csv", index=False)
        s = f[(f.data >= "2018-01-01") & (f.data <= "2024-12-31")].reset_index(drop=True)
        scelte = sorted(random.Random(SEME).sample(range(len(s)), N))
        c = s.iloc[scelte]
        c.to_csv(RIS / f"controllo_20_{tab}.csv", index=False)
        ok = (c.giorni_al_primo <= LIMITE)
        puliti = ok & (c.aggiunte_entro_10 == c.righe_aggiunte) & (c.cambiate_o_tolte_oltre_10 == 0)
        print(f"{tab}: 20 a caso salvate entro {LIMITE} giorni: {int(ok.sum())}/20; senza ritocchi dopo: {int(puliti.sum())}/20")
        t = s[s.giorni_al_primo <= LIMITE]
        print(f"  tutte le {len(s)} del 2018-2024: in tempo {len(t)}, in ritardo {len(s) - len(t)}"
              f" (ultima in ritardo {s[s.giorni_al_primo > LIMITE].data.max().date()}, prima in tempo {t.data.min().date()})")
        dopo = t[t.data >= "2021-05-01"]
        print(f"  dal 5/2021: {len(dopo)} in tempo; con righe cambiate/tolte oltre 10 giorni {int((dopo.cambiate_o_tolte_oltre_10 > 0).sum())},"
              f" con righe aggiunte oltre 10 giorni {int((dopo.aggiunte_entro_10 < dopo.righe_aggiunte).sum())}")


if __name__ == "__main__":
    main()
    quadratura()
