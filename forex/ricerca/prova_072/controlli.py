"""Prova 72: i controlli sui dati, prima di ogni rendimento."""
import pandas as pd
from segnale import LISTE, PRINCIPALE, QUI, TMP, VERSIONI, Prezzi, giri, leggi, pagamenti, segnale

out = []
for v, nomi in LISTE.items():
    c = sum((TMP / f"div_{s}.json").exists() for s in nomi)
    x = pagamenti(v)
    out.append(f"1 {v}: {c}/{len(nomi)} simboli; cedole {len(x)}, scarti {x.motivo.value_counts().drop('', errors='ignore').to_dict()}; resa mediana {x.resa[x.motivo == ''].median():.4f}, massima {x.resa[x.motivo == ''].max():.4f}")
    for p in (0.95, 0.90):
        s = segnale(v, p)
        mesi = [4, 5] if v == "EUR" else [3, 4, 5]
        quota = s[s.index.month.isin(mesi)].sum() / s.sum() * 100
        anni = s.groupby(s.index.year).sum()
        out.append(f"2-3 {v} p{int(p * 100)}: giorni {int(s.sum())}, periodi {int((s & ~s.shift(1, fill_value=False)).sum())}, quota primavera {quota:.1f}, minimo per anno {int(anni.min())} {anni.astype(int).tolist()}")
prezzi = {v: Prezzi(PRINCIPALE[v]) for v in LISTE}
for nome, (p, tenuta) in VERSIONI.items():
    t = []
    for v in LISTE:
        lato = segnale(v, p).astype(int)
        t += [(d, ok, v) for d, ok in giri(lato, tenuta, prezzi[v])[1]]
    t = pd.DataFrame(t, columns=["g", "ok", "v"])
    a = (1 - t.groupby(t.g.dt.year).ok.mean()) * 100
    av = (1 - t.groupby(["v", t.g.dt.year]).ok.mean()) * 100
    out.append(f"4 {nome}: entrate tentate {len(t)}, mancate {int((~t.ok).sum())}; per anno % {a.round(1).to_dict()}; peggiore per valuta e anno {av.max():.1f} {av.idxmax()}")
# 5: un pagamento per paese
paesi = {"Svizzera": ("CHF", "NESN.SW"), "Svezia": ("SEK", "VOLV-B.ST"), "Germania": ("EUR", "SIE.DE"),
         "Francia": ("EUR", "TTE.PA"), "Spagna": ("EUR", "IBE.MC"), "Italia": ("EUR", "ENI.MI")}
for paese, (v, s) in paesi.items():
    x = pagamenti(v)
    sg = segnale(v, 0.95)
    r = x[(x.simbolo == s) & (x.motivo == "") & (x.stacco.dt.year == 2019)].iloc[0]
    ora = (r.paga + pd.Timedelta(hours=16)).tz_localize("Europe/London").tz_convert("UTC").strftime("%H:%M")
    i = prezzi[v].primo((r.paga + pd.Timedelta(hours=16)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None))
    out.append(f"5 {paese} {s}: stacco {r.stacco.date()} ({r.stacco.day_name()}), paga {r.paga.date()} ({r.paga.day_name()}), segnale {bool(sg.get(r.paga))}, ora {ora} UTC, primo prezzo {pd.Timestamp(prezzi[v].t[i])}")
(QUI / "controlli.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
