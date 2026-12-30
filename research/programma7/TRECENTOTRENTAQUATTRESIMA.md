# Prova 334 (idea 379): la marea del volume (quando il volume passa alle altre monete si comprano loro e si vende il Bitcoin, e il contrario)

Scritta da strategy-scout il 30 dicembre 2026, **prima di ogni calcolo di rendimento**. Richiesta del proprietario: «cerca subito strategie che guadagnano quando F5 perde».
Sigla della prova: **MV**. Famiglia: rotazione fra Bitcoin e altre monete decisa dai volumi.

## Perché (scritto prima)
Quando i piccoli risparmiatori entrano, la quota dei dollari scambiati sulle monete che non sono Bitcoin ed Ether sale, e l'ondata dura settimane: chi ha comprato e guadagnato ne parla, altri arrivano (Da, Engelberg e Gao 2011 e Barber e Odean 2008 sull'attenzione; Baker e Stein 2004 sul volume come misura dell'umore).
Quando la quota scende, i soldi tornano al Bitcoin e le monete piccole perdono terreno. Chi perde dall'altra parte: chi arriva per ultimo nella salita e chi tiene le monete piccole quando l'attenzione se n'è andata. È il caso in cui F5 soffre (le piccole salgono insieme più del Bitcoin): qui si è comprati proprio di quelle.
Il rischio noto della direzione scelta: l'eccesso di volume può anche segnare la cima (lettura di Baker e Stein al contrario). La direzione è fissata qui, **non si gira dopo aver visto i conti**.

Parenti (solo nomi): 127 (rotazione fra indice delle altre monete e Bitcoin decisa dai prezzi), 288 e 295 (dominanza del Bitcoin), 329 (accensione della marea, sui prezzi), 316 (tendenza pesata per il volume), 101 (volume a termine contro a pronti, per moneta).
La domanda diversa: **il segnale è la quota del volume, non il prezzo**.

## Dati
* 2021-2024: `research.src.vault.pannello_sviluppo()` (chiusura, apertura, massimo, minimo, `quote_volume`, funding). Nessuno scarico.
* 2018-2020: `research/programma7/trecentotrentaduesima.py`, `pannello()`. Lì il volume delle altre monete è quello delle coppie in Bitcoin e il volume del Bitcoin quello della coppia in dollari: la quota non è la stessa misura del 2021-2024 (mediana 2018 0,66, 2019 0,46, 2020 0,33; 2021-2024 circa 0,47-0,52). Si dice e non si corregge.
  Il ricercatore verifica in che unità è `quote_volume` in quel pannello e lo scrive; se non è convertito in dollari, il secondo controllo si fa dopo la conversione con la chiusura del Bitcoin del giorno.

## Universo e segnale
* Universo delle «altre»: tutte le monete del pannello meno Bitcoin, Ether, le chiavi di `non_monete`, monete stabili, e i contratti su indici (`BTCDOMUSDT`, `DEFIUSDT`).
* Quota `s(d) = volume in dollari delle altre / (quello delle altre + Bitcoin + Ether)` del giorno d.
* Posizione `p`: +1 = comprato il paniere delle altre e venduto il Bitcoin; -1 = il contrario.

Tre varianti fisse:
* **A**: `p = segno(media di s negli ultimi 7 giorni - media negli ultimi 28)`, ogni giorno. Perché: una settimana contro un mese.
* **B**: `p = segno(media 7 - media 90)`, ogni giorno. Perché: una settimana contro un trimestre, coglie le stagioni lunghe e cambia meno.
* **C**: `p = segno(media di s della settimana appena chiusa - quella della settimana prima)`, decisa sulla chiusura della domenica e tenuta una settimana. Perché: la versione più semplice, con il calendario di F5.

