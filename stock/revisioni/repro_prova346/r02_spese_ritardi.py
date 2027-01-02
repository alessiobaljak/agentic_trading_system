"""Domande 2, 4 e 5: spese piu' alte, un giorno di ritardo sui fondi, senza 2020-2021, senza una strategia alla volta; anni sul conto e oltre gli interessi."""
from base import *
cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]
f = pd.read_parquet(USC / 'posizioni_notte.parquet'); Y = range(2018, 2025); R = []; S = {}
def riga(nome, x):
    a = {int(k): 100 * float((1 + g).prod() - 1) for k, g in x.groupby(x.index.year)}; o = oltre(x, c); m = misura(x, c, spy); z = x[~x.index.year.isin([2020, 2021])]; zs = spy[z.index]; S[nome] = x
    an = lambda s: 100 * ((1 + s).prod() ** (252 / len(s)) - 1)
    mz = misura(z, c, zs)
    R.append({'caso': nome, 'anno': m['annuo'], 'disc': m['discesa'], 't': m['t'], 'p_a': m.get('p_a'), 'p_d': m.get('p_diff_senza_sconto'), **{str(k): round(v, 1) for k, v in a.items()}, **{f"o{str(k)[2:]}": v[0] for k, v in o.items()}, 'senza20-21': round(an(z), 1), 'd_sz': mz['discesa'], 't_sz': mz['t']})
for rit in (0, 1):
    for nome, e, cm, k in (('spese della prova', 0, 1, 1), ('+0,01%', 1e-4, 1, 1), ('+0,02%', 2e-4, 1, 1), ('+0,03%', 3e-4, 1, 1), ('spese doppie (7b)', 1e-4, 2, 2)):
        nt = notte(f, extra=e, comm=COMM * cm); x, _ = C.gira346(*somma(P3, TERZI), nt=nt, tetto=.9, k=k, ritardo=rit); riga(f"A {nome}{', fondi +1 giorno' if rit else ''}", x)
for e in (0, 1e-4, 2e-4):
    nt = notte(f, extra=e)
    for via in ('conto224', 'vix', 'feste', 'notte'):
        q = {a: b for a, b in TERZI.items() if a != via}; x, _ = C.gira346(*somma(P3, q), nt=None if via == 'notte' else nt, tetto=.9); riga(f"A senza {via} +{1e4*e:g}pb", x)
    x, _ = C.gira346(*somma(P3, {'vix': 0.}), nt=nt); riga(f"notte sola +{1e4*e:g}pb", x)
riga('SPY', spy)
T = pd.DataFrame(R).set_index('caso'); T.to_csv(USC / 'sensibilita.csv'); pd.DataFrame(S).to_csv(USC / 'serie_sensibilita.csv')
pd.set_option('display.width', 330, 'display.max_columns', 40); print('oNN = oltre gli interessi, come nell esame (somma)'); print(T.to_string())
print('interessi', anni(c))
