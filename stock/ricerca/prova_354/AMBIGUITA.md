# Prova 354, letture delle regole chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 23:36 (ora universale), dal ricercatore. Nessun rendimento calcolato prima.

## Controllo dei casi, prima dei rendimenti
* Casi della versione A (segnale) per anno: 2016 17, 2017 23, 2018 30, 2019 25, 2020 33, 2021 85, 2022 7, 2023 8, 2024 17. Totale 245, minimo 100: **c'è**. Sono candidati, prima della regola sulle vendite dopo un calo e dei posti liberi.
* Universo: 903 debutti (di cui 31 presi da Alpaca perché non nel file dei prezzi; 16 dei 245 casi). In tutto 122 debutti con serie presa da Alpaca, quasi tutti sotto le soglie.
* Debutti senza prezzi né nel file né su Alpaca: 34 (per 12 non è stato letto il simbolo di copertina).
* Debutti con scambi da 2 milioni ma senza prezzo di collocamento letto: 44, fuori dall'universo.
* 20 casi di anni diversi dal 2019 letti a mano (FRTA, TUSK, JAG, GPMT, NIU, BILI, ILPT, GHLD, WISH, DNK, OPT, RENT, YMM, HRT, IHS, VEI, THRX, OB, HAYW, SONX), più 6 del 2022-2024 (PFHC, NMRA, FLX, TEM, AMLX, BOLD): prezzi tutti giusti.
* 2019: i 20 casi dello scout ci sono tutti (GOTU qui è GSX, KRRO è FREQ: nome di allora). CHNG è letto 13 $ e resta fuori. In più 5: AVDR e GNLN (presi da Alpaca), RUHN e WSG (serie trovata col simbolo di copertina), LINX (anche lei trovata col simbolo; prezzo corretto a mano da 36 reais a 9,40 $). Quindi 25 invece di 20.

## Aggiunta del 2 gennaio 2027, circa le 01:15, sempre prima dei rendimenti
Le serie di `barre_tutte.parquet` con giorni mancanti nelle prime 30 sedute (KALA 2017, TBIO 2018) sono sostituite con le barre di Alpaca. Casi di A: 244 (2018: 29 invece di 30); universo 902.

## Dati
1. Prezzo e copertina: le stesse espressioni di `conta_scout.py` sulle prime 40.000 lettere. «Società veicolo»: non conta la clausola «blank check preferred stock».
2. «Prima 424B4 nell'anno con initial public offering»: lette anche le successive quando la prima non lo dice.
3. Serie di prezzi: prima il file col simbolo di copertina, poi il file col legame per società (cambi di simbolo), poi Alpaca con `asof` = deposito + 15 giorni.
4. Rilettura a mano quando chiusura del primo giorno diviso prezzo è fuori 0,4-5: correzioni in `prezzi_a_mano.csv`. Offerte di sole unità: nessun prezzo delle ordinarie, fuori.
5. I 44 senza prezzo restano fuori (come nel conteggio delle regole). Un comando per guardare il testo di tre di quelle copertine è stato fermato dal blocco sulle prove indipendenti e non è stato rifatto.
6. Debutti la cui uscita cadrebbe dopo il 31/12/2024: esclusi. Serie finita prima (titolo uscito dalla borsa): si ricompra all'ultimo prezzo vero.

## Regole del conto
7. Calo del 10% (regola 201): si salta se il **minimo** della 9ª o della 10ª seduta è del 10% o più sotto la chiusura prima (per C: 19ª e 20ª). Si riporta quante sarebbero con le sole chiusure.
8. Quantità decise la sera prima: 18% del conto / chiusura della 10ª (20ª), quote intere; IWM per la stessa somma, alla quota intera più vicina.
9. «I più scambiati»: mediana degli scambi delle sedute 1-10. Un posto si libera dal giorno dopo l'uscita. Chi resta senza posto è perso.
10. Oltre il 200% alla chiusura: l'asta dopo tutte le posizioni si riducono fino al 200%.
11. Interessi sui contanti: tasso dei buoni a 3 mesi su conto meno valore di IWM comprato; il ricavato delle vendite allo scoperto non rende.
12. Periodo del conto e dello SPY: tutte le sedute dal 4/1/2016 al 31/12/2024.
13. Segnale rimescolato: per ogni anno d'entrata tante estrazioni quanti i candidati di A di quell'anno, fra tutti i debutti dell'universo (segnalati compresi), poi stesse regole (201, posti, spese). Seme 354.
14. «Senza i difficili di oggi»: restano i simboli che `titoli_alpaca.csv` segna facili da prestare. «Entrata a mercato»: prezzo d'apertura della barra, 0,05% contro su tutte e due le gambe.

## Dove sta ogni costo (`stock/README.md`), nel file `prova.py`
* Commissione 0. Tassa SEC 20,60 $ per milione e tassa FINRA 0,000166 $ per azione (massimo 8,30) sulle vendite: `tasse()`.
* 0,0043 $ per azione per lato: `AZIONE`. Aste senza scarto; ripiego sulla barra solo se l'asta manca (contato).
* Prestito 3% l'anno sul valore di ogni giorno, per giorni di calendario: `PRESTITO`.
* Dividendi: dal rapporto fra chiusure corrette e grezze (a carico di chi è venduto, incassati su IWM).
* Debito 6,75% su 360 giorni sui comprati oltre il 100% del conto: `DEBITO`.
* Margine minimo dei corti e 30% sul fondo, chiusura forzata: variabile `serve`.
* Tetto 200%: `TETTO`. Operazioni volontarie da 100 $: nessuna. Quote intere: `math.floor`.
