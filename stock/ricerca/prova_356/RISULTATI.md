# Prova 356: non misurabile (il controllo a mano non passa)

## Riepilogo
Dei 20 casi estratti a caso, **15 sono programmi nuovi veri di azioni ordinarie; le regole ne chiedono almeno 17**. Mi sono fermato prima di ogni rendimento: nessuna versione eseguita, nessun esame, nessun segnale rimescolato. Esame intero: non fatto. I numeri minimi di casi invece ci sono.

## La prova come e' scritta
`REGOLE.md`: vendita allo scoperto di chi apre un programma per vendere azioni nuove in borsa a poco a poco, coperta con l'IWM; versioni A (126 sedute), B (63), C (SPY sotto, meta' peso).

## Casi contati (2016-2024)
Depositi letti 10.000 (candidati 9.729, falliti 0). **466 casi** (minimo 200).

| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| 22 | 26 | 18 | 30 | 96 | 95 | 58 | 58 | 63 |

Ogni anno almeno 15. Farmaceutiche o ricerca medica: 262. Senza settore nell'intestazione: 5.

### 2019: 30 casi contro i 33 del conteggio (29 in comune)
* Tolti 4: Coeur (215466), Arca (907654), KalVista (1348911), Ra (1481512). Avevano un altro programma nei 365 giorni prima, in depositi che il conteggio non aveva letto (2018, o scartati dai filtri di prezzo).
* Aggiunto 1 (numero SEC 1403752, 5 novembre 2019): scrive `common shares` e non `common stock`; le regole accettano tutte e due le scritte.

## Lettura a mano dei 20 casi (estrazione con seme 356)
Buoni (15): INFI 2016, RVNC 2018, TVTX 2020, OVID 2020, IMVT 2021, BTAI 2021, CLVS 2021, NMRD 2021, WSO 2021, NKTX 2021, SFL 2022 (sostituisce con nuovo importo un programma esaurito: contato buono, al limite), INSM 2024, WEST 2024, INO 2024, GSL 2024.

Non buoni (5):
* SNDX 7/12/2020, MORF 2/5/2023, RVNC 4/3/2024: offerte con sottoscrittori, non programmi. Passano il filtro perche' nei primi 25.000 caratteri citano un programma.
* CDE 17/2/2022: lo stesso accordo del 23 aprile 2020 rimesso in un prospetto nuovo.
* CCS 3/8/2021: il programma del novembre 2019 portato in un prospetto nuovo.

**L'altra lettura possibile**: se "nuovo" vuol dire solo "nessun altro programma nei 365 giorni prima" (la definizione meccanica delle regole), CDE e CCS diventano buoni: 17 su 20, cioe' passa esattamente al limite. Ho scelto la lettura severa (`AMBIGUITA.md`, punto 24). La scelta spetta alla sessione principale; i rendimenti non sono stati guardati.

## Implementazione
`scarico.py`, `settore_universo.py`, `poi.py` (scarichi), `casi.py` (conteggi), `motore.py` (provato solo su un mercato finto), `prova.py` (mai eseguito). Nessun salvataggio in git (non e' compito mio).

## Versioni provate
Zero. Le tre dichiarate sono in `varianti.csv` come non eseguite.

## Risultati per versione e per anno, sensibilita'
Nessuno.

## Anomalie e possibili errori
* Il filtro delle regole (le due scritte nei primi 25.000 caratteri) prende anche offerte ordinarie che citano un programma: 3 casi su 20.
* Il limite dei 365 giorni non riconosce i programmi vecchi rimessi in un prospetto nuovo: 2 casi su 20.

## Versione non prevista che proporrei (non eseguita)
Chiedere che l'apertura sia detta in copertina (nei primi 8.000 caratteri: accordo di vendita e vendite al prezzo di mercato) e scartare i depositi con sottoscrittori o con un accordo datato piu' di 90 giorni prima. E' un segnale diverso: andrebbe scritto come regola nuova prima di ogni rendimento, con un nuovo controllo a mano su casi diversi.

## Domande aperte
1. Il "programma nuovo" del controllo a mano va letto in modo severo (15 su 20, mi fermo) o meccanico (17 su 20, si va avanti)?

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-24). Da sapere se si andasse avanti: il ricavato delle vendite allo scoperto non rende interessi (punto 19), quindi la A perde circa il 2% l'anno che il conto a mente delle regole dava per preso.

## Fatti per la scheda
* Nei 424B5 le parole "at-the-market" e "sales agreement" compaiono anche nelle offerte con sottoscrittori che citano un programma gia' aperto: da sole non dicono che il deposito ne apre uno.
* Un programma di vendita viene spesso rimesso in un prospetto nuovo quando si rinnova la registrazione, anche anni dopo l'accordo.
