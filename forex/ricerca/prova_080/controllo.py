"""Prova 080: controllo indipendente di una ricetta. Rifà il conto ordine per ordine dai minuti, senza usare il motore: prezzi, differenza, scarto, notti e dollari; poi tre ordini a mano e la perdita peggiore dentro il giorno.
Uso: PYTHONPATH=. python3 -m forex.ricerca.prova_080.controllo N"""
import sys
from forex.ricerca.prova_080.ricette import *
if __name__ == "__main__":
    N = int(sys.argv[1]); op = pd.read_csv(QUI / f"operazioni_ricetta_{N}.csv.gz"); se = pd.read_csv(QUI / f"dettaglio_ricetta_{N}.csv.gz", index_col=0, parse_dates=True); cal = giorni_di_scambio(); print("ordini", len(op))
    op["t"] = [pd.Timestamp(f"{a} {b}").tz_localize("Europe/London").tz_convert("UTC").tz_localize(None) for a, b in zip(op.giorno, op.ora_londra)]; op["forte"] = forti(pd.DatetimeIndex(op.t)); px = {c: ar.minuti(c)["o"] for c in COPPIE}
    def al(c, t): x = px[c]; i = x.index.searchsorted(t); return x.iloc[i], x.index[i]
    def dollari(c, t): q = c[3:]; return 1.0 if q == "USD" else al(q + "USD", t)[0] if q + "USD" in px else 1 / al("USD" + q, t)[0]
    lordo = costo = notti = 0.0; per_c = {}; mano = []
    for c, o in op.groupby("coppia"):
        pos = 0.0; u = None
        for r in o.sort_values("t").itertuples():
            p, _ = al(c, r.t); q = dollari(c, r.t)
            if u is not None and abs(pos) > 1e-9:
                g = pos * (p / u[0] - 1) * q / u[1]; gg = cal[(cal >= u[2].normalize()) & (cal < pd.Timestamp(r.giorno))]; nt = abs(pos) * spese.notte(c, gg, 1 if pos > 0 else -1).sum(); lordo += g; notti += nt; per_c[c] = per_c.get(c, 0) + g + nt
                if len(mano) < 400: mano.append((c, u[3], r.t, round(pos, 4), round(g * 1e4, 2), len(gg), round(nt * 1e4, 2)))
            k = (spese.differenza(c, [r.t], [r.forte])[0] if r.variazione > 0 else 0) * abs(r.variazione) + spese.scarto(c) * (3 if r.forte else 1) * abs(r.variazione); costo += k; per_c[c] = per_c.get(c, 0) - k; pos = r.posizione; u = (p, q, pd.Timestamp(r.giorno), r.t)
    print("somma dei giorni, motore: lordo", round(se.lordo.sum(), 4), "costi", round(se.costi.sum(), 4), "notti", round(se.notti.sum(), 4), "| rifatto:", round(lordo, 4), round(costo, 4), round(notti, 4))
    for i in np.random.default_rng(7).choice(len(mano), 4, replace=False): print("a mano:", mano[i])
