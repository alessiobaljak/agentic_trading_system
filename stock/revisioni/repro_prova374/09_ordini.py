"""Gli ordini uno per uno con 10.000 $: vendite che devono venire prima degli acquisti, acquisti e vendite in giornata, quote intere, margine in un crollo."""
from mio import *
D = dati(); H = regole(D); cal = D['cal']; bn, bs, p = bersagli(H); C, O = D['C'], D['O']; i0 = cal.searchsorted(DA); c, m = cassa(D, DA, A_), spy(D, DA, A_)
G = np.column_stack([D[n]['Close'].reindex(cal).to_numpy(float) for n in ('spy', 'qqq', 'ief')]); GO = np.column_stack([D[n]['Open'].reindex(cal).to_numpy(float) for n in ('spy', 'qqq', 'ief')]); cedola = np.maximum((C[1:] / C[:-1]) * G[:-1] - G[1:], 0); cedola = np.vstack([np.zeros(3), np.where(cedola > 0.01, cedola, 0)])      # cedola per quota, allo stacco
def vero(intere=False, cap=10000.0, minimo=1.0, paga=True):
    """Quote vere, prezzi non aggiustati, cedole incassate allo stacco, capitale che cresce."""
    cassa_, q, tg0 = cap, np.zeros(3), np.zeros(3); x = []; base = cap; mosse = []; prima_vendere = 0; momenti = 0; lev = []
    def ord_(pz, tg, pt, quando):
        nonlocal cassa_, q, tg0, prima_vendere, momenti
        val = q * pz; E = cassa_ + val.sum(); w = val / E; chi = np.ones(3, bool) if w.sum() > 1.95 else (np.abs(tg - tg0) > 1e-9) | (np.abs(w - tg) > .05); tg0 = tg
        vuole = np.where(chi, tg * E / pz, q); vuole = np.floor(vuole + 1e-9) if intere else vuole; d = vuole - q; d[np.abs(d * pz) < minimo] = 0
        if not d.any(): return
        momenti += 1; compra = (np.maximum(d, 0) * pz).sum(); potere = 2 * E - val.sum(); mosse.append((quando, d * pz / E, compra, potere, E)); prima_vendere += int(compra > potere)
        cassa_ -= (d * pz).sum() + np.abs(d * pz) @ SCARTO + np.maximum(-d * pz, 0).sum() * SEC + np.maximum(-d, 0).sum() * FINRA; q = vuole if False else q + d
    ord_(G[i0 - 1], bn[i0], None, (cal[i0 - 1], 'c'))
    for t in range(i0, len(cal)):
        cassa_ += max(cassa_, 0) * D['cont'][t] + min(cassa_, 0) * DEB / 360 * D['gap'][t] + (q * cedola[t]).sum() * paga
        ord_(GO[t], bs[t], None, (cal[t], 'a'))
        if t + 1 < len(cal): ord_(G[t], bn[t + 1], None, (cal[t], 'c'))
        E = cassa_ + (q * G[t]).sum(); x.append(E / base - 1); base = E; lev.append((q * G[t]).sum() / E)
    return pd.Series(x, index=cal[i0:]), mosse, prima_vendere, momenti, lev
for n, kw in (('frazioni', {}), ('frazioni senza cedole (conto demo)', {'paga': False}), ('quote intere', {'intere': True}), ('quote intere da 30.000 $', {'intere': True, 'cap': 30000.0})):
    x, mo, pv, k, lev = vero(**kw); print(f'{n:36s}', riga(x, c), '| ultimo conto', round(float(np.prod(1 + x)) * kw.get('cap', 1e4)))
    if n == 'frazioni':
        an = len(x) / 252; print('momenti con ordini l anno', round(k / an, 1), 'in cui bisogna vendere prima di comprare', pv, 'in nove anni, l anno', round(pv / an, 1)); print('momenti con almeno un acquisto e una vendita', sum((d > 0).any() and (d < 0).any() for _, d, *_ in mo))
        gg = {}
        for (d0, h), d, *_ in mo: gg.setdefault(d0, {})[h] = d
        st = pd.Series({d0: sum(z['a'][j] * z['c'][j] < 0 for j in range(3)) if len(z) == 2 else 0 for d0, z in gg.items()}).reindex(cal[i0:]).fillna(0); print('giorni con andata e ritorno sullo stesso fondo', int((st > 0).sum()), 'massimo in 5 sedute', int(st.rolling(5).sum().max()), 'verso: compra poi vende', sum(1 for z in gg.values() if len(z) == 2 for j in range(3) if z['a'][j] > 0 > z['c'][j]))
        for h in 'ac': v = [np.abs(d).sum() for (d0, k_), d, *_ in mo if k_ == h]; print({'a': 'apertura', 'c': 'chiusura'}[h], 'ordini', sum((d != 0).sum() for (d0, k_), d, *_ in mo if k_ == h))
# margine: crollo di un giorno che porta al minimo (30%), partendo da 1,9 e da 1,98, e peggior giorno vero
for L in (1.9, 1.98): print('leva', L, 'crollo che fa scattare il margine 30%', round((1 - .3 * L) / (L * .7), 3))
for d in ('2020-03-09', '2020-03-12', '2020-03-16', '2022-06-13', '2018-02-05', '2008-10-15'): t = cal.get_loc(pd.Timestamp(d)) if pd.Timestamp(d) in cal else None; print(d, 'quote di notte', bn[t], 'seduta', bs[t], 'SPY', round((C[t, 0] / C[t - 1, 0] - 1) * 100, 1), 'minimo del giorno', round((D['spy']['Low'].iloc[t] / D['spy']['Close'].iloc[t - 1] - 1) * 100, 1))
# margine minuto per minuto: posizione di notte e di seduta contro il minimo del giorno
L = [D[n]['Low'].reindex(cal).to_numpy(float) for n in ('spy', 'qqq', 'ief')]; L = np.column_stack(L); mn = []
for t in range(i0, len(cal)): w = bs[t]; f = L[t] / GO[t] - 1; v = w * (1 + f); E = 1 + (w * f).sum(); mn.append(E / v.sum() if v.sum() > 0 else 9)
print('margine peggiore al minimo del giorno (conto / posizioni), dai bersagli', round(min(mn), 3), str(cal[i0 + int(np.argmin(mn))].date()), 'minimo di Alpaca 0,30; sopra 0,50 solo all apertura di posizioni nuove')