## Paniere, esecuzione, capitale, costi
* Paniere: le **20 monete** delle «altre» con più volume in dollari negli ultimi 30 giorni chiusi, con almeno 60 giorni di storia, a pesi uguali. Si rifà ogni lunedì e a ogni cambio di `p`.
* Gambe: paniere 50% del conto (25 USDT a moneta su 1.000), Bitcoin 50% nel verso opposto. Ordini a mercato all'apertura del giorno d+1.
* Minimi: 5 USDT sulle monete, 20 sull'Ether, 100 sul Bitcoin (il ricercatore li controlla). Un aggiustamento sotto il minimo si salta, non si arrotonda in su, e si conta. Se la gamba Bitcoin non si può fare, non si apre la coppia.
* Costi: 0,05% a mercato, scarto 0,01% su Bitcoin e 0,02% sulle altre, funding vero. Nel 2018-2020 funding zero, stessi costi e accanto quelli «di allora» della 332.
* Moneta tolta dal listino mentre è nel paniere: si chiude all'ultima chiusura disponibile meno 5% sul lato comprato (più 5% sul venduto) e si conta.

## Quanti casi (contati il 30 dicembre, senza rendimenti)
Giorni comprato / venduto il paniere e cambi:

| anno | A | B | C |
|---|---|---|---|
| 2018 | 171/194, 21 | 144/221, 11 | 181/184, 31 |
| 2019 | 178/187, 24 | 153/212, 18 | 182/183, 26 |
| 2020 | 174/192, 18 | 149/217, 14 | 166/200, 23 |
| 2021 | 187/178, 19 | 221/144, 11 | 204/161, 20 |
| 2022 | 157/208, 40 | 137/228, 10 | 169/196, 24 |
| 2023 | 188/177, 32 | 218/147, 20 | 197/168, 26 |
| 2024 | 172/194, 27 | 159/207, 26 | 156/210, 32 |

Monete con volume al giorno (mediana): 2018 137, 2019 149, 2020 177, 2021 112, 2022 136, 2023 178, 2024 258.

## Controlli scritti prima
1. **Una barra di ritardo** (apertura di d+2).
2. **Il motivo è il volume?** Stesse regole con al posto di `s` il rapporto di prezzo (paniere a pesi uguali / Bitcoin, stesse medie): se il prezzo da solo fa uguale o meglio, il volume non aggiunge niente e va detto. Si riporta anche la quota di giorni in cui le due posizioni coincidono.
3. **Il caso**: 200 spostamenti circolari di `p` dentro ogni anno (seme 379), percentile del netto vero.
4. Netto senza le 5 giornate migliori e senza la moneta che rende di più nel paniere (su tutto il periodo).
5. **Quando scatta tutto insieme / crolla il mercato**: nel giorno di cambio si girano 200% del conto su 21 contratti; peggiore giorno, settimana e calo massimo anche ai prezzi peggiori; peggior salita di una singola moneta venduta (peso 2,5%, quanto pesa sul conto); margine usato.

## Esame
* Da sola: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, serie settimanale 2021-2024.
* Come compagna: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`. Rendimento medio nelle settimane in cui F5 perde più del 5%, meno del 5% e nelle altre.
* Prima di proporre il periodo chiuso la variante promossa deve avere netto positivo sul 2018-2020. Il 2025-2026 resta chiuso.

## Cosa si consegna
Per variante e per anno: netto, lordo, spese, funding, cambi, durata media, quota vinte, vincita e perdita medie, perdite peggiori, netto della gamba paniere e della gamba Bitcoin, i cinque controlli, i due esami. Codice `research/programma7/trecentotrentaquattresima.py`, risultati in `risultati_trecentotrentaquattresima/`.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **I tre gruppi di settimane**: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no.
* **Il 2018-2020** si calcola nello stesso giro del 2021-2024 e si riporta accanto, con i costi di allora: una variante con il netto negativo su quegli anni non va verso il periodo chiuso, qualunque sia il resto.
* **Il periodo chiuso**: si apre solo se una variante passa (da sola, o come compagna di almeno una base), ha il 2018-2020 positivo e il revisore dà PASS; stesso codice, una volta sola, la variante con il guadagno di Sharpe più alto. Passa se il netto della strategia da sola è positivo nel 2025 e nel 2026 e, come compagna, se la miscela batte in Sharpe la base da sola e
  la base con il 20% di Bitcoin, con discesa non peggiore della base.
* **Buco del 2022** (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.

## Chiuso prima del calcolo
(da compilare dopo la verifica di strategy-researcher)
