import json, numpy as np, pandas as pd
d = json.load(open('dettaglio.json')); P = lambda x: f"{x*100:+.2f}%"
man = open('controllo_mano.md').read()
T = {v: pd.read_csv(f'operazioni_{v}.csv') for v in "ABC"}
anni = range(2016, 2025); o = []
a = d["A"]; e = a["esame"]
o.append(f"""# Prova 002: risultati (2016-2024)

## Riepilogo
**{e['scritta']}**. Si giudica la versione A. Il 2025-2026 non è stato letto.

| Condizione | Numero (A) | Esito |
|---|---|---|
| Guadagno netto positivo dopo tutte le spese | {P(e['rendimento_annuo'])} l'anno (10.000 $ -> {a['fine']:,.0f} $) | sì |
| Nessun anno in perdita | in perdita 2016, 2018, 2022 | no |
| t robusto almeno 3 | {e['t_robusto']:.2f} | no |
| Probabilità che non sia fortuna almeno 0,80 | {e['probabilita']:.2f} (tre versioni) | no |

## La prova come è scritta
`REGOLE.md` (non toccata). Letture e posto di ogni spesa: `AMBIGUITA.md`, scritte prima di ogni rendimento.

## Implementazione
`prova.py` (segnali e conto), `calcola.py` (tre versioni, registro, serie), `controllo_mano.py`, `rapporto.py`; strumenti comuni `dati.py`, `spese.py`, `esame.py` non modificati. Commit di partenza: {open('varianti.csv').read().split(chr(10))[1].split(',')[1]} (il codice della prova non è ancora salvato in git). Nessun numero casuale nel calcolo; il seme 2 sceglie solo le tre operazioni del controllo.

## Controllo a mano (fatto prima del calcolo intero)
Tre operazioni di A scelte a caso, rifatte leggendo direttamente prezzi, tabella delle differenze e tassi. Ore di New York. I prezzi e il dettaglio notte per notte sono in `forex/ricerca/dati/p002/controllo_a_mano.txt` (fuori dal repository).

| Coppia | Lato | Entrata | Uscita | z | Movimento del prezzo | Lordo in dollari | Differenza entrata + uscita (intere, se ne paga metà) | Scarto | Notti / interessi | Netto a mano | Netto del programma |
|---|---|---|---|---|---|---|---|---|---|---|---|
{man}
Coincidono tutte e tre.

## Versioni provate
Tre (registro `varianti.csv`): A = 20 giorni, soglia 2, durata 20 (fissata); B = 60, 2, 40; C = 20, 1,5, 20.

## Risultati per versione
| | A | B | C |
|---|---|---|---|""")
def riga(n, f): o.append(f"| {n} | " + " | ".join(f(v, d[v]) for v in "ABC") + " |")
riga("Operazioni (l'anno)", lambda v,x: f"{x['n']} ({x['n']/9:.0f})")
riga("Rendimento l'anno", lambda v,x: P(x['esame']['rendimento_annuo']))
riga("Discesa più grande", lambda v,x: P(x['esame']['discesa_max']))
riga("Sharpe (260 giorni)", lambda v,x: f"{x['esame']['sharpe']:.2f}")
riga("t robusto", lambda v,x: f"{x['esame']['t_robusto']:.2f}")
riga("Probabilità che non sia fortuna", lambda v,x: f"{x['esame']['probabilita']:.2f}")
riga("Anni in perdita", lambda v,x: ", ".join(map(str,x['esame']['anni_in_perdita'])))
riga("Operazioni in guadagno", lambda v,x: f"{x['vinte']*100:.0f}%")
riga("Lordo medio / netto medio per operazione (punti base)", lambda v,x: f"{T[v].lordo.mean()*1e4:.1f} / {T[v].netto.mean()*1e4:.1f}")
riga("Giorni di scambio tenuti in media", lambda v,x: f"{x['durata_media']:.1f}")
riga("Uscite per ritorno / durata / fine periodo", lambda v,x: " / ".join(str(x['motivi'].get(k,0)) for k in ('ritorno','durata','fine periodo')))
for n,k in (("Movimento lordo (somma, % del conto)","gross"),("Differenza fra i prezzi pagata","diff"),("Scarto degli ordini pagato","scarto"),("Interessi della notte pagati","int_pag"),("Interessi della notte incassati","int_inc")):
    riga(n, lambda v,x: P(x['voci'][k]*(1 if k in('gross','int_pag','int_inc') else -1)))
riga("Netto, somma dei giorni", lambda v,x: P(pd.read_csv(f'serie_{v}.csv').netto.sum()))
riga("Leva più alta raggiunta", lambda v,x: f"{x['leva_max']:.2f}")
riga("Operazione peggiore", lambda v,x: f"{P(float(x['peggiore_op']['netto']))} ({x['peggiore_op']['coppia']}, {x['peggiore_op']['entrata_utc'][:10]})")
riga("Giorno peggiore del conto", lambda v,x: f"{P(x['peggior_giorno'][1])} ({x['peggior_giorno'][0]})")
o.append("\nLe voci delle spese sono in percentuale del conto di ciascun momento, sommate operazione per operazione.\n\n## Per anno\n| Anno | A | B | C | Operazioni entrate A / B / C |\n|---|---|---|---|---|")
for y in anni:
    o.append(f"| {y} | " + " | ".join(P(d[v]['esame']['per_anno'][str(y)]) for v in "ABC") + " | " + " / ".join(str((pd.to_datetime(T[v].entrata_utc).dt.year==y).sum()) for v in "ABC") + " |")
