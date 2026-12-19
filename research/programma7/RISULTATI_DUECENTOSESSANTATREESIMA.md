# Risultati prova 263 (BY): Bitcoin ed Ether in acquisto quando i conti di Bybit sono in maggioranza venditori

## Riepilogo
**Non promettente, né A né B.** Il dato di Bybit per BTC ed ETH ha un buco di un giorno (18 agosto 2021) e comincia ad agosto e ottobre 2020: la finestra piena di 365 giorni
per tutte e due le monete c'è solo dal 18 agosto 2022, quindi la prova gira su 864 giorni (2,4 anni, 2022 solo da agosto), non su 4 anni.
A: +79,4%, discesa -40,1%, Sharpe 0,94, 30% dei giorni in mercato. B: +42,9%, discesa -29,5%, Sharpe 0,63. Bitcoin ed Ether tenuti sempre (metà e metà): +158,3%, -38,6%, Sharpe 1,02.
Esame in vigore: A t robusto 1,56, probabilità 0,02, 2022 negativo; B t 1,15, probabilità 0,00, 2022 negativo. A mercato fermo: A t 0,59, B t -0,06 (serve almeno 2): no per tutte e due.

## La prova come è scritta e scala di tempo
«Ogni giorno alle 00:00 con il rapporto fino alle 00:00: se la quota di conti in vendita su BTCUSDT (ETHUSDT) è nel terzo più alto dei 365 giorni prima (rango su finestra mobile),
si compra quel perpetuo con il 100% del conto (50% e 50% se tutti e due), altrimenti contanti; a mercato, funding vero, spese e scarto della prova 185. 2 varianti fisse: A la quota
dell'ultimo giorno, B la media di 3 giorni.» Condizione «a mercato fermo» come 208-210, t robusto almeno 2. Scala: giornaliera (apertura 00:00 UTC, segnale del giorno prima);
esame sulle settimane lunedì-domenica come F5. Regole: `research/programma7/DUECENTOSESSANTATREESIMA.md` (f16ecbd).

## Implementazione
`research/programma7/duecentosessantatreesima.py` (non committato; commit di base f16ecbd). Dati: `ops/results/bybit/rapporto_2020..2024.csv.gz` (colonna `quota_vendita`),
prezzi e funding di Binance da `vault.pannello_sviluppo()`, costi del motore (0,05% a mercato + 0,01% di scarto = 0,06% a giro, per BTC ed ETH). Il peso cambia fra 100% e 50/50
e il costo è sulla variazione di peso. Seme 263 (la prova non ha parti casuali).

## Varianti provate
2 (A, B) più i riferimenti R0 (BTC 50% ed ETH 50% sempre), BTC sola e ETH sola, e il cancello 0. Registro: `research/trials/duecentosessantatreesima.csv` (6 righe).

## Copertura (cancello 0)
BTC dal 5 agosto 2020, ETH dal 22 ottobre 2020; giorni per anno 2021 364, 2022 365, 2023 365, 2024 366 per tutte e due; unico giorno mancante dopo l'inizio: 18 agosto 2021 (entrambe).
Finestra piena a 365 giorni: BTC dal 4 agosto 2021 ma il buco la rompe, ETH dal 18 agosto 2022; periodo comune dal 18 agosto 2022 (A, 867 giorni di segnale), 20 agosto (B); primo acquisto possibile il giorno dopo.

## Risultati (864 giorni, 19 agosto 2022 - 31 dicembre 2024)
| serie | rendimento | discesa | Sharpe 365 | giorni in mercato | spese l'anno | anni 2022 (da agosto) / 2023 / 2024 |
|---|---|---|---|---|---|---|
| BTC+ETH sempre (R0) | +158,3% | -38,6% | 1,02 | 100% | 0,05% | -22,3% / +105,7% / +61,6% |
| BTC sempre | +259,1% | -29,9% | 1,33 | 100% | 0,05% | -22,6% / +136,5% / +96,2% |
| ETH sempre | +73,4% | -48,1% | 0,69 | 100% | 0,05% | -23,1% / +75,8% / +28,3% |
| A | +79,4% | -40,1% | 0,94 | 30% | 3,75% | -26,0% / +87,8% / +29,1% |
| B | +42,9% | -29,5% | 0,63 | 30% | 2,31% | -7,8% / +46,8% / +5,6% |

Costo per giro 0,06%. Esame in vigore (`asticella.esame`): A «NON PROMETTENTE: anni non positivi 2022; t robusto 1,56 sotto 3; probabilità 0,02 sotto 0,80» (192 settimane efficaci);
B «anni non positivi 2022; t 1,15; probabilità 0,00». A mercato fermo (m = 0,182% al giorno di Bitcoin netto di funding, esposizione 1 se in mercato): A media +0,027% al giorno, t robusto 0,59;
B +0,001%, t -0,06; condizione NO per tutte e due. Rispetto a BTC+ETH sempre tenuti: Sharpe sotto per A e B, rendimento sotto per A e B. Correlazione settimanale con F5: A -0,15, B -0,08.

## Variante migliore e sensibilità
A ha rendimento e Sharpe più alti di B ma nessun criterio passa; B perde meno nel 2022. Nessun criterio è vicino alla soglia. Nessuna variante vicina provata.

## Anomalie e possibili errori di motore o dati
Nessun errore di motore. Dato: un giorno mancante (18 agosto 2021) sia su BTC sia su ETH; il dato parte dopo il 1° gennaio 2020, quindi la finestra che «parte dal 2020» non è piena nel 2021.

## Varianti non previste che proporrei (non eseguite)
Finestra più corta o con una tolleranza ai giorni mancanti, che darebbe quasi 4 anni (da agosto 2021 per BTC); solo Bitcoin da agosto 2021. Non eseguite.

## Domande aperte
Vedi sotto: le letture scelte.

### Letture che ho dovuto scegliere
1. Finestra dei 365 giorni: piena (tutti i 365 giorni validi), come la finestra a 90 giorni della 261; con il buco del 18 agosto 2021 il periodo comune parte il 18 agosto 2022, non il 1° gennaio 2021.
2. Rango = quota di valori della finestra sotto il valore di oggi più metà dei pari, finestra di 365 giorni che finisce nel giorno del segnale (compreso); «terzo più alto» = rango da 2/3.
3. Quota usata = `quota_vendita`; B = media dei 3 giorni che finiscono il giorno del segnale, poi rango su 365 valori di quelle medie.
4. Peso 100% se una sola moneta, 50/50 se tutte e due (la 261 usa sempre 0,5 per moneta); costo sulla variazione del peso.
5. A mercato fermo: m = media giornaliera della gamba di Bitcoin (netta di funding) sul periodo; esposizione 1 se almeno una moneta in posizione; serie netta meno e·m, composta in settimane; t robusto con `asticella._robusto` (4 ritardi), come la 210.
6. Esame sulle settimane lunedì-domenica, come la 261, dai lunedì di F5 dopo il primo giorno.
