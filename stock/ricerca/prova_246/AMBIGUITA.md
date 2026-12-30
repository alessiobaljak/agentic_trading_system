# Prova 246: ambiguità chiuse prima di ogni rendimento

Scritto il 2026-12-30 alle 17:46 UTC, dopo il conteggio dei legami (`conteggio_legami.csv`) e prima di scaricare un prezzo o calcolare un rendimento.
Non controllato: che le regole fossero salvate in git prima del calcolo (l'incarico vieta di leggere la storia di git).

## Legami (SEC, «Financial Statement and Notes Data Sets», 2014q4-2024q4, accettati fino al 31/12/2024)
1. «Bilancio» = relazione annuale: 10-K, 10-KT, 20-F, 40-F e correzioni (/A). Le trimestrali non si usano.
2. Quota di ricavi = voce ConcentrationRiskPercentage1, durata un anno, data finale entro 45 giorni da quella del bilancio, valore fra 0 e 1, con dimensione MajorCustomers e misura di riferimento **di ricavi dichiarata** (nome con «Revenue» o che inizia con «Sales»; esclusi segmento, linea di prodotto, costi, crediti), tipo di rischio assente o «cliente», nessun altro asse. Senza misura di riferimento: scartata. Più valori per lo stesso cliente nello stesso bilancio: il più alto.
3. Nome del cliente = nome del membro XBRL (es. WalMartStoresInc); se non trova niente, l'etichetta del bilancio. Pulizia: parole attaccate separate, maiuscole, «&» provato sia come AND sia tolto, via punteggiatura, «THE» iniziale e le forme legali in coda. Uguaglianza **esatta** con un nome (di oggi o precedente) di una società che deposita alla SEC. Niente soprannomi («Amazon», «Ford», «Lowes», «Costco» restano fuori dove il nome depositato è diverso). Nomi generici (Customer A, Largest customer...) scartati. Mai il fornitore stesso.
4. Se più società hanno lo stesso nome pulito, vale solo se una sola ha una serie di prezzi quel giorno (`legame.py`); altrimenti si scarta.
5. Un legame vale da quando il bilancio è accettato (prima del giorno del segnale) per 15 mesi; un bilancio più nuovo aggiorna la quota, non cancella i legami più vecchi ancora entro i 15 mesi (lettura letterale).
6. Serie: `legame.py` al giorno del segnale per fornitore e cliente; con più serie per società la più scambiata. Chi non è in `legame.py` (per esempio molte società estere senza moduli degli amministratori) resta fuori.

## Universo e segnale
7. NYSE, Nasdaq, NYSE American: borsa dall'elenco di Alpaca; i simboli usciti dalla borsa, che l'elenco non ha, si tengono se hanno barre sul nastro delle borse (SIP).
8. Prezzo almeno 5 $ = chiusura non corretta del giorno del segnale; controvalore mediano almeno 1 milione = mediana delle ultime 21 sedute. I clienti non hanno filtri.
9. Rendimento del cliente: chiusure corrette di Alpaca, fine mese su fine mese precedente (V3: fine settimana su fine settimana). Segnale = media pesata per le quote (somma quota x rendimento / somma delle quote dei clienti con prezzo).
10. Quinti: fornitori ordinati dal segnale più alto al più basso (a parità, per simbolo); k = parte intera di N/5; primi k comprati, ultimi k venduti. Meno di 5 fornitori = periodo senza posizioni; se succede spesso la prova è «non misurabile».
11. Primo segnale a fine febbraio 2016 (Alpaca parte dal gennaio 2016), prima entrata il 1° marzo 2016: il 2016 ha dieci mesi. V3 parte lo stesso giorno. SPY di confronto dall'apertura del 1° marzo 2016, Yahoo con dividendi.

## Esecuzione e conto
12. Asta d'apertura (Alpaca, /v2/stocks/auctions, lo scambio d'apertura più grande); se manca, l'apertura della barra; se manca anche quella non si scambia. Azioni intere calcolate con il conto e la chiusura della sera prima. Si scambia solo la differenza con quanto già in portafoglio. Anche lo SPY a quote intere. Zero azioni = «non apribile» (contata).
13. Serie corrette «all» di Alpaca passate da `rettifiche.correggi()`; barre a volume zero buttate. Titolo che smette di avere barre: resta all'ultimo prezzo e si chiude al ricambio dopo (ottimistico per i lunghi falliti).
14. V1: 100% SPY + 50% primo quinto - 50% ultimo, pesi uguali; V2: 100% primo quinto; V3: V1 a settimana.

## Le spese di `stock/README.md`: dove sta ciascuna (tutte in `prova.py`)
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessun addebito |
| Tassa SEC 20,60 $ per milione venduto | ogni vendita (anche allo scoperto), tasso di oggi su tutti gli anni |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 per ordine | ogni vendita |
| Scarto 0 nelle aste | prezzo d'asta |
| Scarto fuori dall'asta 0,05% | solo sulle chiusure forzate per margine |
| 0,0043 $ per azione per lato (misura 193) | ogni azione scambiata, SPY compreso |
| Prestito titoli 3% l'anno | valore dei corti, giorni di calendario su 360 |
| Titoli difficili da prestare: si scartano | **non applicabile sul passato** (Alpaca dà solo il segno di oggi): si tengono, si conta quanti oggi non sono facili |
| Dividendi | dentro i prezzi corretti: i lunghi li incassano, i corti li pagano |
| Debito 6,75% su 360 giorni | lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce |
| Margine dei lunghi e dei corti | ogni chiusura: 25% lunghi, 30% SPY; corti sotto 5 $ il più alto fra 2,50 $ a quota e 100%, da 5 $ il più alto fra 5 $ a quota e 30%; sotto il minimo si chiude tutto |
| Corti senza fondi quotati | i fornitori sono società con bilancio annuale |
| Contanti fermi | nessun interesse (l'esame toglie comunque i buoni del Tesoro) |

## Lettura
15. Condizione 2, «i due numeri»: (a) `probabilita_di_battere_lo_spy` di `esame()` con `contanti=`; (b) serie differenza V1 - SPY, `esame()` con gli Sharpe delle differenze delle tre versioni e `n_versioni=3`, probabilità con lo sconto.
16. Condizione 3: ogni mese il paniere di clienti (quindi il segnale) è permutato fra i fornitori di quel mese; 100 giri, seme 246.
17. Accanto, con giorni efficaci mai sopra i giorni veri: t e probabilità. Accanto: anni in perdita col guadagno composto del conto meno quello composto degli interessi.

Aggiunta del 2026-12-30 18:08 UTC (scritta dopo il calcolo; la correzione è stata fatta prima di vedere qualsiasi rendimento): per far partire V3 il 1° marzo 2016 come da punto 11, la prima entrata di V3 usa il segnale della settimana chiusa il 26 febbraio, eseguita il 1° marzo.
