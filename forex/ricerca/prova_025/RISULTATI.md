# Prova 025: risultati (calcolo del 1° gennaio 2027)

## Riepilogo
**Non confermata.** Mancano tutte e quattro le condizioni scritte prima.

| Condizione | Richiesto | Risultato | Esito |
|---|---|---|---|
| 1. Guadagno netto dopo le spese | positivo | somma dei giorni -162,1%, conto composto -86,6% (da 10.000 $ a circa 1.340 $) | no |
| 2. Sharpe annuo su 260 giorni | almeno 0,33 | -0,46 | no |
| 3. Anni in perdita su 16 | al massimo 4 | 14 | no |
| 4. t robusto (20 ritardi) | almeno 2 | -1,85 (4.174 giorni, efficaci 4.174) | no |

Secondo le regole l'idea si chiude, senza ritocchi.

## La prova come è scritta
`REGOLE.md` (salvataggio di partenza 466987e3). Una versione (A), 28 coppie, 2000-2015, cambi di riferimento della Banca centrale europea. Letture chiuse in `AMBIGUITA.md`.

## Implementazione (non salvata in git)
`scarica_dati.py`, `controllo_prezzi.py`, `motore.py`, `controllo.py`, `esegui.py`. Per rifare: `python3 -m forex.ricerca.prova_025.scarica_dati posizioni cambi tassi`, poi `controllo_prezzi`, `controllo`, `esegui` (seme 25). Dati in `forex/ricerca/dati/p025/`.

## Controlli prima del calcolo
* **Prezzi**: cambi incrociati contro la media dei prezzi a un minuto 14:10-14:15 di Francoforte, 2013-2015, tutte le 28 coppie, 765 giorni ciascuna. Distanza mediana al massimo 0,040%, 99 casi su 100 entro 0,115%, massimo 0,50%, media al massimo 0,037%. Passano 28 su 28 (`controllo_prezzi.csv`).
* **Settimane di rapporti** (`settimane_rapporti.csv`): sterlina, yen, franco, canadese 50-53 l'anno nel 1996-2015; euro dal 1999, 52-53; australiano 39, 48, 44 nel 2000-2002, poi 51-53; neozelandese 41 (1999), poi 11, 0, 0, 3, 9, 12 (2000-2005), 49 (2006), poi 52-53.
* **Primo posto calcolabile**: dollaro, sterlina, yen, franco, canadese, australiano già prima del 2000; euro 21 dicembre 2001; neozelandese 31 luglio 2007. Nessun posto con meno di 155 rapporti precedenti.
* **Nessuno sguardo avanti**: tolti i rapporti dopo il 30/6/2003, il 30/9/2008 e il 31/12/2012, i segnali precedenti restano identici (181, 456, 677 settimane, zero differenze).
* **A mano** (`controllo.txt`), tutto uguale al programma:
  * posto del dollaro, scambio 20 novembre 2007, rapporto 13 novembre: 0,0516, segnale +1;
  * acquisto EURCHF 27 settembre 2011: peso 0,4286, prezzo, cambio del giorno prima, differenza 0,0201% e scarto 0,004% per ordine;
  * vendita EURCAD 11 luglio 2000: peso 0,4286, differenza 0,0219% e scarto 0,004%;
  * interessi di una settimana (EURCHF comprata, 7 notti, euro 0,75% e franco 0,12%): -0,0254 $;
  * interessi con il dollaro davanti (USDCHF) e dietro (AUDUSD): uguali.

## Versioni provate
Una (A). Registro `varianti.csv` (righe «avviata» e «calcolata»). Nessuna versione vicina è stata provata, quindi non c'è un'analisi di sensibilità. Il margine 1,5% e i posti mescolati stanno accanto e non decidono.

