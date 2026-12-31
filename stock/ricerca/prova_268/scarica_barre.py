"""Prova 268: barre giornaliere (grezze e corrette) che mancano nell'archivio di casa, per i titoli in elenco senza simbolo. Sempre con «asof» = data dell'elenco.
Solo lettura da Alpaca, al massimo 14 richieste al minuto. Uso: python3 -m stock.ricerca.prova_268.scarica_barre <ultimo|primo> [conta]  ->  dati/p268/barre_extra.parquet"""
import re, sys, time
import pandas as pd
from stock.ricerca.prova_268 import abbina as a
from stock.ricerca.scarica_opzioni import chiedi


def barre(simboli, asof, tipo):
    out, tok = {}, None
    while True:
        par = dict(symbols=",".join(simboli), timeframe="1Day", start="2016-01-01", end="2024-12-31", limit=10000, adjustment=tipo, feed="sip", asof=asof)
        if tok: par["page_token"] = tok
        j = chiedi("v2/stocks/bars", par); time.sleep(4.3)
        for s, L in (j.get("bars") or {}).items(): out.setdefault(s, []).extend(L)
        tok = j.get("next_page_token")
        if not tok: return out


def main(giro):
    t = pd.read_parquet(a.P / "abbinati.parquet"); I = a.Indice(); f = a.P / "barre_extra.parquet"
    n = t[t.col.isna() & (t.periodo >= "2016-01-01")]; chiesti_f = a.P / "chiesti.csv"
    chiesti = set(map(tuple, pd.read_csv(chiesti_f, dtype=str, keep_default_na=False).values)) if chiesti_f.exists() else set()
    voglio = {}
    casa = pd.read_parquet(a.D / "barre_complete.parquet", columns=["simbolo", "data", "c_r"])      # quello che c'è già in casa non si riscarica
    giorni = pd.DatetimeIndex(casa.data.unique()).sort_values(); per_giorno = {}
    for (nome, cusip), x in n.groupby(["nome", "cusip"]):
        asof = x.periodo.max() if giro == "ultimo" else x.periodo.min()
        c = {s: v for s, v in I.candidati(nome, cusip).items() if v >= 0.6 and re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", str(s))}
        if len(c) > 8: c = dict(sorted(c.items(), key=lambda z: -z[1])[:8])
        prima = giorni[giorni <= asof]; g = prima[-1] if len(prima) else giorni[0]
        if g not in per_giorno: per_giorno[g] = casa[casa.data == g].groupby("simbolo").c_r.apply(list).to_dict()
        r = x[x.periodo == asof].iloc[0]
        if not r.valore > 0: continue
        for s in c:
            in_casa = any(abs(p / (r.valore / r.azioni) - 1) <= 0.03 for p in per_giorno[g].get(s, ()))      # in casa col prezzo giusto
            if not in_casa and (s, asof) not in chiesti: voglio.setdefault(asof, set()).add(s)
    del casa
    print("richieste di serie:", sum(map(len, voglio.values())), "in", len(voglio), "date", flush=True)
    if sys.argv[2:] == ["conta"]: return
    for asof, S in sorted(voglio.items()):
        S = sorted(S); R = []
        for i in range(0, len(S), 40):
            g = S[i:i + 40]; gr = barre(g, asof, "raw"); co = barre(g, asof, "all")
            for s in g:
                if s not in gr or s not in co: continue
                r = pd.DataFrame(gr[s]); c = pd.DataFrame(co[s])[["t", "o", "c"]].rename(columns={"o": "o_a", "c": "c_a"})
                m = r.merge(c, on="t"); vw = m.vw if "vw" in m else m.c
                R.append(pd.DataFrame(dict(col=f"{s}~x{asof}", simbolo=s, data=pd.to_datetime(m.t.str[:10]), o_a=m.o_a, c_a=m.c_a, c_r=m.c, v_a=m.v, dollari=m.v * vw.fillna(m.c))))
        if R:
            e = pd.concat(R, ignore_index=True); e = e[(e.v_a > 0) & (e.c_a > 0) & (e.c_r > 0)]
            if f.exists(): e = pd.concat([pd.read_parquet(f), e], ignore_index=True).drop_duplicates(["col", "data"])
            e.to_parquet(f)
        chiesti |= {(s, asof) for s in S}
        pd.DataFrame(sorted(chiesti), columns=["simbolo", "asof"]).to_csv(chiesti_f, index=False)
    if f.exists():
        e = pd.read_parquet(f); print("serie scaricate", e.col.nunique(), "barre", len(e))


if __name__ == "__main__": main(sys.argv[1])
