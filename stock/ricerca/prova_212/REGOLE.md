# Prova 212: comprare i fondi chiusi quando scade l'offerta di diritti

Regole scritte il 29 dicembre 2026, prima di ogni calcolo di rendimento. Ogni strategia è indipendente (`REGOLE_COMUNI.md`, sezione 4).

## Perché dovrebbe funzionare
Un fondo chiuso che vuole soldi nuovi offre ai soci il diritto di comprare quote a sconto. Il prezzo di sottoscrizione si calcola spesso sul prezzo di mercato
degli ultimi giorni dell'offerta. Chi non vuole versare vende, chi vuole versare vende vecchie quote per pagare le nuove, gli arbitraggisti vendono in attesa
delle nuove: tutti vendono per un motivo che **ha una data di fine, scritta nel prospetto**. Chi compra dopo la scadenza prende il prezzo schiacciato.
Il fondo è piccolo e poco scambiato: il denaro grande non entra, un conto da poche migliaia di dollari sì.

Fonti (dicono che il prezzo si schiaccia durante l'offerta; **il recupero dopo la scadenza non l'ho trovato misurato**: è la domanda della prova):
* Khorana, Wahal, Zenner, «Agency conflicts in closed-end funds: the case of rights offerings», Journal of Financial and Quantitative Analysis, 2002
  (resolve.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/agency-conflicts-in-closedend-funds-the-case-of-rights-offerings/A9BD552704DEECFB4E2BC7E2627D42EC).
* Seeking Alpha, «CLM and CRF: rights offerings post-mortem» (seekingalpha.com/article/4432107).
* Video: ricerca su YouTube fatta, trovato solo materiale generale sullo sconto dei fondi chiusi (youtube.com/watch?v=xd--b3dvReY), nessuna regola precisa.

Parenti per nome: 71 e 148 (fondi chiusi), 143 e 210 (offerte con scadenza), 190 (collocamenti). Domanda diversa: la pressione di vendita a termine di
un'offerta di diritti di un fondo, non lo sconto in sé né un riacquisto.

## Dati (gratuiti)
* Eventi: ricerca testuale EDGAR (`efts.sec.gov/LATEST/search-index`), moduli 424B1, 424B2, 424B3, 424B4, 424B5 e 497, parole «rights offering»,
  «subscription price», «expiration date», depositi dal 1° gennaio 2016 al 31 dicembre 2024. Controllo fatto il 29 dicembre: la ricerca risponde
  (a volte errore 500: si riprova); circa 20 fondi per anno nominati nei documenti. Stima 150-200 offerte; il numero vero si conta prima di ogni rendimento.
* La scadenza E: dal supplemento finale del prospetto. Se è prorogata con un avviso depositato prima della vecchia scadenza, vale la nuova.
* Si tengono i fondi chiusi registrati (depositano N-CSR) quotati su NYSE, NYSE American o Nasdaq. Le società di sviluppo d'impresa (BDC) si escludono.
* Prezzi: barre giornaliere Alpaca (tutte le correzioni) con `asof`, `rettifiche.correggi()`, via le barre a volume zero. Società dal legame di
  `legame.py` (mai dal simbolo). SPY dagli stessi dati; contanti da `stock/ricerca/contanti.py`.

## Universo, segnale, esecuzione
* Universo: al giorno prima del primo annuncio, prezzo almeno 3 $ e scambio mediano delle 60 sedute precedenti almeno 250.000 $.
* Segnale: la data E, pubblica settimane prima.
* Entrata: asta di chiusura della **prima seduta dopo E**. Uscita: chiusura della 40ª seduta dopo l'entrata. Fondo cancellato o fuso: ultimo prezzo.
* Quote: base 100% SPY. Ogni evento aperto vale il 10% del conto, preso vendendo SPY; al massimo 5 insieme (se pieni, l'evento si salta; a parità di giorno,
  prima lo scambio più alto). Nessun debito, nessun corto.
* Spese: commissioni 0; anche in asta si conta 0,05% per lato sul fondo (titoli sottili) e 0,02% sullo SPY; tasse SEC e FINRA sulle vendite; dividendi incassati.

## Versioni (tre, scritte ora; fissata V1)
* **V1**: come sopra, 40 sedute.
* V2: 20 sedute.
* V3: come V1, solo se dal giorno prima del primo annuncio alla chiusura di E il fondo ha reso almeno 3 punti meno dello SPY (la pressione c'è stata).

## Lettura scritta prima (2016-2024)
V1 passa solo se valgono tutte:
1. rendimento annuo composto sopra lo SPY degli stessi giorni **e** discesa più grande non peggiore (criterio del proprietario);
2. probabilità, con lo sconto per le 3 versioni, che lo Sharpe di V1 sia sopra quello dello SPY almeno 0,80 (`prova_001/esame.py`, `esame(x, confronto=spy, contanti=c, sharpe_versioni=[V1,V2,V3], n_versioni=3)`);
3. la serie differenza V1 meno SPY, con lo sconto per le 3 versioni, ha probabilità almeno 0,80 (stessa funzione, `n_versioni=3`).
4. con il segnale rimescolato (sotto) la condizione 1 passa al massimo in 5 giri su 100.
Accanto, sempre riportato e fuori dalla lettura: l'esame intero (ogni anno positivo, t da 3), come dice `stock/VAULT.md` (23 dicembre 2026).
Si riportano le tre versioni, e solo per informazione il rendimento di ogni evento contro un paniere di fondi chiusi (PCEF).
**Segnale rimescolato**: 1.000 volte, ogni evento spostato di una distanza a caso fra 60 e 250 sedute (stesso fondo, prima o dopo, senza uscire dal
2016-2024); si conta quante volte passano le condizioni 1, 2 e 3, e la condizione 1 da sola.
Con meno di 60 eventi utili la prova si dichiara «non misurabile».

## Periodo chiuso (solo se passa e il revisore dice PASS)
Stesso codice, solo V1: nel 2025-2026 rende più dello SPY degli stessi giorni con discesa non peggiore. Con meno di 10 eventi è «non concluso» e non va nel paper.

## Cosa la farebbe fallire
Recupero nullo o già avvenuto il giorno di E; offerte troppo rare (nel 2021-2024 sembrano meno: da contare); il fondo sostituisce lo SPY e rende meno
del mercato in salita; scarto vero dei titoli sottili molto sopra 0,05%.

## Stima di chi propone (giudizio, non misura)
Se riesce: 1-3 punti l'anno sopra lo SPY. Probabilità che passi il criterio del proprietario 0,2; che passi tutta la lettura 0,08.

## Correzione prima del calcolo (sessione principale, 29 dicembre 2026)
La condizione 2 chiedeva l'esame intero, con ogni anno positivo: per `stock/VAULT.md` quello si riporta accanto, e la lettura è il criterio del proprietario più la probabilità. Aggiunta la soglia del segnale
rimescolato (condizione 4). Nessun rendimento guardato.
