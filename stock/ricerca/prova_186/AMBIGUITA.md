# Prova 186: letture scelte, scritte il 25/12/2026 prima di qualunque rendimento

## Dati e soglie di arresto (le regole non le danno: fissate qui)
1. CPI: per la decisione della prima seduta del mese m si scarica la versione ALFRED del giorno di calendario prima; CPI(m-2) e CPI(m-3) da quella versione. Se CPI(m-2) non c'è in quella versione, ci si ferma.
2. T5YIE: ultimo valore con data precedente al giorno della decisione.
3. Prezzi: asta di chiusura ufficiale per il rapporto «all»/«raw» della barra dello stesso giorno. Dove asta e barra «raw» distano oltre il 5%: prezzo peggiore per noi e si contano.
4. Ci si ferma se: un giorno di decisione non ha l'asta di uno dei sei fondi o dello SPY; oltre l'1% dei giorni di un fondo è senza asta; il rendimento annuo totale Alpaca di VTIP o VGSH differisce da quello Yahoo di oltre 0,5 punti in un anno (trappola 48). Per gli altri fondi si riporta.

## Conto
5. «Guadagno»: rendimento della coppia sul conto, senza interessi sui contanti, meno spese e prestito. Gambe riportate al 100% (50% nella V3) del conto a ogni asta mensile; dentro il mese i pesi derivano. Spese sul controvalore scambiato; tassa SEC sulle vendite.
6. Prestito: 0,5% l'anno su 360 giorni di calendario sul valore corrente venduto. Le distribuzioni sono nei prezzi aggiustati (incassate da chi è lungo, pagate da chi è corto).
7. Ultima posizione: presa alla prima seduta di dicembre 2024, chiusa al 31/12/2024.
8. Serie: dal giorno dopo la prima decisione (2/2016); i mesi senza posizione contano con rendimento zero.
9. V3: SPY al 100% più le due gambe da 50% nei mesi ricchi e poveri; debito 6,75%/360 sulla parte lunga oltre il 100%; contanti liberi senza interesse; SPY a 0,01% per lato. Si confronta con lo SPY, solo informazione.

## Lettura
10. Condizione 1: rendimento composto annuo almeno 1% (accanto la media annua); t robusto = `in_vigore` di `esame` (20 ritardi), almeno 2.
11. Condizione 2: rendimento composto dell'anno positivo in almeno 7 anni su 9 (2016-2024) **e** rendimento composto annuo positivo togliendo il 2021 e il 2022.
12. Condizione 3: devono stare sopra 0,80 tutte e due (come nella 184 e 185): (a) `esame` con lo sconto per 3 versioni sulla differenza V0 meno «sempre lunga VTIP e corta VGSH»; (b) probabilità che lo Sharpe della V0 superi quello della coppia sempre tenuta.
13. Condizione 4: su STIP contro SHY e TIP contro IEF, con i segnali della V0, media mensile (asta-asta, senza spese) della differenza nei mesi ricchi meno quella nei mesi poveri; deve essere positiva, come quella di VTIP contro VGSH.
14. Rimescolati (seme 186): i valori s dei mesi si permutano dentro lo stesso anno (la stessa permutazione per tutte le soglie). Si contano quanti passano le condizioni 1-3; «dove sta il vero» = rendimento composto annuo della V0 fra i 20. «Vale» se al massimo 1 su 20 passa e il vero supera il 95° percentile.

## Aggiunta del 25/12/2026, dopo lo stop sui dati e prima di ogni rendimento
15. Cambio autorizzato e scritto in fondo a `REGOLE.md`: solo per STIP, nei giorni senza asta, chiusura della barra giornaliera non aggiustata con lo stesso rapporto «all»/«raw». La soglia del punto 4 sulle aste non vale più per STIP (resta quella sulle barre mancanti). Tutto il resto non cambia.
