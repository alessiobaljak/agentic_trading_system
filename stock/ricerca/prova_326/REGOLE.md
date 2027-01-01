# Prova 326: vendere allo scoperto i titoli presi d'assalto dalla curiosità del pubblico (visite di Wikipedia per società)

Scritta il 1° gennaio 2027 (scout delle azioni), prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e la fonte
I piccoli investitori comprano quello che attira l'attenzione, quasi mai vendono allo scoperto: quando molti guardano insieme un titolo che sta salendo, il prezzo va oltre e poi torna. Paga chi compra sull'onda.
- Barber, Huang, Odean, Schwarz, «Attention-Induced Trading and Returns: Evidence from Robinhood Users», Journal of Finance 2022 (gli acquisti di massa annunciano rendimenti negativi): https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.13183
- Da, Engelberg, Gao, «In Search of Attention», Journal of Finance 2011 (attenzione alta: prezzo su a breve, poi rientro).
- Segno opposto, da dire: Pyun, «The Wikipedia effect», Economics Letters 241, 2024 (chi ha più visite in aumento rende di più, ogni settimana): è la versione 3, non quella fissata.
Dato mai usato azione per azione: le visite giornaliere alla voce inglese della società. Parente solo nel dato: azioni 52 (Wikipedia per decidere lo SPY, pagine di economia). Domanda diversa: il singolo titolo.

## Dato e disponibilità
- Visite: `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/<Voce>/daily/<da>/<a>`, gratuito, senza registrazione, dal 1° luglio 2015. Richiesta piccola del 1° gennaio 2027: risponde (GameStop, gennaio 2016).
  **Non verificato**: la richiesta di più anni e quella successiva hanno avuto «troppe richieste» (429). Al massimo 1 richiesta ogni 2 secondi; una richiesta per voce.
- Legame società-voce: dalle tabelle di Wikipedia degli indici S&P 500, 400 e 600 **nelle revisioni di ogni inizio anno** 2016-2024 (hanno il collegamento alla voce; per il 500 anche il numero SEC). **Non verificato.** Wikidata ha rifiutato il nome generico del programma (chiede un indirizzo vero): non si usa e non si inventa un indirizzo.
- Prima di ogni rendimento il ricercatore controlla: legame per almeno l'80% dei membri di ogni anno, e le visite scaricabili. Se no, la prova si ferma («dato non ottenibile») e non si cambia fonte in silenzio.
- Prezzi: `ricerca/dati/barre_tutte.parquet`, `legame_tutte.parquet`, `rettifiche.correggi()`. I file scaricati in `ricerca/dati/p326/`.

## Universo
Membri degli S&P 500, 400, 600 secondo l'ultima revisione nota alla data, prezzo di chiusura almeno 5 $, scambi medi di 20 giorni almeno 5 milioni di dollari. Società che cambiano il titolo della voce: si usa il titolo scritto nella revisione di quell'anno.

## Segnale e ora in cui è noto
- Il giorno di visite t è in orario universale e si considera noto la mattina di t+1: si usa il giorno **di calendario precedente** a quello della seduta.
- Alla chiusura della seduta t+1 si calcola: visite = media dei giorni di calendario chiusi da t-4 a t; base = mediana dei 60 giorni di calendario prima. Balzo = visite/base almeno 3 e base almeno 100 visite al giorno.
- Salita = rendimento delle ultime 5 sedute fino a t, meno quello dell'IWM, almeno +10%.
- Un caso per titolo: dopo un caso, niente altro per 20 sedute.

## Entrata, uscita, quote, spese
- Entrata: vendita allo scoperto all'asta di chiusura di t+1. Uscita: asta di chiusura dopo 10 sedute.
- Ogni posizione 5% del conto, al massimo 20; se arrivano più casi del posto, entrano quelli col balzo più grande. Quote intere: i titoli che costano più della quota si saltano e si contano (conto di 10.000 $, quota 500 $).
- Copertura: IWM comprato per lo stesso valore delle posizioni aperte, riportato ogni giorno di cambio; comprato più venduto al massimo 200%; una volta al mese si riportano tutte e due le gambe al peso scritto.
- Spese di `stock/README.md`: 0,05% per lato (0,02% per le 100 più scambiate e per IWM), aste più 0,0043 $ per azione, prestito 3% l'anno sul valore vero (accanto prestito zero, cinque volte più caro e senza i titoli oggi non facili), tassa SEC e FINRA, dividendi pagati sui corti, debito 6,75% se serve, margine minimo dei corti con chiusura forzata. Interessi sui contanti come in `giudizio.py`.
- Vendita dopo calo del 10% (regola 201): per costruzione il titolo è salito; se il giorno di entrata scende del 10% la vendita si salta.

