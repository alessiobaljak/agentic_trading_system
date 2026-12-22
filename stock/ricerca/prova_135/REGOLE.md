# Prova 135: i giorni degli annunci importanti (prezzi al consumo, lavoro, banca centrale), regole scritte prima, 22 dicembre 2026

## Perché
Savor e Wilson 2013, «How Much Do Investors Care About Macroeconomic Risk?», Journal of Financial and Quantitative Analysis: nei giorni di inflazione, lavoro e banca centrale il mercato rende molto più che negli altri (nello studio circa 11 punti base contro 1): è il premio per chi tiene il rischio nel giorno della notizia; paga chi si toglie prima. La leva si usa solo una trentina di giorni l'anno, quindi il debito costa poco. La 17 e la 83 hanno provato solo la banca centrale; i giorni di prezzi e lavoro non sono mai stati provati come calendario (la 90 cita Savor per le notizie delle società). Dichiarato: studio vecchio di oltre dieci anni, il vantaggio può essere consumato.

## Primo passo: controllo delle date
Date di pubblicazione da `alfred.stlouisfed.org/release/downloaddates?rid=10&ff=txt` (prezzi al consumo) e `rid=50` (rapporto sul lavoro): rispondono il 22/12. Banca centrale: calendario di federalreserve.gov (solo riunioni programmate). Il file può contenere anche date di revisioni (per esempio febbraio: due date): si tiene solo il comunicato mensile, controllato a mano per ogni mese (12 per anno per serie). Le date sono annunciate con mesi di anticipo; i rinvii noti solo dopo si contano e si scrivono.

## Varianti (6); giorno d = giorno dell'annuncio, acquisto all'asta di chiusura di d-1, vendita alla chiusura di d
| V | Regola |
|---|---|
| V1 | solo nei giorni d (tutti e tre gli annunci): SPY al 200%, negli altri contanti |
| V2 | SPY 100% sempre, più un altro 100% nei giorni d |
| V3 | come V2, solo prezzi e lavoro |
| V4 | come V2, la parte in più in IWM |
| V5 | come V2, la parte in più solo se la chiusura di d-2 dello SPY è sopra la media a 200 giorni |
| V6 | come V2, la parte in più comprata all'apertura di d e venduta alla chiusura |

Prezzi Yahoo (SPY, IWM, con dividendi). Controlli: date a caso, stesso numero per anno (1.000 volte); il giorno d+1. Giudizio 2016-2024; 1997-2015 solo come informazione. Costo a 0,02% per lato, accanto 0 (aste). Versione **fissata ora** per il periodo chiuso: **V2**.

## Periodo, esame, costi, consegne (uguali per le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
