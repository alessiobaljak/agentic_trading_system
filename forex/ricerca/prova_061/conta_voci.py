"""Prova 61: conteggi sul calendario (nomi, suffissi, doppioni, giorni). Nessun prezzo."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
import voci

d = voci.leggi()
for v, l in voci.VOCI.items():
    x = d[d.Currency == v]
    n = {e: int((x.Event == e).sum()) for e in l}
    print(v, "mancanti", [e for e, k in n.items() if k == 0], "poche", {e: k for e, k in n.items() if 0 < k < 40})
d = d[[e in voci.VOCI.get(c, ()) for c, e in zip(d.Currency, d.Event)]]
both = d[(d.Actual != "") & (d.Forecast != "")]
bad = both[both.Actual.map(voci.pulito).isna() | both.Forecast.map(voci.pulito).isna()]
print("righe", len(d), "con due", len(both), "illeggibili", len(bad))
mm = both[both.Actual.map(voci.suffisso) != both.Forecast.map(voci.suffisso)]
print("suffissi diversi", len(mm), mm.Event.value_counts().head(5).to_dict())
u = voci.uscite()
print("uscite", len(u), "doppie", int(u.duplicated(["valuta", "voce", "giorno"]).sum()), "fine settimana", int((u.giorno.dt.dayofweek > 4).sum()),
      "segni che cambiano con le unità", int((voci.uscite(True).segno.values != u.segno.values).sum()))
x = u[(u.valuta == "USD") & (u.voce == "Non-Farm Employment Change") & (u.giorno >= "2016")]
print("occupazione americana", len(x), x.giorno.dt.dayofweek.value_counts().to_dict())
