"""G1 e F5 quando il mercato scende e quando sale: le settimane della ricerca (300, dal 2021) divise secondo il Bitcoin e secondo
la media delle monete; solo lettura dei dati della ricerca."""
import numpy as np, pandas as pd
from research.programma6 import seconda as s, asticella as a
p = s.pannello()
t0 = int(p["t0"])
close = pd.DataFrame(p["close"], index=np.arange(t0, t0 + p["close"].shape[0]), columns=p["simboli"])
serie = a.serie_nuove()
out = []
def settimanale(px, lunedi):
    giorni = px.index
    r = []
    for g in lunedi:
        if g in giorni and g + 7 in giorni:
            r.append(px.loc[g + 7] / px.loc[g] - 1)
        else:
            r.append(np.nan)
    return pd.Series(r, index=lunedi)
serie = dict(serie)
serie["24 F5"] = pd.read_csv("research/programma6/risultati_ventiquattresima/settimane_F5.csv.gz", index_col=0)["netto"]
for nome in ("57 G1", "24 F5"):
    x = serie[nome].dropna()
    x = x[x.index >= 18631]                          # le stesse settimane per le due (dal 4 gennaio 2021)
    lun = x.index.astype(int)
    btc = settimanale(close["BTCUSDT"], lun)
    rend = close.pct_change(fill_method=None)
    # la media delle monete: media dei rendimenti giornalieri delle monete con prezzo, composta sulla settimana
    media_g = rend.mean(axis=1)
    med = pd.Series([np.prod(1 + media_g.loc[g + 1:g + 7].fillna(0).to_numpy()) - 1 if g + 7 in media_g.index else np.nan
                     for g in lun], index=lun)
    d = pd.DataFrame({"s": x.to_numpy(), "btc": btc.to_numpy(), "med": med.to_numpy()}, index=lun).dropna()
    out.append(f"## {nome}: {len(d)} settimane (dal giorno {d.index[0]} al {d.index[-1]})")
    out.append(f"correlazione con il Bitcoin {d.s.corr(d.btc):+.2f}, con la media delle monete {d.s.corr(d.med):+.2f}; "
               f"beta sul Bitcoin {np.polyfit(d.btc, d.s, 1)[0]:+.3f}")
    out.append("| mercato (Bitcoin nella settimana) | settimane | media della strategia a settimana | settimane positive | media del Bitcoin |")
    out.append("|---|---|---|---|---|")
    for etichetta, m in (("giù più del 5%", d.btc < -0.05), ("giù fra 0 e 5%", (d.btc < 0) & (d.btc >= -0.05)),
                         ("su fra 0 e 5%", (d.btc >= 0) & (d.btc <= 0.05)), ("su più del 5%", d.btc > 0.05),
                         ("tutte le settimane giù", d.btc < 0), ("tutte le settimane su", d.btc >= 0)):
        q = d[m]
        out.append(f"| {etichetta} | {len(q)} | {100*q.s.mean():+.2f}% | {100*(q.s>0).mean():.0f}% | {100*q.btc.mean():+.2f}% |")
    out.append("| mercato (media delle monete nella settimana) | settimane | media della strategia a settimana | settimane positive | media delle monete |")
    out.append("|---|---|---|---|---|")
    for etichetta, m in (("giù più del 5%", d.med < -0.05), ("giù fra 0 e 5%", (d.med < 0) & (d.med >= -0.05)),
                         ("su fra 0 e 5%", (d.med >= 0) & (d.med <= 0.05)), ("su più del 5%", d.med > 0.05)):
        q = d[m]
        out.append(f"| {etichetta} | {len(q)} | {100*q.s.mean():+.2f}% | {100*(q.s>0).mean():.0f}% | {100*q.med.mean():+.2f}% |")
    out.append("")
open("/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/su_giu/risultato.md", "w").write("\n".join(out))
print("\n".join(out))
