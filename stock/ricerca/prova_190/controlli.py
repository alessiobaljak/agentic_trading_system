"""Prova 190: controllo 1 (campioni da leggere). Uso: python3 -m stock.ricerca.prova_190.controlli validi|scartati da a"""
import re, sys
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_190 import classifica as C
from stock.ricerca.prova_190.scarica import D


def campione(tipo) -> pd.DataFrame:
    d = pd.read_csv(D / "classificati.csv")
    if tipo == "validi": return d[d.esito == "valido"].sample(50, random_state=19001)
    return d[d.esito != "valido"].sample(30, random_state=19002)


def passi(acc):
    """Copertina (inizio) e passi su prezzo, sottoscrittore e vendite della società."""
    c = C.piatto(C.pulisci(C.leggi(acc))[:C.PRIME])
    i = re.search(r"(?i)\b(shares|selling|offer)", c[100:]); i = 100 + i.start() if i else 0
    out = [c[max(0, i - 120):i + 520]]; visti = [(max(0, i - 120), i + 520)]
    for p in (r"(?i)public offering price|price to (the )?public|agreed to purchase|at a price of \$", r"(?i)underwriter", r"(?i)\bwe (are|will be) (also )?(offering|selling|not selling)|offered by us|proceeds[^.]{0,30}to us"):
        for m in re.finditer(p, c):
            a, b = max(0, m.start() - 90), m.end() + 140
            if not any(a < y and b > x for x, y in visti): out.append(c[a:b]); visti.append((a, b)); break
    return out


def leggi_campione():
    x = campione(sys.argv[1]).iloc[int(sys.argv[2]):int(sys.argv[3])]
    for k, t in enumerate(x.itertuples(), int(sys.argv[2])):
        print(f"== {k} {t.acc} {t.nome[:35]} [{t.esito}] p={t.prezzo} q={t.quote}")
        print("  " + " || ".join(passi(t.acc)))


def conteggi():
    """Controlli 2 e 3: conteggi per anno, quota con prezzo, distanza fra data del prezzo e accettazione, entrate e date."""
    from stock.ricerca.prova_190 import eventi as V
    e = pd.read_csv(D / "eventi.csv", keep_default_na=False, na_values={"rapporto": [""], "data_prezzo": [""]})
    e["anno"] = e.entrata.str[:4].astype(int)
    fuori = {"prezzo sotto 5", "scambi sotto 10 milioni"}
    t = e.groupby("anno").apply(lambda g: pd.Series(dict(documenti=len(g), nell_universo=(g.stato == "ok").sum(), senza_simbolo_o_prezzi=g.stato.isin(["senza simbolo", "senza prezzi", "senza barra di entrata"]).sum(),
                                                           fuori_universo=g.stato.isin(fuori).sum(), blocchi_grandi=(g.rapporto >= 5).sum())))
    t["quota_con_prezzo"] = (t.nell_universo / (t.nell_universo + t.senza_simbolo_o_prezzi)).round(3)
    t.loc["totale"] = t.sum(); t.loc["totale", "quota_con_prezzo"] = round(t.loc["totale", "nell_universo"] / (t.loc["totale", "nell_universo"] + t.loc["totale", "senza_simbolo_o_prezzi"]), 3)
    t.to_csv(Path(__file__).parent / "risultati" / "conteggi_per_anno.csv")
    print(t.to_string())
    ok = e[e.stato == "ok"].copy(); acc = pd.to_datetime(ok.accettato)
    g = (acc.dt.normalize() - pd.to_datetime(ok.data_prezzo)).dt.days
    print("data del prezzo letta", int(g.notna().sum()), "su", len(ok), "| giorni di calendario fino all'accettazione:", g.value_counts().sort_index().to_dict())
    cal = V.calendario(); dopo = [V.chiusura_ora(cal[i]) > a for i, a in zip(ok.e, acc)]
    print("entrate con chiusura dopo l'accettazione", sum(dopo), "su", len(ok), "| ultima entrata", ok.entrata.max(), "| entrata nel giorno di accettazione", int((pd.to_datetime(ok.entrata) == acc.dt.normalize()).sum()))


if __name__ == "__main__":
    conteggi() if sys.argv[1] == "conteggi" else leggi_campione()
