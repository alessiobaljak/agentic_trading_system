# Prova 217: ambiguita' chiuse prima di ogni rendimento (scritto il 2026-12-29T21:34:52Z)

Nessun rendimento di nessuna serie era stato calcolato quando queste righe sono state scritte. Letto: regole, scheda, codice delle 12 prove, intestazione e date dei file delle serie
(del file della 176 e di quattro altri si e' vista la prima riga di dati, un solo giorno). Regole salvate in git: `git status` pulito (la storia di git non e' stata letta, per incarico).

## Le 12 serie (punti 1-4 della sezione 2)
| Strategia | colonna | L | la data t va da -> a | interessi sui contanti | costi dentro la serie (dal codice) | cosa si usa |
|---|---|---|---|---|---|---|
| 13 | netto | 1 | chiusura t-1 -> apertura t (data = giorno d'uscita) | no | asta misurata, tassa SEC, prestito corti 3% su 365 | com'e' |
| 20 | CAL vigilia di festa SPY | 1 | chiusura -> chiusura | no | 0,02% per lato, SEC | com'e' |
| 35 | A IBS QQQ | 1 | chiusura -> chiusura (entrata all'apertura) | no | 0,02% per lato | com'e' |
| 50 | B3 | 1 | chiusura -> chiusura | no | 0,015% per lato, SEC | com'e' |
| 56 | 4 | 1 | chiusura -> chiusura | no | 0,01% per lato, SEC | com'e' |
| 60 | V1 | 1,5 | apertura t-1 -> apertura t | si' | 0,01% per lato, SEC, debito Fed + 1% su 365 | **rigenerata**: debito 6,75% su 360 |
| 61 | V1 insieme | 2,5 (SPY 1 + gamba al massimo 1,5) | chiusura -> chiusura | no | gamba 0,05% per lato, debito Fed + 1%, corti 0,3% | **rigenerata**: debito 6,75% su 360, corti 3% |
| 88 | V3_sul_conto | 1 | chiusura -> chiusura | si' | 0,01% per lato, SEC | com'e' |
| 96 | V4 | 1 | chiusura -> chiusura (ordine all'apertura) | si' | commissione 0,05% + scarto 0,01% per lato | com'e' |
| 116 | V5 | 1,25 | chiusura -> chiusura (ordine all'apertura) | si' | 0,02% per lato, SEC, debito 3% su 252 giorni | **rigenerata**: debito 6,75% su 360 |
| 153 | V1_sul_conto | 2 | chiusura -> chiusura | si' (scheda; il conto non ha contanti fermi) | 0,02% per lato, SEC, debito 6,75% su 360 | com'e' |
| 176 | elenco completo, +1 pb per lato | 1 | chiusura t -> apertura t+1 (ammessa) | no | 0,01% per lato, SEC, corti 3% su 360 | com'e' |

* **Costi di scarto e commissione**: si correggono il debito e il prestito dei corti (nominati dalla regola) e ogni costo piu' basso di quello di `stock/README.md`. Tutte le 12 comprano e vendono alle aste, dove il
  README mette scarto 0: i costi di scarto e commissione delle serie sono uguali o piu' alti (il caso piu' grande: la 96, commissione 0,05%) e restano, a sfavore della strategia.
* Per le tre rigenerazioni (in `stock/ricerca/dati/p217/`) prima si rifa' la serie con i costi originali e la si confronta con il file salvato: se non coincide (scarto massimo oltre 1e-6 al giorno) ci si ferma.

## Letture delle regole
1. Calendario: le date di `dati/SPY.csv`; SPY = `Adj Close` (dividendi compresi), chiusura su chiusura.
2. Disponibile: almeno 252 giorni di borsa della strategia datati fino a D-1 (dal suo primo giorno, con gli 0 delle date mancanti).
3. Accesa: composto dei rendimenti degli ultimi N giorni datati fino a D-1, maggiore (stretto) del composto dei contanti (`contanti.py`) per 60, 88, 96, 116, 153; maggiore di zero per le altre.
4. Periodo giudicato: dal secondo giorno di borsa del mese dopo la prima decisione con almeno 8 disponibili (primo giorno con quote) al 31/12/2024; stesso per versioni, confronti e SPY. Si entra da conto tutto in contanti pagando le spese.
   L'ultima decisione usata e' quella di fine novembre 2024.
5. Paniere per il moltiplicatore: rendimento giornaliero = somma w_i r_i + (1 - somma w) contanti; volatilita' = deviazione standard (n-1) degli ultimi 63 giorni fino a D-1. Nessuna accesa: m = 1 (quote zero).
6. Versione D: quote proporzionali a 1/deviazione standard a 63 giorni fino a D-1; chi passa 0,25 resta a 0,25 e l'eccedenza va alle altre accese in proporzione, finche' si puo'. Volatilita' zero: si usa 1e-12 (quindi tetto 25%).
7. Conto: ogni fetta si muove col suo rendimento; il resto (patrimonio - somma delle fette, anche negativo) prende `contanti` del giorno se positivo, paga 6,75%/360 per i giorni di calendario dalla data precedente se negativo (importo a inizio giorno, dopo i cambi).
   Spese: 0,0005 x somma |nuova - vecchia| x L, tolte dal patrimonio (cioe' dai contanti) nel giorno del cambio; la fetta nuova e' m x w x patrimonio prima della spesa. Riduzione del tetto: alla chiusura di t se somma fetta x L / patrimonio > 2 (stretto), eseguita prima del rendimento di t+1; se t+1 e' giorno di ribilanciamento vale il ribilanciamento.
8. Sharpe oltre i contanti: `esame.sharpe(x - contanti)`; rendimento annuo composto e discesa massima sul conto totale (252 giorni l'anno). "Non peggiore": discesa >= quella del confronto.
9. Condizione 3b: `esame(x - spy)` senza `contanti=`, come scritto; Sd = Sharpe delle quattro differenze.
10. Rimescolamento: si permutano le righe accese/spente di A fra le decisioni che entrano nel periodo giudicato (generatore numpy, seme 217); le non disponibili nel mese d'arrivo restano spente.
11. "Anni in perdita oltre gli interessi" e anni parziali: come li conta `esame` (media di x - contanti nell'anno).
12. Sezione 9: quota media = w prima del moltiplicatore, media sui giorni; contributo = somma giornaliera di fetta/patrimonio x rendimento, per anno.

## Correzione: la commissione per azione (scritta il 2026-12-29T21:40:00Z, DOPO aver visto i primi risultati)

**Arriva dopo i primi risultati** (A, B, C, D, confronti, rimescolate e «senza una» gia' calcolati). E' dovuta perche' la sezione 2 punto 4 chiede i costi di `stock/README.md`, e il README (sezione «I dati», riga del
26 dicembre) dice: «Chi usa le aste conta anche 0,0043 $ per azione per lato». Le serie della 13 e della 176 non la contavano e la tabella sopra non lo diceva. Errore rispetto alla regola scritta, non regola nuova.
Segnalato dalla sessione principale. Nient'altro cambia (regole, versioni, motore). I risultati di prima sono in `risultati_senza_commissione/`.
* 13 e 176: per ogni posizione si toglie 2 x 0,0043 / prezzo di chiusura non aggiustato del giorno d'entrata, col peso della posizione (13: 0,5/50; 176: 0,5/25). Prima si rifa' la serie senza commissione e deve coincidere col file.
* Prezzo mancante: 13 barra grezza giornaliera del titolo, se manca l'asta di chiusura, se manca 5 $ (prudente: sotto il prezzo minimo dell'universo). 176 asta di chiusura; se dista oltre il 15% dal prezzo delle 15:45, il
  piu' basso dei due; se manca, il prezzo delle 15:45. Quanti sono si scrive nei risultati.
* Le altre dieci (SPY, QQQ, IEF, TLT, GLD, DBC, UUP): la commissione si aggiunge solo se lo scarto gia' nella serie non la copre (calcolo in `risultati/commissione_etf.csv`).
* `varianti.csv`: le quattro righe di prima restano intatte; si aggiungono quattro righe di annotazione «senza la commissione per azione: superate», poi le quattro nuove.
