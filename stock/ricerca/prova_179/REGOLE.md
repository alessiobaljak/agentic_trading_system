# Prova 179: il lunedì e il venerdì fra azioni agitate e azioni calme, di giorno, tutta alle aste (regole scritte prima del calcolo, 24/12/2026)

## Perché dovrebbe guadagnare
Birru, «Day of the week and the cross-section of returns», Journal of Financial Economics 130, 2018, 182-214
(testo: https://english.ckgsb.edu.cn/sites/default/files/files/Day%20of%20the%20Week%20and%20the%20Cross-Section%20of%20Returns%20-%20Birru.pdf;
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2715063). Dati 1963-2013: le azioni «da scommessa» (agitate, con balzi recenti) vanno peggio delle calme il
lunedì e meglio il venerdì; calme meno agitate +22,6 punti base il lunedì e −15,1 il venerdì. **Tutta la differenza sta fra apertura e chiusura** (tabella 9, dal 1992),
non di notte. Motivo: l'umore di chi compra per scommessa (basso il lunedì, alto il venerdì). Chi perde: chi compra quei titoli all'apertura del venerdì più caro e
li vende o non li sostiene il lunedì. Secondo segnale: la «sensibilità all'umore» di ogni titolo (Hirshleifer, Jiang e Meng, «Mood beta and seasonalities in stock
returns», Journal of Financial Economics 2020).
**Cosa non sappiamo**: non abbiamo trovato verifiche sugli Stati Uniti dopo il 2013. È lo sviluppo 2016-2024 a dirlo, tutto successivo ai dati dello studio.

**Cosa c'era già (cercato in registro, elenco e leve)**: la versione con due fondi (SPHB contro SPLV) è stata messa da parte nelle leve senza calcolo (qui si prova sui
titoli); la 54 guarda il lunedì dello SPY; il modello della 177 ha il giorno della settimana fra i suoi dati d'ingresso (stesso tratto apertura-chiusura), ma non questa
regola; la bassa volatilità mensile è nelle 46 e 65. Chi calcola non guarda i risultati per giorno della settimana della 173 e della 177.

**Perché si affianca al resto**: occupa il capitale solo dall'apertura alla chiusura di due giorni, quando la notte fra azioni (176) è fuori e sopra uno SPY intero
senza debito di notte. Al ribasso vende le agitate: nei cali dovrebbe guadagnare.

## Dati (nessuno nuovo)
Quelli della 176: barre giornaliere aggiustate dei primi 1.500 titoli per scambi (universo deciso mese per mese, `dati/p167/`, `dc.universo_mensile(1500)`), prezzi
ufficiali delle aste (`dati/aste500`, `dati/aste1500`), chiusure non aggiustate (`dati/grezze1500`), SPY, contanti. Periodo: dal 1° aprile 2016 al 31 dicembre 2024
(se le aste o le barre iniziano dopo, dal primo giorno utile, scritto). Fondi esclusi, come nella 176.

## Regole
* **Giorni**: solo le sedute che cadono di lunedì o di venerdì di calendario. Se il lunedì o il venerdì è festa, niente (non si sposta a martedì o giovedì). Sedute
  corte: comprese, chiusura all'asta delle 13:00.
* **Universo del giorno g**: titoli nell'universo del mese, chiusura non aggiustata della seduta prima almeno 5 $, almeno 60 sedute di storia, tutti noti la sera prima.
* **Segnali**, calcolati solo fino alla chiusura della seduta prima di g (punteggio alto = «da scommessa»):
  * V = oscillazione propria: deviazione dello scarto della regressione dei rendimenti chiusura su chiusura sullo SPY, ultime 21 sedute (almeno 18).
  * M = il rendimento giornaliero più alto delle ultime 21 sedute.
  * U = sensibilità all'umore: media di (titolo meno SPY, chiusura su chiusura) nei venerdì meno la media nei lunedì, ultime 252 sedute (almeno 40 venerdì e 40 lunedì).
* **Il lunedì**: comprati gli N col punteggio più basso, venduti allo scoperto gli N col più alto. **Il venerdì**: al contrario.
* **Pesi**: uguali; 50% del conto comprato e 50% venduto. **Entrata** all'asta d'apertura di g (ordine prima delle 9:28), **uscita** all'asta di chiusura di g (entro le 15:50).
  Nessuna posizione resta la notte. Stacco di dividendo e frazionamenti non toccano il rendimento del giorno (`A["giorno"]` di `aste.pannelli`, con `grezze=`).
