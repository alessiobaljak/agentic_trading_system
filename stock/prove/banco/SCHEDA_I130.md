# Scheda I130 — i fondi dei paesi scelti con l'indicatore anticipatore dell'OCSE

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I130 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

L'indicatore anticipatore composito dell'OCSE (CLI) dice dove sta andando l'economia di un paese; le borse dei paesi con l'indicatore che
sale di più rendono di più nel mese dopo.

* Long, Zaremba, Zhou e Bouri, «Macroeconomics matter: Leading economic indicators and the cross-section of global stock returns»,
  *Journal of Financial Markets* 61 (2022), solo il riassunto (https://ideas.repec.org/a/eee/finmar/v61y2022ics1386418122000295.html,
  riletto il 7 dicembre): 39 paesi, sei decenni; il quinto con la variazione «a breve» del CLI più alta batte quello con la più bassa di
  1,43% al mese. Orizzonte della variazione, ritardo e pesi **non** sono nel riassunto.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 4, e allegato C.

## 2. La forma

**D** (rotazione fra fondi), **k = 6** (un quinto dei 31 fondi, come i quinti dello studio).

## 3. Il segnale esatto

* **I fondi** (esistenti nel 2016; i fondi iShares MSCI di un solo paese, e lo SPY per gli Stati Uniti): EWA Australia, EWO Austria, EWK
  Belgio, EWZ Brasile, EWC Canada, ECH Cile, MCHI Cina, EDEN Danimarca, EFNL Finlandia, EWQ Francia, EWG Germania, INDA India, EIDO
  Indonesia, EIRL Irlanda, EIS Israele, EWI Italia, EWJ Giappone, EWY Corea, EWW Messico, EWN Paesi Bassi, ENZL Nuova Zelanda, ENOR
  Norvegia, EPOL Polonia, ERUS Russia, EZA Sudafrica, EWP Spagna, EWD Svezia, EWL Svizzera, TUR Turchia, EWU Regno Unito, SPY Stati Uniti.
* **Il segnale:** alla chiusura dell'ultimo giorno di borsa del mese, per ogni paese, la **versione del CLI pubblicata entro quel giorno**
  (dati dell'epoca, mai quelli rivisti dopo): ultimo valore meno il valore del mese prima, nella stessa versione (variazione di un mese).
  Un paese senza indicatore in quella versione non ha segnale e non si compra.
* Si comprano i **6 con la variazione più alta**, pesi uguali, 98% del conto; si tiene un mese.

## 4. I dati

* **Le versioni dell'epoca del CLI:** l'archivio delle versioni dell'OCSE («MEI Original Release Data and Revisions») o ALFRED, l'archivio
  delle versioni di FRED per le serie del CLI dei paesi. Gratis. **Caricatore nuovo** (`dati/tassi_paesi.py` legge l'OCSE, ma non le
  versioni). Se per qualche mese o paese la versione dell'epoca non si trova, quel mese il paese non ha segnale (si conta).
* Chiusure rettificate di Alpaca dei 31 fondi; DTB3 di FRED. Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«rotazione fra classi e paesi»** (prove 26 e 43; la prova 65 sui fondi dei paesi).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 4): t atteso con i costi **circa 0,5** (caso migliore 1,27): pochi
paesi negoziabili, l'indicatore viene rivisto dopo, Sharpe ben sotto lo SPY anche nel caso migliore.

## 7. I punti che la forma lascia aperti, chiusi prima

* **La variazione di un mese:** il riassunto dice solo «a breve»; un mese è la più corta e non si sceglie guardando i dati.
* **Solo il quinto più alto** comprato, in dollari (i fondi sono in dollari), contro il lungo-corto dello studio.
* **I fondi che spariscono:** ERUS è stato fermato nel marzo 2022; se è in portafoglio quando gli scambi si fermano, vale **zero** dal primo
  giorno senza scambi (lettura prudente), come un titolo che sparisce senza prezzo d'uscita.
* **L'elenco** è quello dei paesi con l'indicatore dell'OCSE e un fondo iShares di un solo paese nel 2016: Hong Kong, Taiwan, Singapore,
  Malesia, Thailandia, Filippine e Perù hanno il fondo ma non l'indicatore.