o.append("\n## Per coppia (contributo al conto, somma; operazioni; peggiore)\n| Coppia | A | B | C |\n|---|---|---|---|")
for c in "AUDNZD AUDCAD NZDCAD EURGBP EURCHF".split():
    o.append(f"| {c} | " + " | ".join(f"{P(d[v]['coppia'][c]['contributo'])}; {d[v]['coppia'][c]['operazioni']}; {P(d[v]['coppia'][c]['peggiore'])}" for v in "ABC") + " |")
o.append("\nVersione A per anno di uscita e coppia (somma dei contributi delle operazioni chiuse in quell'anno; non coincide esattamente con l'anno di calendario):\n\n| Anno | AUDNZD | AUDCAD | NZDCAD | EURGBP | EURCHF |\n|---|---|---|---|---|---|")
for y,g in a['per_anno_coppia'].items():
    o.append(f"| {int(float(y))} | " + " | ".join(P(g.get(c,0)) for c in "AUDNZD AUDCAD NZDCAD EURGBP EURCHF".split()) + " |")
o.append("\n## Per valuta (somma dei contributi delle coppie che la contengono; ogni operazione conta per tutte e due le valute)\n| Valuta | A | B | C | Esposizione più alta in A (volte il conto) |\n|---|---|---|---|---|")
for q in "AUD NZD CAD EUR GBP CHF".split():
    o.append(f"| {q} | " + " | ".join(P(d[v]['valuta'][q]) for v in "ABC") + f" | {a['espo_max'].get(q,0):.2f} |")
o.append(f"""
EURGBP da sola dà {P(a['coppia']['EURGBP']['contributo'])} su un totale di {P(pd.read_csv('serie_A.csv').netto.sum())} in A: senza quella coppia le altre quattro insieme sono in perdita. Nessuna coppia è stata tolta.

## Conti accanto (non decidono e non sono versioni)
| | A | B | C |
|---|---|---|---|""")
for k in a['extra']:
    riga(f"{k}: rendimento l'anno; t; probabilità; anni in perdita", lambda v,x: f"{P(x['extra'][k]['rend'])}; {x['extra'][k]['t']:.2f}; {x['extra'][k]['p']:.2f}; {', '.join(map(str,x['extra'][k]['anni']))}")
o.append("\n| Giorno (rendimento del conto) | A | B | C | Posizioni di A aperte quel giorno (+1 comprata, -1 venduta) |\n|---|---|---|---|---|")
for g in a['giorni_brutti']:
    o.append(f"| {g} | " + " | ".join(P(d[v]['giorni_brutti'][g]) for v in "ABC") + f" | {', '.join(a['posizioni'][g])} |")
o.append("| 2015-01-15 | fuori periodo | fuori periodo | fuori periodo | i dati partono dal 2016 |")
o.append("\n## Sensibilità alle versioni vicine\nFinestra più lunga (B) rende di più ma perde in quattro anni; soglia più bassa (C) rende meno di A. Nessuna delle tre passa.\n\n## Anomalie e possibili errori")
o.append(f"""* Nessun errore trovato negli strumenti comuni. Controllo dei prezzi (81 coppie-anno usate, conversioni comprese): nessun doppione né candela incoerente, al massimo 3 prezzi isolati scartati in un anno.
* Giorni senza p per coppia (su 2336): {', '.join(f"{c} {k['senza_p']}" for c,k in a['conte'].items())}. Entrate perse per prezzo mancante in A: {sum(k['entrate_perse'] for k in a['conte'].values())} (B {sum(k['entrate_perse'] for k in d['B']['conte'].values())}, C {sum(k['entrate_perse'] for k in d['C']['conte'].values())}). Uscite oltre le 11:10 in A: {sum(k['uscite_ritardate'] for k in a['conte'].values())}.
* Un'uscita per durata di C (EURGBP, prevista il 30/11/2020) è avvenuta al primo prezzo disponibile, il giorno di scambio dopo.
* La leva supera di poco 5 (massimo {max(d[v]['leva_max'] for v in 'ABC'):.2f}): le posizioni sono di 1 volta il conto all'entrata e le perdite successive riducono il conto. Le regole dicono «al massimo 5 volte»: nessun ritaglio applicato (lettura 6).
* Le operazioni sono molte più della stima delle regole (circa 52 l'anno in A contro 35): non cambia nulla nella prova.
* Il moltiplicatore per 3 nei dati forti non è applicato nel conto giudicato (lettura 10); applicato a tutti gli ordini, A passa in perdita: l'esito «no» non cambia.
* La conversione in dollari usa la chiusura del giorno (`in_dollari`), successiva di qualche ora allo scambio: tocca solo la conversione, non il segnale.

## Versioni non previste che proporrei (non eseguite)
Nessuna: scegliere coppie o parametri dopo aver visto questi numeri sarebbe adattamento.

## Domande aperte
Nessuna.

## Non verificato
Revisione indipendente; calendario dei dati forti e delle riunioni; differenze e scarto sono quelli della tabella comune (non rimisurati); solo tre operazioni rifatte a mano; 2025-2026 non letto.

## Letture delle regole scelte
Le dieci di `AMBIGUITA.md`.
""")
open('RISULTATI.md','w').write("\n".join(o))