## Versioni (3), fissata la V1
- **V1 (fissata)**: quella sopra, neutra rispetto alla borsa.
- V2: SPY al 100% del conto sempre, più V1 a metà (posizioni 2,5%, corti al massimo 50%, IWM 50%): totale 200%.
- V3 (Pyun): ogni venerdì alla chiusura, sulle visite fino a giovedì, si comprano i 20 con il rapporto (media 7 giorni / media dei 7 prima) più alto e si vendono i 20 più basso, 2,5% l'uno (50% per lato), una settimana.

Coerenza con l'esame: V1 è comprata e venduta per lo stesso valore, quindi in un anno di borsa in forte calo può guadagnare (i titoli gonfiati scendono più dell'IWM).
Conto a mente: ipotesi circa 400 casi presi l'anno × 1,0% netto in 10 sedute × 5% del conto = circa +20% l'anno, più gli interessi sui contanti. Il numero dei casi e l'1% sono ipotesi (lo studio guarda titoli più piccoli e acquisti più estremi): non contati. Il ricercatore conta i casi prima dei rendimenti; sotto 100 l'anno il conto non torna e lo scrive in cima.

## Lettura scritta prima (2016-2024; dal 1° gennaio 2016)
1. Criterio del proprietario: V1 rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato (stessi giorni e numero di casi, titoli a caso dell'universo saliti almeno del 10% senza balzo escluso il requisito delle visite): il criterio passa al massimo in 5 giri su 100.
4. Esame intero (`giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Accanto, solo come informazione: gli stessi saliti del 10% senza il balzo di visite (quanto aggiunge il dato), e il 2020-2021 a parte.

## Nel 2025-2026 (solo dopo esame e revisione)
Stesso codice: più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la fa fallire
Pochi casi o salite che continuano (titoli presi d'assalto dai gruppi di acquisto, 2020-2021); balzi di visite che sono notizie vere (fusioni: la salita non torna); prestito non disponibile proprio su quei titoli; legame società-voce fatto col senno di poi.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
Controllate le fonti, senza guardare prezzi:
* La voce di Wikipedia con l'elenco dell'S&P 600 nasce nell'estate del 2018: per gli inizi del 2016, 2017 e 2018 non esiste. In quegli anni l'universo sono **solo gli S&P 500 e 400**; l'S&P 600 entra dal primo inizio d'anno in cui la sua pagina esiste (2019). Non si usa la prima versione all'indietro: sarebbe
  sapere dopo chi è rimasto nell'indice. Il controllo dell'80% vale sui membri degli elenchi che esistono. I casi per anno si riportano separati prima e dopo il 2019.
* Wikimedia accetta 10 richieste al minuto da chi non si identifica, e chiede di rispettare l'attesa scritta dopo un rifiuto: le visite si scaricano a una richiesta ogni 10 secondi (`scarica_liste.py`, `scarica_visite.py`), non ogni 2.
* **Membri e voci** (`dati/p326/membri.csv`, da `scarica_visite.py`): la pagina del 600 agli inizi del 2019, 2020 e 2021 elencava l'S&P 1000 (400 più 600, in parte anche chi era appena uscito): si tolgono i titoli già nel 400 o nel 500 di quell'anno, il resto vale come S&P 600 allargato. Dopo questo il 600 ha 595,
  613 e 735 titoli in quei tre anni e circa 600 dal 2022. Nell'elenco del 600 da 169 a 222 titoli l'anno non hanno una voce collegata: restano senza segnale. Legame sui membri di ogni anno: dall'85% in su (soglia 80%).
* **Rinvii**: Wikipedia conta le visite titolo per titolo, e il titolo scritto nell'elenco può essere un rinvio o il nome vecchio della voce. Si scaricano il titolo scritto nell'elenco e quello a cui porta oggi (`voci.json`) e le visite di una società sono **la somma dei due**. Se due società portano alla
  stessa voce (azioni di due classi, per esempio) si tiene quella più scambiata.
* Lo scarico (circa 3.400 voci) dura 10-12 ore: `nohup setsid python3 -m stock.ricerca.prova_326.scarica_visite`, riprende da dove era, diario in `dati/p326/visite.log`, riga finale «VISITE COMPLETE». Solo allora parte il ricercatore.
