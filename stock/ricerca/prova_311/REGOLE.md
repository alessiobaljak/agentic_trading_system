# Prova 311: comprare le società che hanno deciso di sciogliersi e restituire i soldi ai soci

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Quando una società propone ai soci il piano di scioglimento, il suo valore diventa i soldi che restituirà. Molti devono vendere comunque (fondi indice, fondi che non tengono titoli in uscita dalla borsa), e pochi vogliono studiare un titolo piccolo che può restare bloccato. Chi compra da loro è pagato per aspettare.

Fonti: Kim e Schatzberg, «Voluntary corporate liquidations», Journal of Financial Economics, 1987; Erwin e McConnell, «To live or let die? An empirical analysis of piecemeal voluntary corporate liquidations», Journal of Corporate Finance 3(4), 1997: chi resta durante la liquidazione incassa più del mercato. Studi su pochi casi e vecchi.

## Dati e disponibilità (gratuiti, controllati il 31 dicembre 2026)
* Ricerca a testo pieno della SEC (`efts.sec.gov`), frase «plan of dissolution» e «plan of complete liquidation», moduli PRE 14A, PREM14A, DEF 14A, DEFM14A, 2016-2024; poi il testo di ogni documento in `stock/ricerca/dati/p311/`.
* Conteggio del 31 dicembre 2026 con la sola prima frase: 198 società non veicolo, di cui 80 con un prezzo e scambi almeno 100.000 $ al giorno. È un tetto: la frase compare anche dove lo scioglimento non è proposto. Attesi 30-60 casi; sotto 20 la prova si ferma come non misurabile.
* Prezzi: `barre_tutte.parquet`, `legame_tutte.parquet`, `serie_complete.attacca_serie()`, `rettifiche.correggi()`, barre a volume zero scartate.
* Somme restituite: dividendi in contanti (anche di liquidazione) dalle operazioni societarie di Alpaca. Il ricercatore controlla a mano 10 casi contro i comunicati: se mancano più di 2 somme su 10, si ferma.

## Universo e riconoscimento
Esclusi fondi e società veicolo (codice 6770). Il caso vale se l'avviso di assemblea (primi 30.000 caratteri) chiede ai soci di approvare un «plan of (complete) liquidation» o «of dissolution» e non propone la fusione della società in un'altra. Anche la vendita di tutti i beni seguita dallo scioglimento vale. Solo il primo documento di ogni società. Il giorno prima: chiusura grezza almeno 1 $, scambi mediani di 20 giorni almeno 100.000 $.

## Segnale e ora in cui è noto
L'accettazione SEC del primo documento (di solito il preliminare). Si compra all'apertura della seduta seguente.

## Entrata, uscita, quote, spese
Coerenza con l'esame: la V1 non ha la borsa sotto; il guadagno viene dai soldi che ogni società restituisce, quindi può chiudere in guadagno anche un anno di calo (i contanti liberi prendono solo gli interessi).

* Ogni posizione: 10% del conto, al massimo 10 insieme; i segnali in più si saltano (prima i più scambiati).
* Uscita alla chiusura dopo 252 sedute, o all'ultima seduta con scambi se il titolo lascia la borsa prima (contata come vendita a quel prezzo).
* Spese: commissione 0, tasse sulle vendite, scarto 0,05% (0,10% se gli scambi sono sotto 1 milione: scelta più prudente di questa prova), 0,02% sullo SPY; dividendi incassati; niente debito, niente corti.
* Conto da 10.000 $: 1.000 $ per posizione, a frazioni se ammesse, altrimenti quote intere (si dice quante non si aprono).

## Versioni (tre, in `varianti.csv`)
* **V1, fissata**: senza borsa sotto, il resto del conto sta in contanti con gli interessi.
* V2: i soldi delle posizioni escono dallo SPY, il resto del conto è nello SPY.
* V3: come V1, ma si entra solo dal documento definitivo (DEF 14A o DEFM14A).

## Lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80, contando solo le 3 versioni (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: stesse date, società a caso con prezzo e scambi simili. Il criterio 1 passa al massimo in 5 giri su 100.

## Esame intero (obbligatorio, `stock/ricerca/giudizio.py`)
Nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti); t robusto almeno 3; probabilità almeno 0,80. Si riportano anche i giorni efficaci mai sopra i veri e gli anni in perdita col guadagno composto.

## Secondo periodo
Solo dopo lettura, esame e PASS del revisore, stesso codice: dal 2025 in poi la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la farebbe fallire
Pochi casi, che non muovono il conto; somme restituite minori delle attese; uscita dalla borsa che lascia il denaro bloccato e il prezzo registrato più alto di quello ottenibile.

## Parenti (domanda diversa)
«Accordi di acquisto per contanti» (66, 70, 77, 144): lì paga un compratore a prezzo fissato; qui la società vende e distribuisce, senza prezzo fissato. «Biotecnologie che valgono meno della loro cassa» (149): lì il segnale è il bilancio; qui è la decisione di sciogliersi.

## Stima onesta
Senza borsa sotto servono guadagni per operazione molto alti e posizioni quasi sempre piene per battere lo SPY, con pochi casi è difficile. Probabilità di passare tutto circa 0,01; se riesce, circa 1-3 punti l'anno sopra lo SPY.

## Nota della sessione (31 dicembre 2026, 22:45, prima di ogni rendimento; cambia solo come si trovano i casi)
* Con le due frasi scritte sopra i casi sono 13, meno dei 20 chiesti: nessun rendimento è stato calcolato. La ricerca non trova chi scrive «plan of liquidation and dissolution» o «plan of liquidation», che sono modi comuni di chiamare lo stesso piano.
* **Un'aggiunta sola, l'ultima**: si cerca anche la frase «plan of liquidation», negli stessi moduli e anni, con le stesse regole di riconoscimento, di universo e di lettura. Non si abbassano soglie e non si aggiungono altre frasi dopo.
* Se anche così i casi restano meno di 20, la prova è non misurabile e si chiude. Se sono 20 o più si prosegue come scritto, compreso il controllo a mano di 10 somme restituite.
