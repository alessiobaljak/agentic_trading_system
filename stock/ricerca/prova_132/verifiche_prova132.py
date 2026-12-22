"""Prova 132, primo passo obbligatorio: le catene di opzioni sono state salvate nel loro giorno, senza riscritture dopo?
Legge solo date, ore dei salvataggi e conteggi di righe (nessun rendimento, nessun prezzo delle azioni).
Serve il clone dell'archivio in dati/options (dolt clone post-no-preference/options) e lo strumento di prova_130/dati/strumento.
Lanciare:  python3 /home/user/agentic_trading_system/stock/ricerca/prova_132/verifiche_prova132.py
"""
from __future__ import annotations
import io, os, random, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
DOLT = QUI.parent / "prova_130" / "dati" / "strumento" / "dolt-linux-amd64" / "bin" / "dolt"
SEME, N, LIMITE = 132, 20, 10          # come la prova 130: 20 date a caso, salvate entro 10 giorni
FINE = "2024-12-31"
TAB = "option_chain"
VALORI = ("bid", "ask", "vol", "delta", "gamma", "theta", "vega", "rho")


def sql(q: str) -> pd.DataFrame:
    r = subprocess.run([str(DOLT), "sql", "-r", "csv", "-q", q], cwd=DATI / "options", capture_output=True, text=True,
                       env={**os.environ, "HOME": str(DATI)})
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return pd.read_csv(io.StringIO(r.stdout)) if r.stdout.strip() else pd.DataFrame()


def censimento() -> pd.DataFrame:
    """Per ogni salvataggio che tocca la tabella, il confronto col salvataggio prima: righe aggiunte, cambiate, tolte per data."""
    f, g = DATI / f"storia_{TAB}.csv", DATI / f"falliti_{TAB}.csv"
    if not f.exists():
        c = sql(f"select commit_hash, date from dolt_diff where table_name='{TAB}' and data_change=1 order by date")

        def uno(x):
            h, quando = x
            try:
                d = sql(f"select coalesce(to_date, from_date) as data, diff_type as tipo, count(*) as righe "
                        f"from dolt_diff('{h}~1', '{h}', '{TAB}') group by 1,2")
            except RuntimeError as e:
                return None, (h, quando, str(e)[-200:])
            return d.assign(salvata=quando, salvataggio=h), None

        with ThreadPoolExecutor(3) as p:
            esiti = list(p.map(uno, zip(c.commit_hash, c.date)))
        falliti = [e for _, e in esiti if e]
        pd.concat([d for d, _ in esiti if d is not None and len(d)]).to_csv(f, index=False)
        pd.DataFrame(falliti, columns=["salvataggio", "quando", "errore"]).to_csv(g, index=False)
        print("salvataggi letti", len(esiti) - len(falliti), "di", len(c), "- falliti", len(falliti))
    return pd.read_csv(f, parse_dates=["data", "salvata"], date_format="mixed")


def per_data(d: pd.DataFrame) -> pd.DataFrame:
    d = d.assign(ritardo=(d.salvata.dt.normalize() - d.data).dt.days)
    righe = []
    for data, g in d.groupby("data"):
        agg = g[g.tipo == "added"]
        righe.append({"data": data, "primo_salvataggio": agg.salvata.min(), "giorni_al_primo": int(agg.ritardo.min()),
                      "righe_aggiunte": int(agg.righe.sum()), "aggiunte_entro_10": int(agg[agg.ritardo <= LIMITE].righe.sum()),
                      "righe_cambiate": int(g[g.tipo == "modified"].righe.sum()),
                      "righe_tolte": int(g[g.tipo == "removed"].righe.sum()),
                      "cambiate_o_tolte_oltre_10": int(g[(g.tipo != "added") & (g.ritardo > LIMITE)].righe.sum())})
    return pd.DataFrame(righe)


def riscritture(d: pd.DataFrame) -> pd.DataFrame:
    """Nei salvataggi con righe cambiate: quante righe hanno davvero un valore diverso (e non solo un cambio di struttura)."""
    m = d[d.tipo == "modified"]
    diversi = " or ".join(f"not(from_{v} <=> to_{v})" for v in VALORI)
    righe = []
    for h, g in m.groupby("salvataggio"):
        r = sql(f"select count(*) as cambiate, sum({diversi}) as con_valori_diversi, "
                f"sum(not(from_bid<=>to_bid) or not(from_ask<=>to_ask) or not(from_vol<=>to_vol) or not(from_delta<=>to_delta)) "
                f"as usati_dal_segnale from dolt_diff('{h}~1', '{h}', '{TAB}') where diff_type='modified'")
        righe.append({"salvataggio": h, "salvata": g.salvata.iloc[0], "data_min": g.data.min().date(),
                      "data_max": g.data.max().date(), **{k: int(r[k][0]) for k in r.columns}})
    return pd.DataFrame(righe)


