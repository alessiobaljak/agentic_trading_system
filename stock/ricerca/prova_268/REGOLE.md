# Prova 268 — Il ricambio trimestrale dei fondi di settore a pesi uguali: comprare prima di loro

Scritta il 31 dicembre 2026 (strategy-scout), prima di ogni calcolo. Nessun rendimento guardato: solo controllo che i dati esistano.

## Perché dovrebbe funzionare
* XBI, KRE, XOP, XRT, XHB e XME seguono indici S&P di settore a pesi uguali. Alla chiusura del terzo venerdì di marzo, giugno,
  settembre e dicembre riportano i pesi alla pari: **devono** comprare i titoli rimasti indietro e vendere quelli saliti di più. Molti di
  questi titoli sono piccoli e il fondo ne possiede una fetta grande: l'ordine è noto in anticipo (verso e, circa, importo).
* Chi paga: il fondo (cioè chi lo possiede), che deve scambiare in quell'asta, a quel giorno, a qualunque prezzo.
* Indici: «S&P Select Industry Indices Methodology» (spglobal.com/spdji/en/documents/methodologies/methodology-sp-select-industry-indices.pdf):
  ricambio dopo la chiusura del terzo venerdì; pesi fissati sui prezzi del secondo venerdì (le versioni del 2025 dicono il mercoledì
  prima: in tutti e due i casi è noto alla chiusura del secondo venerdì).
* Fonti: Wang, Yao e Yelekenova, «ETF Rebalancing, Hedge Fund Trades, and Capital Market» (SSRN 4324054: i titoli anticipati dai fondi
  speculativi prima del cambio dei fondi quotati si muovono nel verso dell'ordine; letto solo dal riassunto, da ricontrollare); causa SEC
  del 2011 su operazioni anticipate al cambio di XRT (marketplace.org, 21 settembre 2011).
* Non trovati studi su questi sei fondi in particolare: l'applicazione è un'idea nostra.

## Dati (tutti gratuiti; raggiungibilità controllata il 31 dicembre 2026)
* Elenco dei titoli di ogni fondo e patrimonio netto: depositi SEC di SPDR Series Trust (CIK 1064642), per serie: XBI S000010018,
  XHB S000010019, XOP S000012319, XRT S000012322, KRE S000012325, XME S000012333. Dal 30 settembre 2019 moduli NPORT-P (XML con CUSIP e
  `netAssets`; 21-22 per serie fino al 2024); dal 2015 al giugno 2019 moduli N-Q (marzo e settembre) e N-CSR/N-CSRS (giugno e dicembre),
  pagine HTML da leggere.
* Da CUSIP o nome al simbolo: i file «fails to deliver» della SEC (colonne CUSIP e SYMBOL; codice già usato nella prova 144), poi
  `ricerca/simboli.py`. Si usa solo il codice, non i risultati.
* Prezzi: Alpaca, barre giornaliere corrette (`rettifiche.correggi()`, via le barre a volume zero, `asof` per i titoli spariti); SPY col
  dividendo da `ricerca/dati/SPY.csv` (Yahoo).
* **Controllo dei dati, prima di ogni rendimento**: per ogni trimestre e fondo si abbinano a un simbolo con barre almeno il 90% dei titoli
  in elenco (per peso). Sotto il 90% quel fondo si salta in quel cambio e si scrive. Se saltano più di un quarto delle coppie
  fondo-cambio del 2016-2024, fermarsi e riferire.

## Universo, a ogni cambio
I titoli dei sei fondi nell'ultimo elenco **depositato prima del secondo venerdì** (data di deposito, non data dell'elenco), con prezzo
almeno 5 $ al secondo venerdì. Un titolo presente in più fondi conta una volta, con le pressioni sommate.

