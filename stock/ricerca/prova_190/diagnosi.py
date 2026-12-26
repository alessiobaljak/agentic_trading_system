"""Prova 190: solo conteggi (nessun rendimento) per capire se la copertura sotto i minimi dipende da scelte del programma.
Uso: python3 -m stock.ricerca.prova_190.diagnosi plurale | margine"""
import sys
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_190 import scarica as S, classifica as C, eventi as V
D = S.D


def plurale():
    """Documenti che la seconda frase al plurale aggiungerebbe: li scarica a parte e li classifica."""
    base = D; vecchi = set(S.principali().acc)
    S.FRASI = '"will not receive any of the proceeds" "underwriters"'; S.D = base / "plurale"; S.DOC = S.D / "testi"
    if not (S.D / "risultati_ricerca.csv").exists(): S.elenco()
    d = S.principali(); d = d[~d.acc.isin(vecchi)]
    print("documenti in più", len(d), flush=True)
    d_intero = pd.read_csv(S.D / "risultati_ricerca.csv", dtype=str, keep_default_na=False)
    d_intero[d_intero.acc.isin(set(d.acc))].to_csv(S.D / "risultati_ricerca.csv", index=False)
    S.documenti()
    C.DOC = S.DOC
    R = [dict(acc=x.acc, file=x.file, ciks=x.ciks, forma=x.forma, deposito=x.data, nome=x.nome, sic=x.sic, **C.classifica(C.leggi(x.acc), x.data, x.nome))
         for x in S.principali().itertuples() if (S.DOC / f"{x.acc}.txt.gz").exists()]
    r = pd.DataFrame(R); r.to_csv(base / "classificati_plurale.csv", index=False); print(len(r), "validi", int((r.esito == "valido").sum()))


def margine():
    """Quanti eventi nell'universo in più si avrebbero nel caso più generoso: (a) i validi al plurale; (b) ogni documento scartato, non preliminare,
    con un socio venditore in copertina e un prezzo leggibile (senza chiedere sottoscrittore, tipo di titolo, né che la società non emetta)."""
    d = pd.read_csv(D / "classificati.csv", dtype={"ciks": str})
    extra = []
    for x in d[(d.esito != "valido") & (d.esito != "preliminare")].itertuples():
        t = C.pulisci(C.leggi(x.acc)); c = C.piatto(t[:C.COPERTINA])
        import re
        if re.search(rf"(?i){C.HOLD}", c) and any(v is not None and v >= 5 for v in C.prezzo(c)): extra.append(x.acc)
    largo = d[d.acc.isin(extra)].assign(esito="valido")
    piu = [("validi", d[d.esito == "valido"]), ("più il plurale", None), ("più il caso generoso", None)]
    p = pd.read_csv(D / "classificati_plurale.csv", dtype={"ciks": str}); p = p[p.esito == "valido"]
    piu[1] = ("più il plurale", pd.concat([piu[0][1], p])); piu[2] = ("più il caso generoso", pd.concat([piu[1][1], largo]))
    cal = V.calendario(); dep = pd.read_parquet(S.DATI / "p184" / "depositi.parquet", columns=["acc", "utc"]).drop_duplicates("acc")
    note = dict(zip(dep.acc, dep.utc.astype(str))) | dict(pd.read_csv(D / "ore.csv").dropna().itertuples(index=False, name=None))
    barre, R = {}, {}
    for nome, v in piu:
        v = v.assign(utc=v.acc.map(note)); senza_ora = v.utc.isna()
        v.loc[senza_ora, "utc"] = v.loc[senza_ora, "deposito"] + " 21:00:00"            # solo per contare: ora di chiusura
        V.validi = lambda v=v: v.drop(columns="utc").reset_index(drop=True)
        o = v[["acc", "utc"]].drop_duplicates("acc"); m = V.moduli(); m = m[m.cik.isin({int(c) for x in v.ciks for c in x.split()})]; per = dict(tuple(m.groupby("cik"))); vuoto = m.iloc[:0]
        v = v.drop_duplicates("acc").reset_index(drop=True)
        v["accettato"] = pd.to_datetime(v.utc, format="mixed").dt.tz_localize("UTC").dt.tz_convert(V.NY).dt.tz_localize(None)
        ris = [next((r for r in ((int(c), V.scegli_simbolo(per.get(int(c), vuoto), t.normalize())[0]) for c in x.split()) if r[1]), (int(x.split()[0]), "")) for x, t in zip(v.ciks, v.accettato)]
        v["cik"], v["simbolo"] = [a for a, _ in ris], [b for _, b in ris]
        v["e"] = [V.seduta_di_entrata(t, cal) for t in v.accettato]
        v = V.raggruppa(v[v.accettato <= vault.FINE_SVILUPPO + pd.Timedelta(days=1)])
        anni, sconosciuti = {}, 0
        for r in v.itertuples():
            s = r.simbolo
            if not s or r.e >= len(cal): sconosciuti += not s; continue
            if s not in barre:
                if not V.file_barre(s, "raw").exists(): V.BARRE.mkdir(exist_ok=True); V.scarica_barre(s, "raw")
                barre[s] = V.leggi(s, "raw")
            u = None if barre[s] is None else V.misura_universo(barre[s], r.accettato.normalize(), cal)
            if u is None: sconosciuti += 1
            elif u[0] >= V.MIN_PREZZO and u[1] >= V.MIN_SCAMBI: anni[cal[r.e].year] = anni.get(cal[r.e].year, 0) + 1
        R[nome] = dict(sorted(anni.items())) | {"totale": sum(anni.values()), "senza simbolo o prezzi": sconosciuti}
    t = pd.DataFrame(R).T; t.to_csv(S.Path(__file__).parent / "risultati" / "margine_conteggi.csv"); print(t.to_string()); print("scartati nel caso generoso", len(extra))


