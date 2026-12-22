# Prova 139: notizie vecchie ripetute contro notizie nuove (archivio FNSPID), regole scritte prima, 22 dicembre 2026

## Perché
Tetlock 2011, «All the News That's Fit to Reprint: Do Investors React to Stale Information?», Review of Financial Studies: i piccoli investitori reagiscono anche alle notizie già uscite e il movimento torna indietro; Chan 2003, Journal of Financial Economics: dopo una notizia il movimento continua, senza notizia torna. La 90 usava solo gli avvisi ufficiali; il testo delle notizie non è mai stato usato. Archivio: `huggingface.co/datasets/Zihan1004/FNSPID` (`Stock_news/All_external.csv`, 5,7 GB; `nasdaq_exteral_data.csv`, 23 GB).

## Primo passo: controllo dell'archivio (prima di guardare qualunque prezzo dopo una notizia); se fallisce, fermarsi
Visto il 22/12 a campione: date quasi tutte senza ora (mezzanotte); la parte grande arriva al 2020. L'archivio è stato raccolto nel 2023-2024, non giorno per giorno. Quindi:
1. per ogni anno 2016-2023, quota di coppie (titolo, mese) con almeno una notizia fra le 500 più scambiate **di quell'anno** (Alpaca, anche uscite): si giudicano solo gli anni con almeno il 60%, e le uscite coperte si contano a parte;
2. data vera: su 100 risultati trimestrali a caso, la prima notizia deve cadere entro un giorno dalla data del salto di volume in almeno 90 casi;
3. servono almeno 3 anni buoni, altrimenti «non misurabile».
Una notizia datata d si usa solo dalla chiusura di d+1.

## Regole
Novità di un titolo di notizia = 1 meno la somiglianza massima (parole in comune su parole totali, senza parole vuote e nomi della società) con i titoli della stessa società nei 10 giorni prima; «vecchia» = il terzo più simile, «nuova» = il terzo meno simile, soglie calcolate solo sui 12 mesi precedenti. Niente modelli linguistici. Segnale il giorno d se il movimento di d meno SPY supera 2 deviazioni a 63 giorni. Tenuta 5 giorni, 5% per posizione, al massimo 20 per lato, copertura SPY del netto.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | notizie vecchie: si va contro il movimento |
| V2 | notizie nuove: si segue il movimento |
| V3 | V1 e V2 insieme |
| V4 | movimento senza notizia: si va contro (Chan) |
| V5 | SPY 100% più V3 |
| V6 | SPY 100% più solo il lato lungo di V1 (compro le discese con notizia vecchia) |

Controllo: etichette vecchia/nuova rimescolate fra gli eventi (1.000 volte). Periodo chiuso: l'archivio non arriva al 2025, **non si può aprire**; una variante promossa si giudica solo in avanti con le notizie di Alpaca. Versione fissata: **V3**.

## Periodo, esame, costi, consegne (uguali per le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