* **Niente allo scoperto** sui titoli scesi del 7% o più nella seduta prima (regola americana sui ribassi forti); quel posto passa al successivo. Si riporta quanti sono.
* Titolo senza asta d'apertura o di chiusura: si usa la barra, si conta e si riporta.

## Versioni (dichiarate, nessun'altra)
3 segnali (V, M, U) × N = 25 o 50 = 6 portafogli. Si riportano anche solo lunedì e solo venerdì (diagnosi). Per lo sconto **n_versioni = 18** (6 × 3), con gli Sharpe di tutte.
**Versione fissata ora: V, N = 50, lunedì e venerdì.** Non si cambia dopo aver visto i numeri.

## Costi
Aste: nessuno scarto; tassa SEC come nella 172 (`SEC` di `prova_170`); prudenza: un giorno di prestito al 3% l'anno sul venduto. Letture accanto con 0,01%, 0,02% e 0,05% per lato
(entrata e uscita).
**Filtro delle spese, scritto prima**: per posizione le spese sono circa 0,015% (con 0,01% per lato circa 0,025%); il guadagno lordo atteso per posizione, dimezzando lo studio per il
tempo passato, è circa 0,06% (stima). Il rapporto è circa 4 alle aste e 2-3 con lo scarto di prudenza. Nei risultati si riporta il rapporto vero lordo/spese.

## Esame
`stock/ricerca/prova_001/esame.py`: `esame(x = contanti + serie netta (zero la mattina degli altri giorni), confronto = SPY, contanti=contanti, sharpe_versioni=[...6 portafogli
e le diagnosi, 18 in tutto], n_versioni=18)`. Di giorno il conto non prende a prestito la notte: gli interessi sui contanti restano (dichiarato). `vault.controlla_serie(x, 179)`.

## Criterio del proprietario, lettura fissata
**P = SPY tenuto sempre + la versione fissata (50% comprato, 50% venduto, solo lunedì e venerdì, solo di giorno)**, netta, costi di base. Passa se nel 2018-2024 e anche sull'intero
sviluppo rende più dello SPY degli stessi giorni **e** la discesa più grande (chiusura su chiusura) non è superiore, **e** la parte aggiunta da sola ha guadagno netto positivo con t robusto almeno 2
e almeno 6 anni interi su 8 (2017-2024) positivi. Si riporta accanto, senza decidere: 100% per lato; il 2016-2017; la correlazione con la notte della 176 e con la 153; il guadagno nei 20
peggiori lunedì e venerdì dello SPY; la parte al rialzo e al ribasso separate; con 10.000 $ e azioni intere (N = 25); senza i titoli che oggi Alpaca non dà in prestito facile (guarda avanti: solo misura).

## Controlli contro il caso (prima di dire che passa)
* **Segnale rimescolato**: 500 volte si assegnano i punteggi a caso fra i titoli dello stesso giorno e si rifà P: quante volte la lettura passa (tutta, non solo il rendimento).
  Se passa più di 5 volte su 100, la lettura non dice niente e la prova non passa.
* **Giorni finti**: la stessa regola (segno del lunedì al primo giorno, del venerdì al secondo) sulle altre coppie di giorni diversi della settimana (19 coppie ordinate): posto della coppia lunedì-venerdì.
  Serve almeno fra le prime 2.
* **Titoli usciti dalla borsa**: se passa, si rifà con l'elenco completo (come `prova_176/completo.py`, prova 140) prima di chiamare il revisore.

## Quando si apre il 2025-2026
Solo se P passa tutto quanto sopra **e** backtest-auditor scrive PASS (`vault.segna_apertura(179, ..., revisione=...)`). Una volta, versione fissata, stesso codice: passa se P rende più dello SPY
degli stessi giorni con discesa non superiore e la parte aggiunta è positiva. La bassa volatilità mensile del 2025-2026 è già stata vista (46, 65); questa regola no.

## Per il conto, se passa (non ora)
Il limite dei 25.000 $ per chi compra e vende nello stesso giorno è stato tolto dalla FINRA dal 4 giugno 2026 (Regulatory Notice 26-10, https://www.finra.org/rules-guidance/notices/26-10);
come lo applica Alpaca è da controllare. Il demo di Alpaca fa scadere o esegue in parte gli ordini d'asta (difetto noto).
