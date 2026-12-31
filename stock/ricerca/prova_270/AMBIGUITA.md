# Prova 270: ambiguità chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 01:24 UTC (il calcolo è stato scritto e lanciato dopo, dalle 01:25). A quell'ora erano stati fatti solo lo scarico dei dati, i controlli dei prezzi e i flussi
della tavola: nessun rendimento di strategia, di SPY o di fondi.

## Segnale e tavole
1. «Anno A» è l'anno del giorno della decisione: il 31/12/2015 usa la tavola 2013, le decisioni del 2016 la tavola 2014, quelle del 2024
   la tavola 2022. «Pesi per il 2016 e il 2024» = tavole 2014 e 2022.
2. Tavola di impiego: righe = prodotti (chi vende), colonne = settori (chi compra). Vendite del fondo k al fondo l = dollari delle righe
   di k nelle colonne di l; acquisti = il contrario. I valori «...» valgono zero.
3. I settori fuori dalla tabella fondo-settore e i flussi dentro lo stesso fondo si tolgono; i pesi si rifanno sul resto.
4. La tavola è a prezzi di acquisto: il commercio al dettaglio (XRT: 441, 445, 452, 4A0) non vende niente come prodotto, quindi XRT non ha
   clienti. Lettura: in V1 e V2 il segnale di un fondo con un solo lato è quel lato; in V3 XRT non ha segnale e non si sceglie.
   IHF ha vendite agli altri fondi di pochi milioni: si tiene com'è (nessuna soglia).
5. Rendimento del mese: chiusura rettificata dell'ultimo giorno del mese contro quella dell'ultimo giorno del mese prima.
6. Segnali uguali: ordine alfabetico del simbolo.

## Esecuzione e conto
7. Prima operazione all'apertura del 4/1/2016, ultimo giorno il 31/12/2024 (la decisione del 31/12/2024 si eseguirebbe nel 2025: non si usa).
8. Il prezzo d'asta è l'apertura di Yahoo (non verificata contro l'asta ufficiale). Rettificata: Open x AdjClose / Close.
9. Ogni mese tutte le posizioni tornano ai pesi scritti (anche SPY in V2). I lunghi sono a quote frazionarie, i corti a quote intere
   (arrotondate per difetto) col prezzo vero.
10. Prezzo vero = Close di Yahoo x i rapporti dei frazionamenti successivi al giorno. Fino al 2024: dagli eventi di Yahoo. Dopo il 2024:
    fattore 2 per XLB, XLE, XLK, XLU (incarico) e fattore 3 per ITA (il prezzo di Yahoo al 31/12/2024 è 48,5 $, quello scambiato era circa
    145 $: dalla memoria, **non verificato**). Il fattore conta solo per commissione per azione, tassa FINRA e quote intere dei corti.
11. V2: 50% del conto in totale sui 5 alti (10% l'uno) e 50% sui 5 bassi (10% l'uno), più SPY 100%.
12. Dividendi: dentro la chiusura rettificata (chi è comprato li incassa e li reinveste nello stesso fondo, chi è venduto li paga).
13. SPY e i 24 fondi a pesi uguali: stessa partenza, stessi giorni, stesse spese; SPY si compra una volta e si tiene, i 24 si ripesano ogni mese.

## Dove sta ogni costo di stock/README.md (tutti in calcolo.py)
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna riga |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita, per tutti gli anni |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | su ogni vendita |
| 0,0043 $ per azione per lato (aste) | su ogni ordine, sul numero di azioni vere |
| Scarto e slittamento | 0 perché si entra in asta |
| Corti: prestito 3% l'anno | sui giorni di calendario / 360, sul valore dei corti; accanto, prestito zero |
| Dividendi | punto 12 |
| Offerte volontarie 100 $ | non si applica: sono fondi quotati |
| Debito 6,75% su 360 giorni | sui lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce; accanto, debito compensato |
| Margine | ogni chiusura: 30% sui fondi lunghi, corti il più alto fra 5 $ a quota e 30% (sotto 5 $: fra 2,50 $ e 100%); sotto il minimo si chiude tutto alla chiusura |
| Interessi sui contanti fermi | nessuno |

## Lettura
14. Discesa peggiore sulle chiusure giornaliere; «rende più» = guadagno composto annuo più alto.
15. Due probabilità: (a) `probabilita_di_battere_lo_spy` di `esame` sulla serie con `contanti=`; (b) `esame` sulla serie differenza
    (versione meno SPY) con gli Sharpe delle tre serie differenza e `n_versioni=3`.
16. Rimescolato: ogni mese i segnali di V1 si permutano a caso fra i fondi, 200 giri, seme 270, stessi costi.
17. Esame intero con `giudizio.py`; accanto: giorni efficaci mai sopra i giorni veri, e anni contati come guadagno composto del conto meno
    il guadagno composto degli interessi.
18. Informazione (non versioni, fuori dall'esame): stessa regola col rendimento proprio del fondo; prestito zero; debito compensato.

## Limiti noti
Le tavole sono quelle riviste di oggi. CARZ ha 16 giorni e PEJ 3 a volume zero nel 2015-2024 (prezzi tenuti). Gli ordini frazionari di
Alpaca non entrano nelle aste: il calcolo lo ignora.
