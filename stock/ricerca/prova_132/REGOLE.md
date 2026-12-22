# Prova 132: quello che dicono le opzioni di ogni azione (storia gratuita dal 2019), regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Xing, Zhang e Zhao 2010 (*JFQA*): le azioni con le opzioni di protezione più care («inclinazione» alta) rendono meno per mesi; Cremers e Weinbaum 2010 (*JFQA*): le azioni con le opzioni di acquisto più care di quelle di vendita rendono di più; An, Ang, Bali e Cakici 2014 (*JF*). Chi sa compra opzioni prima, il prezzo dell'azione segue. Dato mai usato (le prove con le opzioni usavano indici del Cboe). Dichiarato: effetto indebolito dopo la pubblicazione; 6 anni soli.

## Dati (provati il 22 dicembre: rispondono)
`post-no-preference/options` di DoltHub: `option_chain` (per data e simbolo: scadenze, prezzi, volatilità implicita, delta) dal febbraio 2019, anche società poi uscite. Circa 17 secondi a richiesta: universo di **300** azioni più scambiate (fondi esclusi), una data al mese (l'ultima disponibile del mese), 70 mesi = circa 21.000 richieste, al massimo 4 insieme (circa un giorno; in alternativa clonare l'archivio con `dolt`). Controllo del salvataggio nella storia dell'archivio come nella prova 130. Prezzi Alpaca.

## Segnale (scadenza fra 20 e 60 giorni, la più vicina a 30; solo opzioni con denaro maggiore di zero)
* INCLINAZIONE = volatilità della vendita con delta più vicino a -0,25 meno volatilità dell'acquisto con delta più vicino a 0,50.
* SCARTO = media, sugli stessi prezzi di esercizio con delta d'acquisto 0,30-0,70, di (volatilità acquisto - volatilità vendita).
* Ordine alla chiusura del giorno di borsa dopo la data dei dati; tenuta un mese.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | le 30 con INCLINAZIONE più bassa, 100% |
| V2 | 100% SPY + 50% le 30 più basse - 50% le 30 più alte |
| V3 | le 30 con SCARTO più alto, 100% |
| V4 | 100% SPY + 50% le 30 con SCARTO più cresciuto sul mese prima - 50% le 30 con più calato |
| V5 | le 30 con la somma dei ranghi (bassa INCLINAZIONE, alto SCARTO) migliore, 100% |
| V6 | V5 al 150% |

Costi per lato: 0,02% sulle 100 più scambiate, 0,05% sulle altre. Controlli: 200 portafogli a caso; universo a pesi uguali; ritardo di un mese.

## Periodo, esame, consegne (uguali per le prove 128-133)
* Sviluppo: 1/3/2019 (il dato non esiste prima: 2016-2018 mancano) - 31/12/2024 (`stock/VAULT.md`, controllo di `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti il giorno prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)` (sempre oltre i contanti): t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 **o, per questa prova, dal primo mese con dati (2019)**. Niente sconto per il numero delle prove (decisione dell'11 dicembre).
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra quello dello SPY negli stessi giorni E discesa massima non peggiore di quella dello SPY. Si scrivono anche anni, beta, rendimento nel 2018, 2020 e 2022 e nei giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): debito oltre il 100% del conto 6,75% l'anno su 360 giorni; corti: prestito 3% l'anno, dividendi pagati, nessun interesse sul ricavato; margine controllato ogni giorno con chiusura forzata (regole del 19 dicembre), il conto non va sotto zero; somma di lunghi e corti mai oltre 2 volte il conto alla decisione; niente corti di frazioni; tassa SEC 0,00206% sulle vendite.
* Versione **fissata ora** per il periodo chiuso (2/1/2025-11/12/2026): **V5**. Si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede) e revisione, con lo stesso codice.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, test sui conti. Serie controllate (buchi, frazionamenti, simboli riusati, società sparite) prima di entrare.