def quadratura(d: pd.DataFrame) -> None:
    """Tre date vere, controllate con un metodo diverso dal censimento: la tabella com'era prima e dopo il salvataggio (AS OF).
    Poi i totali: righe aggiunte meno tolte, data per data, contro la tabella di oggi."""
    casi = []
    for g in ("2019-03-16", "2021-03-26", "2023-03-31"):    # la prima data di tutte non ha un "prima": la tabella nasce li
        r = d[(d.data == g) & (d.tipo == "added")].sort_values("salvata").iloc[0]
        prima, dopo = (int(sql(f"select count(*) as n from {TAB} as of '{x}' where date='{g}'").n[0])
                       for x in (r.salvataggio + "~1", r.salvataggio))
        msg = sql(f"select message from dolt_log where commit_hash='{r.salvataggio}'").message[0]
        casi.append({"data": g, "salvataggio": r.salvataggio, "ora_salvataggio": r.salvata, "messaggio": msg,
                     "righe_prima": prima, "righe_dopo": dopo, "righe_nel_censimento": int(r.righe),
                     "giorni_di_ritardo": (r.salvata.normalize() - pd.Timestamp(g)).days})
    q = pd.DataFrame(casi)
    q.to_csv(RIS / "quadratura_3_casi.csv", index=False)
    assert (q.righe_prima == 0).all() and (q.righe_dopo == q.righe_nel_censimento).all()
    oggi = sql(f"select date as data, count(*) as righe from {TAB} group by date")
    oggi = oggi.assign(data=pd.to_datetime(oggi.data)).set_index("data").righe
    segno = d.tipo.map({"added": 1, "removed": -1, "modified": 0})
    cens = (d.righe * segno).groupby(d.data).sum()
    t = pd.concat([oggi, cens.rename("censimento")], axis=1).fillna(0)
    diversi = t[t.righe != t.censimento]
    diversi.to_csv(RIS / "totali_date_diverse.csv")
    print(f"quadratura: 3 casi a posto; righe nella tabella oggi {int(t.righe.sum())}, nel censimento {int(t.censimento.sum())},"
          f" date che non tornano {len(diversi)}")


def main() -> None:
    RIS.mkdir(exist_ok=True)
    reg = sql("select min(date) as primo, max(date) as ultimo, count(*) as n from dolt_log")
    print("salvataggi:", int(reg.n[0]), "dal", reg.primo[0][:10], "al", reg.ultimo[0][:10])
    d = censimento()
    f = per_data(d)
    f.to_csv(RIS / f"salvataggi_{TAB}.csv", index=False)
    s = f[f.data <= FINE].reset_index(drop=True)
    c = s.iloc[sorted(random.Random(SEME).sample(range(len(s)), N))]
    c.to_csv(RIS / f"controllo_20_{TAB}.csv", index=False)
    in_tempo = c.giorni_al_primo <= LIMITE
    puliti = in_tempo & (c.aggiunte_entro_10 == c.righe_aggiunte) & (c.cambiate_o_tolte_oltre_10 == 0)
    print(f"20 a caso (seme {SEME}) salvate entro {LIMITE} giorni: {int(in_tempo.sum())}/20; senza ritocchi dopo: {int(puliti.sum())}/20")
    t, tardi = s[s.giorni_al_primo <= LIMITE], s[s.giorni_al_primo > LIMITE]
    print(f"tutte le {len(s)} date {s.data.min().date()}..{s.data.max().date()}: in tempo {len(t)}, in ritardo {len(tardi)}"
          f" (ultima in ritardo {tardi.data.max().date()}, prima in tempo {t.data.min().date()})")
    buono = t.data.min()
    dopo = s[s.data >= buono]
    print(f"dal {buono.date()}: {len(dopo)} date, in tempo {int((dopo.giorni_al_primo <= LIMITE).sum())} (ritardo massimo"
          f" {int(dopo.giorni_al_primo.max())}); con righe aggiunte dopo 10 giorni {int((dopo.aggiunte_entro_10 < dopo.righe_aggiunte).sum())};"
          f" con righe cambiate/tolte dopo 10 giorni {int((dopo.cambiate_o_tolte_oltre_10 > 0).sum())}")
    print("righe cambiate in tutto:", int(f.righe_cambiate.sum()), "- righe tolte in tutto:", int(f.righe_tolte.sum()))
    ri = riscritture(d)
    ri.to_csv(RIS / "righe_cambiate.csv", index=False)
    if len(ri):
        print("salvataggi con righe cambiate:", len(ri), "- righe con valori diversi:", int(ri.con_valori_diversi.sum()))
    # le date che la prova userebbe: l'ultima disponibile di ogni mese, da febbraio 2019 a dicembre 2024
    m = s.groupby(s.data.dt.to_period("M")).tail(1)
    m.to_csv(RIS / "date_mensili.csv", index=False)
    print(f"date di fine mese: {len(m)}, in tempo {int((m.giorni_al_primo <= LIMITE).sum())},"
          f" in ritardo {int((m.giorni_al_primo > LIMITE).sum())}; prima in tempo {m[m.giorni_al_primo <= LIMITE].data.min().date()}")
    # anni fino al 31/12/2024 e Sharpe che serve per il t da 3 (approssimazione t = Sharpe x radice degli anni)
    for nome, inizio in (("dai dati buoni", "2021-05-03"), ("come scritto nelle regole", "2019-03-01")):
        anni = (pd.Timestamp(FINE) - pd.Timestamp(inizio)).days / 365.25
        print(f"{nome}: dal {inizio} {anni:.2f} anni, Sharpe per t 3: {3 / anni ** 0.5:.2f}")
    quadratura(d)


if __name__ == "__main__":
    main()