## Risultati
* Rendimento l'anno -11,8%, oscillazione 21,9%, discesa più grande -89,0%, mesi in guadagno 41 su 100.
* 2.197 operazioni; guadagno medio per operazione (sul conto all'apertura) -0,044% di solo cambio, -0,073% netto.
* Settimane 834, di cui 203 senza segnale; giorni a zero 24 su 100. Leva massima raggiunta 4,18 (all'apertura al massimo 3). Nessuna posizione aperta alla fine.

### Da dove viene (somma dei giorni in 16 anni)
| Voce | Totale | L'anno |
|---|---|---|
| Cambio | -99,1% | -6,2% |
| Differenza fra i prezzi | -32,5% | -2,0% |
| Scarto | -5,3% | -0,3% |
| Interessi pagati | -52,8% | -3,3% |
| Interessi incassati | +27,7% | +1,7% |
| **Netto** | **-162,1%** | -10,1% |

### Per anno (rendimento composto; le voci sono somme dei giorni, in %)
| Anno | Rendimento | Cambio | Differenza | Scarto | Interessi pagati | Incassati |
|---|---|---|---|---|---|---|
| 2000 | -7,4 | -2,1 | -1,6 | -0,3 | -2,3 | +0,7 |
| 2001 | +0,9 | +5,0 | -1,4 | -0,2 | -2,0 | +0,6 |
| 2002 | -10,7 | -6,5 | -1,6 | -0,3 | -3,0 | +0,7 |
| 2003 | -10,2 | -4,5 | -2,2 | -0,4 | -4,3 | +1,9 |
| 2004 | -4,2 | +2,6 | -2,8 | -0,4 | -4,2 | +2,0 |
| 2005 | -11,4 | -1,2 | -2,4 | -0,4 | -8,2 | +0,9 |
| 2006 | -17,7 | -13,2 | -2,4 | -0,4 | -4,9 | +2,2 |
| 2007 | -9,2 | -2,0 | -2,2 | -0,4 | -5,7 | +2,2 |
| 2008 | -53,6 | -68,9 | -2,5 | -0,4 | -0,6 | +8,2 |
| 2009 | +23,1 | +29,0 | -2,0 | -0,3 | -2,2 | +1,6 |
| 2010 | -18,4 | -13,3 | -2,2 | -0,4 | -3,2 | +0,7 |
| 2011 | -0,9 | +7,3 | -2,1 | -0,4 | -4,3 | +0,5 |
| 2012 | -6,5 | -0,2 | -1,8 | -0,3 | -3,4 | +0,7 |
| 2013 | -25,5 | -25,4 | -1,8 | -0,3 | -1,7 | +1,1 |
| 2014 | -2,8 | -0,4 | -1,5 | -0,2 | -1,3 | +1,5 |
| 2015 | -9,7 | -5,2 | -1,9 | -0,3 | -1,5 | +2,4 |

### Le due metà
| Periodo | Rendimento l'anno | Sharpe | t | Composto | Anni in perdita |
|---|---|---|---|---|---|
| 2000-2007 | -8,9% | -0,53 | -1,50 | -52% | 7 su 8 (tutti meno il 2001) |
| 2008-2015 | -14,6% | -0,45 | -1,27 | -72% | 7 su 8 (tutti meno il 2009) |

### Per valuta (somma dei giorni; `per_valuta.csv`)
Dollaro -54,9%, yen -60,1%, euro -49,2%, australiano -14,8%, neozelandese -9,2%, sterlina -2,7%, canadese +0,5%, franco +28,4%.

### Per coppia (`per_coppia.csv`)
In guadagno 7 su 28. Le prime cinque: CADCHF +8,1%, GBPAUD +4,9%, GBPNZD +2,6%, AUDNZD +2,5%, AUDCHF +1,2%. Le ultime cinque: EURUSD -23,6%, EURJPY -20,2%, GBPJPY -19,5%, AUDUSD -15,5%, USDJPY -14,6%.

## Accanto, senza decidere
* **Margine 1,5%**: -13,3% l'anno, Sharpe -0,54, t -2,16, composto -89,8%, 14 anni in perdita.
* **Posti mescolati** (200 giri): Sharpe medio -0,39, 95 giri su 100 sotto -0,05, massimo 0,30. Fanno meglio della regola 127 giri su 200 per Sharpe, 142 per guadagno: la regola non fa meglio del caso.
* **Giorni peggiori**: 24/10/2008 -18,4%, 17/3/2008 -13,0%, 10/10/2008 -9,3%, 20/1/2009 -8,6%, 22/10/2008 -8,4%, 13/1/2009 -8,1%, 8/10/2008 -7,5%, 5/1/2001 -7,4%. Ottobre 2008 intero -37,0%. 15 gennaio 2015 +17,4%.
* **Senza l'anno migliore** (2009): somma -188,2%.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni.
* Il neozelandese manca quasi del tutto nel 2000-2005 e può dare segnale solo da metà 2007; l'australiano ha buchi nel 2000-2002.
* Il tasso dello yen della fonte è vuoto anche dal 12/2/1999 al 10/8/2000: riempito con l'ultimo valore (0,25%) come dice la regola; il tasso vero era vicino a zero.
* La fonte delle posizioni dà i dati con le correzioni successive.
* Un comando di scrittura del rapporto è stato fermato dal blocco sull'indipendenza delle prove. Conteneva una ricerca nei miei programmi senza il filtro `--include`; il rapporto è stato poi scritto senza quella ricerca. Il controllo «nessun esito nei programmi» non è quindi stato rifatto con un comando: i programmi sono stati scritti senza esiti né commenti sui risultati.

## Cosa non è verificato
* Nessuna revisione indipendente. Controlli a mano su pochi casi, non su tutte le operazioni.
* Interruzioni ufficiali prima del 2008: la pagina degli annunci consultata non le copre.
* Orario di uscita di ogni singolo rapporto: si assume che esca prima del martedì dopo.
* Prezzi confrontati solo sul 2013-2015; per gli anni prima non c'è un confronto con una seconda fonte.
* Le spese del 2000-2015 non sono misurate (sono quelle prudenti delle regole).

## Versioni non previste che proporrei
Nessuna: le regole chiudono l'idea.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. Rapporti sulle posizioni: il neozelandese manca quasi sempre dal 2000 al 2005 (fra 0 e 12 settimane l'anno) e l'australiano ha buchi nel 2000-2002.
2. Cambi di riferimento della Banca centrale europea e prezzi a un minuto di HistData (14:10-14:15 di Francoforte, 2013-2015, 28 coppie): distanza mediana sotto 0,05%, 99 casi su 100 sotto 0,12%.
3. Tasso ufficiale dello yen nella fonte della Banca dei regolamenti internazionali: vuoto 12/2/1999-10/8/2000, 19/3/2001-8/3/2006 e dal 4/4/2013.

## Letture delle regole
Tutte in `AMBIGUITA.md` (punti 1-23) più una: la fonte ha rapporti settimanali anche nel 1996-1999 (allora usciti ogni due settimane), e sono stati usati tutti per il posto, perché al primo segnale del 2000 erano tutti pubblici. Era così nel programma fin dall'inizio; è scritta qui dopo il calcolo.
