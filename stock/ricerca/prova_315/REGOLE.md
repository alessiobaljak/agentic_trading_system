# Prova 315 (azioni): chi assume molti specialisti stranieri rende di più perché la borsa lo capisce tardi

Regole scritte il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Nessun risultato di altre prove letto.

## Perché dovrebbe funzionare
* Studio: Hao Jiang, Christopher Parsons, Lin Sun, Sheridan Titman, «Undervaluing Skilled Immigrants», Journal of Financial and Quantitative Analysis, versione di marzo 2026
  (jfqa.org/wp-content/uploads/2026/05/26679_Undervaluing_Skilled_Immigrants.pdf). Le società con più lavoratori specializzati col visto H-1B hanno rendimenti più alti del normale, soprattutto nei giorni dei conti.
* Chi paga: chi vende o non compra perché guarda costi e conti di oggi e non il valore di persone che l'impresa si tiene (chi ha quel visto cambia datore con difficoltà, quindi il valore resta in larga parte all'impresa).
* Dato mai usato nella ricerca: le richieste di lavoro (LCA) pubblicate dal Ministero del Lavoro americano.
* Avvertenza: dello studio sono state lette solo le prime pagine e il riassunto; la misura qui sotto (richieste divise per i beni) è una scelta nostra, non per forza quella degli autori.
* Parenti nella ricerca, solo per nome: nessuna trovata (parole «immigra», «stranier», «visti», cognomi degli autori). La 288 (spesa per farsi ascoltare a Washington) usa un altro dato.

## Dati e disponibilità (controllati il 31 dicembre 2026 con richieste piccole)
* Ministero del Lavoro, «OFLC performance data»: file annuali per anno fiscale (ottobre-settembre), gratis, senza chiave. Risposto: `https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/H-1B_Disclosure_Data_FY15_Q4.xlsx` e
  `.../LCA_Disclosure_Data_FY2020_Q4.xlsx`; l'elenco di tutti i file è in `https://www.dol.gov/agencies/eta/foreign-labor/performance`. Dal 2020 i file sono trimestrali: si sommano i quattro trimestri. Sono file grandi (centinaia di MB): si tengono solo le colonne che servono e si cancella il grezzo.
* Prezzi: `stock/ricerca/dati/barre_tutte.parquet` e `legame_tutte.parquet` (`serie_complete.py`), con `correggi()` di `rettifiche.py`; barre a volume zero tolte.
* Beni totali: `stock/ricerca/dati/conti/`, usati solo dopo la data di deposito. Settore: codice SIC della SEC, prime due cifre.
* SPY con i dividendi: `stock/ricerca/dati/SPY.csv`.

## Universo
Le 1.000 società americane più scambiate (media in dollari dei 63 giorni fino al giorno della scelta), prezzo almeno 5 $, senza fondi quotati, una sola classe per società.

## Segnale
* Per ogni società: numero di posti chiesti nelle richieste certificate di tipo H-1B (solo lavoro a tempo, visto H-1B, non gli altri visti) nell'ultimo anno fiscale completo, diviso i beni totali in milioni di dollari.
* Abbinamento datore di lavoro e società per nome ripulito (maiuscole, senza punteggiatura e forma giuridica), con i nomi della SEC; l'abbinamento si fa e si controlla su 100 casi a mano **prima** di ogni rendimento, e si scrive quante società dell'universo restano abbinate ogni anno. Sotto 150 abbinate in un anno la prova si ferma.
* Quando è noto: l'anno fiscale che finisce a settembre dell'anno prima si usa dall'ultima seduta di marzo (i file escono entro fine anno; il margine copre i ritardi). Per le scelte di marzo 2016 si usa l'anno fiscale 2015.
* Dentro ogni settore (almeno 5 società abbinate) si ordinano le società; si prende il quinto più alto; fra tutti i quinti alti si tengono le 50 con il valore più alto.

## Entrata, uscita, quote
* Scelta una volta l'anno: chiusura dell'ultima seduta di marzo, ordini nell'asta di chiusura del giorno dopo; si tiene un anno. Fra gennaio 2016 e la prima scelta si usa la scelta di marzo 2015 (anno fiscale 2014).
* Una società che sparisce si chiude all'ultimo prezzo; la sua quota resta in contanti fino alla scelta dopo.
* Conto di partenza 10.000 $.

## Versioni (tre, registrate in `varianti.csv`)
* **A (fissata)**: comprate le 50 (in tutto 100% del conto, pesi uguali), venduto allo scoperto lo SPY per lo stesso valore; il peso di SPY si riporta uguale a fine mese. Lordo 200%.
* B: solo le 50 comprate, senza copertura (si confronta con lo SPY).
* C: come A, ma con QQQ venduto al posto dello SPY (le società col visto sono in buona parte di tecnologia).
Posizioni non apribili con 10.000 $: nessuna fra le comprate (si possono comprare frazioni, 200 $ l'una); lo SPY venduto è in quote intere, si riporta quanto è venduta davvero la gamba.

## Come chiude in guadagno un anno in cui la borsa scende forte
La versione A non tiene la borsa: guadagna se le 50 scendono meno dello SPY.

## Spese
`stock/README.md`: commissione zero; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione venduta (massimo 8,30 $ a ordine); 0,0043 $ per azione per lato nelle aste, senza scarto; 0,02% per lato su SPY e QQQ fuori asta; prestito del venduto 3% l'anno sul valore vero (accanto, solo informazione, prestito zero); dividendi incassati dai comprati e pagati sul venduto; margine e debito come da scheda (6,75% sui comprati oltre il 100%; il ricavato del venduto non lo riduce); interessi sui contanti come nell'esame.

## La lettura, scritta prima (versione A)
1. **Criterio del proprietario**: rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. **Due probabilità di battere lo SPY, tutte e due almeno 0,80**: Sharpe sopra quello dello SPY, e serie differenza; `prova_001/esame.py` con `contanti=`, `sharpe_versioni=` e `n_versioni=3` (solo queste versioni).
3. **Segnale rimescolato**: 1.000 giri in cui ogni anno il numero di posti si mescola fra società dello stesso settore e si rifà tutto; il criterio al punto 1 passa al massimo in 5 giri su 100. Accanto, solo informazione: in quanti giri il guadagno di A è superato.
4. **Esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contando il guadagno oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80. Si riportano anche t e probabilità con i giorni efficaci mai sopra i giorni veri, e gli anni in perdita col guadagno composto.
Nessun modello stimato.

## Periodo chiuso (si apre solo se tutto sopra passa e il revisore dà PASS)
Stesso codice, dal 1° gennaio 2025: la versione A rende più dello SPY degli stessi giorni con una discesa non peggiore.

## Cosa la farebbe fallire
Il premio è solo tecnologia contro il resto; l'abbinamento dei nomi è povero; le società che forniscono personale in affitto riempiono il quinto alto; il premio è troppo piccolo per battere lo SPY senza tenere la borsa; la borsa ha scontato la cosa dopo il 2016 (le strette sui visti).

## Attesa, detta prima
Se riesce, pochi punti l'anno sopra i contanti nella versione A; battere lo SPY così è molto difficile. Probabilità di passare tutto: bassa (stima a giudizio, circa 3 su 100). Vale provarla per il dato nuovo e per lo studio serio.
