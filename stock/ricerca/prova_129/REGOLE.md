# Prova 129: quando tanti dirigenti comprano insieme, più SPY (rimbalzo dopo i crolli), regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Seyhun 1988 (*Journal of Business*), Seyhun 1992 (*QJE*, «Why does aggregate insider trading predict future stock returns?»: fino al 60% della variazione a un anno, 1975-1989); Lakonishok e Lee 2001. I dirigenti comprano in massa quando il prezzo è sceso per paura o per vendite forzate: chi vende è costretto. Evento raro e grande, orizzonte di mesi, dato mai usato (diverso dal margine della 110 e dalle luci di prezzo). Dichiarato: si sa a posteriori che a marzo 2020 comprarono molto; per questo l'esame principale è accompagnato dal 2006-2015, che contiene il 2008.

## Dati
Come la prova 128 (OpenInsider, solo http), acquisti (`xp=1`) e, per V4, vendite (`xs=1`), dal 1/7/2003 al 31/12/2024; SPY e SSO giornalieri (Yahoo). Solo persone con carica. Colonne dei rendimenti futuri buttate. Il calcolo del segnale non usa prezzi delle singole azioni. Si controlla che la copertura 2003-2005 sia continua; se no si parte più tardi e si scrive.

## Segnale (ogni venerdì sera, ordine all'apertura del giorno di borsa dopo)
* **N** = numero di società con almeno un acquisto depositato negli ultimi 63 giorni di borsa (un trimestre intero, per cancellare i periodi di silenzio prima dei conti).
* **rango** = percentile di N fra i valori dei 756 giorni prima (solo passato).
* Si parte a operare quando ci sono 756 giorni (2006-07).

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SPY 100%; 150% se rango almeno 80 |
| V2 | SPY 100%; 200% se rango almeno 90 |
| V3 | SPY 100%; al suo posto SSO 100% se rango almeno 80 (nessun debito) |
| V4 | come V1 con il rapporto società che comprano / (comprano + vendono) al posto di N |
| V5 | come V1 ma la quota in più solo se lo SPY chiude sopra la media a 50 giorni |
| V6 | 50% se rango al massimo 20; 150% se rango almeno 80; 100% altrimenti |

Costi: SPY 0,02% per lato, SSO 0,05%; debito 6,75%. Banda: la quota cambia solo se il rango supera la soglia di 3 punti (evita il va e vieni).

## Controlli
* 1.000 serie del segnale spostate di un numero a caso di settimane (stesso numero e durata degli episodi).
* La regola al contrario (più SPY quando i dirigenti comprano poco).
* Quanti episodi distinti: **meno di 8 nel 2016-2024 = «pochi eventi»**, non candidata.
* Lettura 2006-2015 a parte, non ufficiale (debito al tasso di allora più 1,5%), per il 2008.

## Periodo, esame, consegne (uguali per le prove 128-133)
* Sviluppo: 1/1/2016 (lettura 2006-2015 a parte) - 31/12/2024 (`stock/VAULT.md`, controllo di `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti il giorno prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)` (sempre oltre i contanti): t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016. Niente sconto per il numero delle prove (decisione dell'11 dicembre).
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra quello dello SPY negli stessi giorni E discesa massima non peggiore di quella dello SPY. Si scrivono anche anni, beta, rendimento nel 2018, 2020 e 2022 e nei giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): debito oltre il 100% del conto 6,75% l'anno su 360 giorni; corti: prestito 3% l'anno, dividendi pagati, nessun interesse sul ricavato; margine controllato ogni giorno con chiusura forzata (regole del 19 dicembre), il conto non va sotto zero; somma di lunghi e corti mai oltre 2 volte il conto alla decisione; niente corti di frazioni; tassa SEC 0,00206% sulle vendite.
* Versione **fissata ora** per il periodo chiuso (2/1/2025-11/12/2026): **V1**. Si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede) e revisione, con lo stesso codice.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, test sui conti. Serie controllate (buchi, frazionamenti, simboli riusati, società sparite) prima di entrare.
