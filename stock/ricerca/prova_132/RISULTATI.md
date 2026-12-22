# Prova 132: quello che dicono le opzioni di ogni azione (22 dicembre 2026)

## Riepilogo
**Non eseguibile: dati non al loro giorno.** Le catene dal 9/2/2019 ad aprile 2021 sono state caricate nell'archivio tutte insieme il
20 e 21 aprile 2021, fino a circa 800 giorni dopo la loro data. Nessun prezzo delle azioni scaricato, nessun rendimento calcolato,
nessun esame, periodo chiuso non aperto. Non è né una bocciatura né una promozione: il segnale non è stato provato.

## La prova come è scritta e scala di tempo
Da `REGOLE.md`: «Controllo del salvataggio nella storia dell'archivio come nella prova 130» e «Sviluppo: 1/3/2019 [...] - 31/12/2024».
Scala di tempo: una data al mese, ordine alla chiusura del giorno di borsa dopo, tenuta un mese.

## Implementazione
`verifiche_prova132.py` (codice non committato). Letti tutti i 1.124 salvataggi che toccano `option_chain` (su 2.243, dal 20/4/2021 al
22/12/2026). Che le regole siano committate non è stato ricontrollato con git: il brief vieta di leggerne la storia.

## Esito del controllo dei giorni di salvataggio
| Controllo (in tempo = entro 10 giorni, come nella prova 130) | Risultato |
|---|---|
| 20 date a caso del 2019-2024, seme 132 | **12 su 20** in tempo (le 8 in ritardo: da 100 a 634 giorni) |
| Tutte le 849 date fino al 31/12/2024 | 604 in tempo, **245 in ritardo** |
| Ultima in ritardo / prima in tempo | 9/4/2021 / 12/4/2021 |
| Prima data salvata giorno per giorno | 21/4/2021 (dal 12 al 19/4 sono nel caricamento in blocco, ma entro 10 giorni) |
| Dal 12/4/2021: ritardo massimo, aggiunte o riscritture dopo 10 giorni | 9 giorni, nessuna |
| Dal 21/4/2021 al 2024: salvate il giorno dopo | 587 su 604 (7 a 2 giorni, 10 fra 3 e 7) |
| Valori riscritti in tutta la storia | nessuno (0 righe cambiate) |
| Righe tolte in tutta la storia | 89.524: la data 30/5/2022 (festa di borsa), tolta 2 giorni dopo |
| Date di fine mese (quelle che la prova userebbe) | 71: 45 in tempo, **26 in ritardo**; prima in tempo 30/4/2021, poi tutte salvate il giorno dopo |

File: `risultati/controllo_20_option_chain.csv`, `risultati/salvataggi_option_chain.csv`, `risultati/date_mensili.csv`,
`risultati/quadratura_3_casi.csv`.

## Quanto resta
| Inizio | Anni fino al 31/12/2024 | Sharpe oltre i contanti per un t di 3 (circa) |
|---|---|---|
| Come scritto, 1/3/2019 (non verificabile) | 5,84 | 1,24 |
| **Dai dati buoni, primo ordine 3/5/2021** | **3,66** | **1,57** |

V4 parte un mese dopo (3,58 anni, 1,59). La stima usa t = Sharpe per radice degli anni; l'esame usa il t robusto, che corregge per i
giorni legati fra loro. Serve anche ogni anno positivo, 2022 compreso.

## Stima dello scarico
Non fatta: il brief la chiedeva solo con dati buoni. Per inciso, la copia intera dell'archivio delle opzioni è già sulla macchina
(`dati/options`, 8,6 GB, circa 90 secondi di scarico): le circa 21.000 richieste da 17 secondi non servono più. Mancherebbero i prezzi
Alpaca, non misurati.

## Varianti
6 previste, **0 eseguite**; registrate in `varianti.csv` come «non eseguita (solo controllo dei dati)».

| Variante | Regola | Esito |
|---|---|---|
| V1 | 30 con inclinazione più bassa | non eseguita |
| V2 | SPY + 50% le più basse - 50% le più alte | non eseguita |
| V3 | 30 con scarto più alto | non eseguita |
| V4 | SPY + 50% scarto più cresciuto - 50% più calato | non eseguita |
| V5 (fissata per il periodo chiuso) | somma dei ranghi | non eseguita |
| V6 | V5 al 150% | non eseguita |

## Risultati, variante migliore, sensibilità
Non esistono: la prova si è fermata prima. Controlli (portafogli a caso, universo a pesi uguali, ritardo) non eseguiti.

## Anomalie e cosa può sbagliare
* Le date dei salvataggi sono quelle scritte da chi pubblica l'archivio, senza testimone esterno (vale anche dal 2021 in poi).
* Il caricamento in blocco non dimostra che i dati 2019-2021 siano ritoccati: solo che non si può controllare.
* Nel 2019 le date sono settimanali e quasi tutte di **sabato** (46 su 48); dal 2020 a metà 2024 lunedì, mercoledì e venerdì.
* Un buco oltre i 7 giorni dopo aprile 2021: dal 29/7 al 12/8/2024.
* Nessun errore nei motori o nei caricatori (non usati).
* Due comandi con percorsi relativi o con una variabile sono stati bloccati dal controllo delle aree; rifatti con percorsi interi
  dentro la cartella della prova.

## Varianti non previste che proporrei (non eseguite)
Una **prova nuova, con regole scritte e committate prima**, sulle sole date verificabili (primo ordine 3/5/2021), con le voci di
`AMBIGUITA.md` chiuse. Con 3 anni e 8 mesi il t di 3 chiede uno Sharpe di circa 1,57: difficile che passi l'esame; può avere senso per il
criterio del proprietario o per seguirla in avanti.

## Domande aperte
1. Si vuole una prova nuova dal maggio 2021 (con il limite sul t scritto sopra), oppure l'idea resta ferma per mancanza di dati?

## Letture scelte
1. «Entro pochi giorni» = entro 10 giorni di calendario fra la data dei dati e il primo salvataggio che contiene le righe (come la prova 130).
2. Il campione di 20 è estratto fra le 849 date del 2019-2024; l'esito non dipende dal seme (245 date su 849 sono in ritardo).
3. Nessun accorciamento del periodo dopo aver visto il controllo: sarebbe riscrivere le regole.
4. Le altre letture proposte sono in `AMBIGUITA.md`, nessuna applicata a un calcolo.
