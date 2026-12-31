# Prova 267: le casse di risparmio che si trasformano in società per azioni, comprate dopo il primo giorno

Regole scritte il 31 dicembre 2026, prima di ogni calcolo (contate solo le pratiche, nessun prezzo né rendimento).

## Perché dovrebbe funzionare e fonte
Una cassa di risparmio di proprietà dei depositanti che vende azioni per la prima volta non ha vecchi soci che incassano: i soldi
pagati restano nella banca, quindi chi compra possiede il vecchio patrimonio più il denaro versato, spesso sotto il valore di
libro. È piccola, poco seguita; per legge dopo un anno può ricomprare azioni proprie e dopo tre anni può essere comprata da
un'altra banca. Fonti: Peter Lynch, «Beating the Street», 1993 (capitoli sulle casse di risparmio); Seth Klarman, «Margin of
Safety», 1991 (le trasformazioni delle casse); Maksimovic e Unal, Journal of Finance, 1993 (il prezzo basso nelle
trasformazioni). Video: «Thrift Conversions: Jim Royal on special situations with Tobias Carlisle», The Acquirers Podcast,
https://www.youtube.com/watch?v=HNLGIW2HaOg (dal solo titolo e descrizione; trascrizione non letta).
Il balzo del primo giorno va ai depositanti che sottoscrivono: qui non si conta.

Nessuna parente trovata nel registro (cercate casse di risparmio, mutua, trasformazione, sottoscrizione, depositanti, Lynch,
Klarman, Maksimovic, Unal).

## Dati e disponibilità
* Elenco: ricerca a testo intero della SEC, moduli 424B3 con «subscription offering» e «community offering», 2016-2024: 66 società
  alla prima pratica (conteggio del 31 dicembre 2026: da 3 a 14 l'anno), 60 con codice attività 6035 o 6036.
* Completamento: primo 8-K successivo che annuncia la conclusione della trasformazione (data e ora di accettazione).
* Prezzi: Alpaca (anche società sparite), simbolo da `ricerca/legame.py`; contare quante restano fuori perché non quotate su una
  borsa (stimate circa un terzo). Barre a volume zero buttate. KRE e SPY per confronto e copertura.

## Universo
Società con codice attività 6035, 6036 o 6022 nell'elenco sopra, quotate. Dentro sia la prima trasformazione sia la seconda fase
(la società madre vende il resto). Offerte di sole compagnie di assicurazione escluse.

## Segnale, entrata, uscita, quote
* Segnale: l'8-K di conclusione è pubblico e il titolo ha almeno una barra (per la seconda fase: la prima barra dopo il
  completamento).
* Entrata: apertura della seduta successiva a tutte e due le condizioni.
* Ogni titolo vale il 5% del conto, al massimo 12 insieme (chi arriva a posti pieni si salta, contato). I soldi escono dallo SPY:
  SPY = 100% meno le posizioni. Si ribilancia lo SPY solo alle entrate e alle uscite.
* Uscita: dopo 756 sedute, o all'ultimo prezzo se la società è comprata. Se sparisce senza acquisto documentato (8-K) l'ultimo
  prezzo si riduce del 30%. Al 31 dicembre 2024 le posizioni aperte si valutano a mercato.

| Versione | Cosa cambia |
|---|---|
| **A (fissata)** | entrata al completamento, uscita a 756 sedute |
| B | entrata alla seduta 253 (dopo il divieto di riacquisto), uscita alla 756 |
| C | come A, ma SPY resta al 100% e contro le casse si vende allo scoperto KRE per lo stesso valore (quote intere) |

Conto di partenza 10.000 $.

## Spese
`stock/README.md`, con scarto **0,50% per lato** sulle casse (titoli sottili: più prudente dello 0,05% della scheda), 0,02% su SPY e
KRE. Versione C: interessi 6,75% sui lunghi oltre il 100% (il ricavato dei corti non li riduce), prestito di KRE 3% l'anno,
margini della scheda, dividendi pagati. Dividendi incassati sui lunghi. Adesione a offerte volontarie: nessuna (100 $).

## Lettura scritta prima (versione A)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni 2016-2024 con discesa peggiore non superiore.
2. Due probabilità di battere lo SPY, almeno 0,80: `confronto_spy.probabilita_di_battere_lo_spy`; e `esame.sconto.probabilita`
   sulla serie differenza (A meno SPY), con le tre differenze in `sharpe_versioni=` e `n_versioni=3`.
3. Segnale rimescolato: 1.000 giri in cui ogni cassa è sostituita da una banca quotata a caso (codici 602x e 603x, fuori
   dall'elenco, con barre quel giorno), stesse date, durate, pesi e spese; il criterio 1 passa al massimo in 50 giri.
4. Esame intero (obbligatorio): `esame(x, confronto=spy, contanti=..., sharpe_versioni=<tre Sharpe>, n_versioni=3)` e
   `ricerca/giudizio.py`: al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80.
Si riportano anche, solo come informazione, il numero di casse entrate per anno e la differenza contro KRE.

## 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice, comprese le casse già in portafoglio: rende più dello SPY con discesa non superiore.

## Cosa la farebbe fallire
Le banche piccole rendono meno dello SPY per anni interi; pochi titoli; scarti larghi; l'elenco perde le società che non usano
quelle parole. Il controllo dei dati si ferma se meno di 30 società hanno prezzi.