def simboli():
    """Solo controllo (non filtra niente): «ultimo prezzo» scritto in copertina contro la chiusura grezza di Alpaca di quel giorno."""
    import re
    from stock.ricerca.prova_190.prova import leggi_eventi, scarto
    ev, _ = scarto(leggi_eventi()); ok = ev[ev.stato == "ok"]; R = []
    mesi = C.MESI
    for r in ok.itertuples():
        c = C.piatto(C.pulisci(C.leggi(r.acc))[:C.COPERTINA])
        m = re.search(rf"(?i)(?:last (?:reported )?(?:closing )?(?:sales?|trading)? ?price|closing (?:sales? )?price)[^$]{{0,200}}?\b((?:{mesi}) \d{{1,2}}, ?\d{{4}})[^$]{{0,120}}?\$ ?(\d[\d,]*\.\d+)", c)
        if m: g, p = m.group(1), m.group(2)
        else:
            m = re.search(rf"(?i)\bon ((?:{mesi}) \d{{1,2}}, ?\d{{4}}),? (?:the )?(?:last|closing)[^$]{{0,200}}?\$ ?(\d[\d,]*\.\d+)", c)
            if not m: continue
            g, p = m.group(1), m.group(2)
        raw = V.leggi(r.simbolo, "raw"); g = pd.Timestamp(re.sub(r",\s*", ", ", g).title()); p = float(p.replace(",", ""))
        if g in raw.index: R.append(dict(nome=r.nome[:40], simbolo=r.simbolo, entrata=r.entrata, giorno=str(g.date()), in_copertina=p, alpaca=float(raw.Close[g]), rapporto=round(p / float(raw.Close[g]), 4), acc=r.acc))
    t = pd.DataFrame(R); t.to_csv(S.Path(__file__).parent / "risultati" / "controllo_simboli.csv", index=False)
    x = t[(t.rapporto - 1).abs() > 0.02]
    print("eventi", len(ok), "con prezzo in copertina letto", len(t), "diversi oltre il 2%", len(x)); print(x.drop(columns="acc").to_string(index=False))


if __name__ == "__main__":
    {"plurale": plurale, "margine": margine, "simboli": simboli}[sys.argv[1]]()
