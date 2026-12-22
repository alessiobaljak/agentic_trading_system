# Prova 130: revisioni delle stime degli analisti (22 dicembre 2026)

## Riepilogo
**Non eseguibile: dati non al loro giorno** (nelle parole delle regole: «dato non verificabile»). Le fotografie dal 2018 ad aprile 2021
sono state caricate nell'archivio tutte insieme il 21 aprile 2021, fino a 1.200 giorni dopo la loro data. Nessun prezzo scaricato,
nessun rendimento calcolato, esame e criterio del proprietario non applicati, periodo chiuso non aperto.
Non è né una bocciatura né una promozione: il segnale non è stato provato.

## La prova come è scritta
Da `REGOLE.md`: «**Primo passo obbligatorio, prima di ogni rendimento** [...] controllare che 20 fotografie a caso del 2018-2024 siano
state salvate entro 10 giorni dalla loro data. Se l'archivio è stato riempito dopo, o corretto, la prova si ferma «dato non verificabile».»
Scala di tempo prevista: fotografie mensili, ordine alla chiusura del secondo giorno di borsa.

## Cosa è stato fatto
Clonato l'archivio `post-no-preference/earnings` di DoltHub con tutta la sua storia (1.708 salvataggi, dal 21/4/2021 al 20/12/2026) e
letto, salvataggio per salvataggio, quali righe sono state aggiunte, cambiate o tolte (302 salvataggi per tabella, nessuno fallito).
Codice: `verifiche_prova130.py` (non committato).

## Esito del controllo dei giorni di salvataggio
| Controllo | Stime (`eps_estimate`) | Voto (`rank_score`) |
|---|---|---|
| 20 a caso (seme 130) salvate entro 10 giorni | **13 su 20** | **13 su 20** |
| Tutte le 380 fotografie 2018-2024: in tempo / in ritardo | 195 / 185 | 195 / 185 |
| Ultima in ritardo / prima in tempo | 4/4/2021 / 11/4/2021 | 4/4/2021 / 11/4/2021 |
| Da maggio 2021: in tempo, con righe aggiunte dopo | 192, nessuna | 192, nessuna |
| Da maggio 2021: con valori riscritti dopo | nessuna | nessuna (vedi sotto) |

* Le 7 in ritardo fra le 20: 6/2/2018 (1.170 giorni), 22/10/2018 (912), 24/11/2019 (514), 26/1/2020 (451), 24/5/2020 (332),
  10/1/2021 (101), 28/3/2021 (24). Le 13 in tempo sono salvate il giorno dopo.
* Il voto risulta «cambiato» in 53 fotografie del 2021-2022: è il salvataggio del 18/5/2022 che corregge il nome di una colonna
  («mometum» in «momentum»). Confrontate 888.080 righe prima e dopo: nessun valore diverso.
* Stime: unica riga tolta, la fotografia del 12/8/2024, spostata all'11/8 il giorno dopo (il salvataggio lo dichiara).
* File: `risultati/controllo_20_eps_estimate.csv`, `risultati/controllo_20_rank_score.csv`, `risultati/salvataggi_*.csv`,
  `risultati/quadratura_3_casi.csv`, `risultati/correzione_2022_rank_score.csv`.

## Varianti
6 previste, 0 eseguite; registrate in `varianti.csv` come «non eseguita».

| Variante | Regola | Esito |
|---|---|---|
| V1 (fissata per il periodo chiuso) | 50 con revisione a 13 settimane più alta, 100% | non eseguita |
| V2 | SPY + 50% le più alte - 50% le più basse | non eseguita |
| V3 | voto «Strong Buy» e momentum «A» | non eseguita |
| V4 | revisione a 4 settimane | non eseguita |
| V5 | V1 al 150% | non eseguita |
| V6 | le più alte - le più basse, in pari | non eseguita |

## Controlli (200 portafogli a caso, ritardo di un mese, universo a pesi uguali)
Non eseguiti: vengono dopo il controllo che ha fermato la prova. Non esiste quindi una variante migliore né una sensibilità.

## Esame, criterio del proprietario, periodo chiuso
Non applicati. Il periodo chiuso non è stato aperto (`ricerca/aperture.json` non toccato).

## Cosa può sbagliare
* Le date dei salvataggi sono quelle scritte da chi pubblica l'archivio; non c'è un testimone esterno. Vale anche per il dal 2021 in poi.
* Il caricamento tardivo non dimostra che le fotografie 2018-2021 siano false o ritoccate (le date irregolari fanno pensare a una
  raccolta fatta davvero nel tempo): dimostra solo che non si può controllare.
* La copertura all'inizio è scarsa: a febbraio 2018 circa 640 simboli (2.552 righe di stime, 4 per simbolo), contro circa 3.800 nel
  2021. Un universo di 1.000 titoli sarebbe stato coperto solo in parte nei primi mesi.
* Non controllati: la giustezza dei valori delle stime, i frazionamenti, i simboli riusati, i prezzi.

## Anomalie
* Nessun errore nei motori o nei caricatori (non usati).
* La vista `dolt_diff_<tabella>` di Dolt si ferma al cambio di schema del 6/9/2024 e dà un quadro troncato senza avvisare: il
  controllo usa la funzione `dolt_diff` salvataggio per salvataggio.

## Varianti non previste che proporrei (non eseguite)
Una **prova nuova, con regole scritte e committate prima**, sulle sole fotografie verificabili (dal 25/4/2021). Il primo segnale a 13
settimane cade circa ad agosto 2021: restano circa 3 anni e 5 mesi fino al 31/12/2024. Per un t di 3 servirebbe uno Sharpe oltre i
contanti di circa 1,6 (con 7 anni sarebbe bastato circa 1,1): con il criterio dell'esame è molto difficile che passi. Avrebbe senso
solo per il criterio del proprietario o per seguirla in avanti. Il periodo dal 2025 è salvato settimana per settimana.

## Domande aperte
1. Si vuole una prova nuova dal maggio 2021 (con il limite sul t scritto sopra), oppure l'idea resta ferma per mancanza di dati?

## Letture scelte
In `AMBIGUITA.md`.