## Segnale (noto alla chiusura del secondo venerdì di marzo, giugno, settembre, dicembre)
Per il titolo i nel fondo f, con N_f titoli e patrimonio A_f (dall'ultimo deposito):
* r_i = rendimento di i dalla chiusura del terzo venerdì del cambio precedente alla chiusura del secondo venerdì di oggi;
* ordine atteso_{i,f} = (A_f / N_f) × (1 − (1 + r_i) / media su f di (1 + r));
* **pressione_i** = somma su f degli ordini attesi / media degli scambi in dollari di i nelle 20 sedute fino al secondo venerdì.

Positiva = i fondi devono comprare; negativa = devono vendere. Compre: i 10 titoli con la pressione positiva più alta. Vendite allo
scoperto: i 10 con la pressione più negativa. Se un lato ha meno di 10 titoli si usano quelli che ci sono, al 5% l'uno.

## Conto, entrate, uscite, quote
Conto di 10.000 $. SPY al 100% sempre (col dividendo). Sopra, solo nei giorni del cambio: 10 lunghi al 5% l'uno e 10 corti al 5% l'uno
(50% per lato, sul valore del conto all'entrata). Ordini alle aste di chiusura. Azioni intere sui corti: si dice quante non si aprono.
Se il terzo venerdì è festa si usa la seduta prima.

* **V1 (fissata)**: entrata alla chiusura del lunedì dopo il secondo venerdì; uscita alla chiusura del terzo venerdì.
* **V2**: entrata alla chiusura del mercoledì prima del terzo venerdì; uscita alla chiusura del terzo venerdì.
* **V3 (il ritorno)**: posizioni **rovesciate** (corta la lista delle compre, lunga quella delle vendite), dalla chiusura del terzo
  venerdì alla chiusura della quinta seduta dopo.

Niente altre soglie, stop o filtri.

## Spese (`stock/README.md`)
Asta: scarto 0, più 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; prestito 3% l'anno sui corti (accanto, solo per
informazione, prestito zero); 6,75% l'anno su 360 giorni sui lunghi oltre il 100% (il ricavato dei corti non lo riduce); dividendi
incassati e pagati; margine e chiusura forzata come scritto nella scheda. Accanto, solo per informazione, la V1 con scarto 0,05% per lato
(se l'asta non fosse raggiunta).

## Lettura scritta prima (sul 2016-2024, sulla V1)
Passa solo se valgono **tutte**:
1. **criterio del proprietario**: rende più dello SPY degli stessi giorni, con la discesa più grande non peggiore;
2. le **due probabilità** di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`,
   `n_versioni=3`, solo le versioni di questa prova);
3. **segnale rimescolato**: 100 giri in cui gli r_i sono mescolati a caso fra i titoli dello stesso fondo e cambio; il criterio del punto 1
   passa al massimo in 5 giri su 100;
4. **mesi finti**: la stessa regola V1 applicata al terzo venerdì degli 8 mesi senza cambio (r_i sempre dall'ultimo cambio vero). Il
   guadagno medio per evento della coppia lunghi meno corti nei mesi veri deve superare quello dei mesi finti (si riportano tutti e due
   con il t). Se no, è il solito rimbalzo dei titoli scesi e la prova non passa;
5. **esame intero** (`ricerca/giudizio.py`): al massimo un anno del 2016-2024 in perdita (guadagno oltre gli interessi sui contanti),
   t robusto da 3, probabilità da 0,80.

Si riportano tutte e tre le versioni (`varianti.csv`). V2 e V3 non sostituiscono la V1.

## Il 2025-2026
Si apre solo dopo lettura, esame e PASS del revisore, con lo stesso codice. Passa se la V1 rende più dello SPY degli stessi giorni con una
discesa non peggiore.

## Cosa la farebbe fallire
I fondi spalmano l'ordine o lo scambiano a prezzi già aggiustati; troppi altri fanno la stessa cosa (il verso si rovescia); il guadagno è
il rimbalzo normale (punto 4); 36 cambi in nove anni sono pochi per un t da 3; titoli piccoli che si muovono per notizie proprie.

## Numeri di partenza (stima, non misura)
Se riesce: 1-4 punti l'anno sopra lo SPY. Probabilità di passare tutto: circa 1 su 12.

## Cosa si consegna
Codice in questa cartella, dati in `stock/ricerca/dati/p268/` (al massimo 500 MB, i file di passaggio si cancellano), `AMBIGUITA.md`,
`varianti.csv`, `RISULTATI.md` con ogni condizione e il suo numero, la tabella delle coppie fondo-cambio saltate, il numero di corti non
apribili, e quante volte la pressione supera il 10% degli scambi medi (solo descrittivo).

## Regola nuova del proprietario (31/12/2026, scritta prima di ogni rendimento di questa prova)
«Per quanto riguarda gli anni metti per ora nessuno in perdita»: nell'esame intero dove è scritto «al massimo un anno in perdita» vale **nessun anno in perdita** (oltre gli interessi sui contanti, contato anche col guadagno composto).
`ricerca/giudizio.py` è già aggiornato. Nient'altro cambia.
