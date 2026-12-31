# Prova 281. Vendere allo scoperto i titoli con più mancate consegne rispetto agli scambi di ogni giorno, coperti con IWM, sopra lo SPY

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

**È la 280 con un solo cambio, deciso per il dato**: la 280 si è fermata prima di ogni rendimento perché il numero di azioni dei bilanci è sbagliato dopo fusioni e scorpori. Qui le mancate consegne si dividono
per le **azioni scambiate in media al giorno**, che sono sempre note. La soglia dello 0,2% delle azioni non ha più senso e sparisce: contano i primi 10 (o 20) in classifica. Il resto è copiato parola per parola dalla
280, scritta dallo scout. Il cambio lo ha scritto la sessione principale, senza rendimenti (non esistono) e dopo aver visto soltanto i conteggi della 280.

## Perché dovrebbe funzionare, e la fonte
Una mancata consegna è un'azione venduta e non consegnata al regolamento: succede di più quando la domanda di venderla allo scoperto supera le
azioni che si trovano in prestito, cioè quando chi la giudica cara non riesce a venderla tutta. Il prezzo resta troppo alto e scende dopo; paga
chi la compra e la tiene. Fonte: T. Stratmann e J. W. Welborn, «Informed short selling, fails-to-deliver, and abnormal returns», Journal of
Empirical Finance 38, 2016 (https://ideas.repec.org/a/eee/empfin/v38y2016ipap81-102.html): rendimenti anomali negativi in proporzione alle
mancate consegne. Limite detto prima: gli autori usano anche i costi veri del prestito, che noi non abbiamo.

Domanda diversa dalle parenti (azioni 22 e 51, dati di vendite allo scoperto): qui le mancate consegne, non il volume venduto. Stessa idea della 280, misurata in un altro modo.

## Dato
* SEC, due file al mese, gratuiti (CUSIP, simbolo del giorno, quantità non consegnata accumulata, prezzo):
  dal 2018 circa `https://www.sec.gov/files/data/fails-deliver-data/cnsfailsAAAAMMa.zip` (e `b`), gli anni prima sotto
  `/files/data/frequently-requested-foia-document-fails-deliver-data/`; gli indirizzi si prendono dalla pagina
  `https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data`. Controllo del 31/12/2026: file 2015-2024 elencati;
  dicembre 2024: 51.500 e 60.165 righe, 1.368 e 1.662 simboli con almeno 1 milione di dollari non consegnati e prezzo da 5 $ (fondi compresi).
* Quando è noto (la SEC pubblica la prima metà a fine mese, la seconda verso il 15 del mese dopo; si sta prudenti): la prima metà del mese M si
  usa dalla 3ª seduta di M+1, la seconda metà di M dalla prima seduta dopo il 20 di M+1.
* Azioni scambiate al giorno: volume **non rettificato** delle barre (`dollari` diviso il prezzo medio, o il volume grezzo), corretto solo per i frazionamenti avvenuti dentro la finestra, così è nella stessa unità delle quantità della SEC.
* Prezzi e società: `ricerca/serie_complete.py` (`barre_complete.parquet`, `attacca_serie()`), `correggi()` di `ricerca/rettifiche.py`.
  Il simbolo della SEC si lega alla serie che aveva quel simbolo in quel giorno; si dice quanti non si legano. **La fermata si conta sull'universo**: se in un anno oltre il
  5% delle 1.500 azioni dell'universo non ha mai un codice della SEC legato, ci si ferma (così non dipende da come si definiscono i fondi nei file della SEC).
* Solo fino al 31/12/2024.

## Universo
Le 1.500 azioni ordinarie americane più scambiate in dollari (media di 60 sedute), prezzo grezzo almeno 5 $, con almeno 60 sedute di storia; fuori i fondi quotati e chiusi (elenco proprio) e le ricevute estere.

## Segnale
Per ogni titolo: media delle quantità non consegnate nei giorni della metà mese (giorno assente nel file = 0) divisa per le azioni scambiate in media al giorno nelle 60 sedute che finiscono con la metà mese.
Un rapporto zero non conta mai. Nessuna soglia. Si riporta, per ogni metà mese, il rapporto del 10° e del 20° in classifica (quanto sono davvero estremi).

## Versioni (tre, registrate tutte)
* **A (fissata)**: conto al 100% in SPY, più: vendite le 10 azioni con il rapporto più alto (3% del conto ciascuna) e comprato IWM per la stessa somma.
* B: come A con 20 azioni all'1,5% ciascuna.
* C: come A, ma contano solo i titoli fra i primi 50 della classifica in tutte e due le ultime metà mese note.

Se i titoli sono meno di 10 (o 20), ogni posto vuoto resta senza corto e senza IWM.

## Entrata, uscita, spese
* Si ribilancia due volte al mese, all'asta di chiusura del giorno in cui la metà mese nuova diventa nota (ordine «cls»). Chi resta in lista non si tocca.
* Conto 10.000 $: corti solo in quote intere (3% = 300 $: si contano i posti che non si possono aprire); un titolo senza barre esce all'ultimo prezzo;
  un'acquisizione o un fallimento si chiude all'ultimo prezzo disponibile e si riporta quante volte.
* Commissioni 0; scarto in asta 0, più 0,0043 $ per azione per lato; tasse sulle vendite. Accanto, solo informazione: 0,05% per lato.
* Prestito 3% l'anno sui corti (accanto, solo informazione, prestito zero e prestito 25%: questi titoli sono spesso difficili da prendere, e su
  Alpaca i difficili non si vendono). **Questo è il limite più grande della prova.**
* Lunghi oltre il 100% del conto (IWM): 6,75% l'anno su 360 giorni; il ricavato dei corti non riduce il debito (accanto, compensato, solo informazione).
* Dividendi: SPY e IWM incassati, corti pagati. Margine di Alpaca controllato ogni giorno, con chiusura forzata.
* Si riporta anche lo stesso conto togliendo i titoli che quel giorno erano sulla lista delle soglie, **solo se** l'elenco storico si trova gratis;
  altrimenti si scrive che manca.

## Lettura, scritta prima (versione A, 2016-2024)
1. Criterio del proprietario: più dello SPY degli stessi giorni, con discesa massima non peggiore.
2. Probabilità di battere lo SPY, tutte e due almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` di A, B, C, `n_versioni=3`).
3. Segnale rimescolato: a ogni ribilanciamento i titoli si estraggono a caso fra quelli dell'universo della stessa fascia di volume (quinti),
   stesso numero e stesse regole, 100 giri con seme fisso; il criterio 1 passa al massimo in 5.
4. Esame intero (`ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

Si riporta la sola gamba (corti contro IWM), gli anni 2016-2020 e 2021-2024, e il peso del peggior titolo (i balzi tipo GameStop nel 2021).

## Nel 2025-2026 (solo se passa tutto e il revisore scrive PASS; una volta, stesso codice)
Più dello SPY degli stessi giorni con discesa non peggiore; netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Un balzo di un titolo molto venduto (2021); prestito troppo caro o impossibile; guadagno della gamba sotto le spese (circa 3 punti l'anno sulla
somma impegnata, fra debito e prestito); effetto presente solo nelle azioni piccole escluse qui.

## Stima prima del calcolo
Probabilità di passare tutto: circa 4%. Se passa: da 1 a 3 punti l'anno sopra lo SPY. È una stima dello scout, senza dati.
