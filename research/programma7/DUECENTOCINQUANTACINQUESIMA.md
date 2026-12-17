# Prova 255 (TC), misura in avanti: le monete che entrano nella lista «di tendenza» di CoinGecko (idea 126 del registro)

Bozza dello scout del 17 dicembre 2026 (giro delle 20:17), **scritta prima di guardare qualunque rendimento** di questo segnale. Numero e commit li dà la sessione principale. È una
**misura in avanti a tavolino**, come i fatti gravi e la voce 14: non cambia G1, F5, né il paper né il demo; se serve, diventa una strategia con regole scritte prima e il flusso di sempre.

## Il perché
* L'idea 126 (31 ottobre) diceva: «lo storico gratuito non c'è, si raccoglie da oggi e si prova con almeno 6 mesi di dati». **Quel numero era sbagliato per eventi così frequenti**: `research/notizie/archivio/tendenze.csv`
  (dal 31 ottobre 2026, 315 giri, 15 monete a giro) ha già circa **230 «prime entrate» in 47 giorni** di monete con il perpetuo su Binance (conteggio delle righe, nessun prezzo guardato): circa 4-5 al giorno.
  Servono 60-150 casi, cioè **3-6 settimane**, non 6 mesi.
* **Dato mai usato**: il registro non ha nessuna prova con la lista di tendenza di CoinGecko (cercato per `trending`, `tendenza`, `coingecko`: solo la 142, i settori, e la riga della coda 126). Le idee vicine sono
  «non si fa» per mancanza di storico (77 Wikipedia, 90 Google) o su un'altra misura di attenzione (115/138 numero di articoli sui giornali).
* **Fonti, con il segno che non è deciso**: Barber e Odean (RFS 2008, l'attenzione spinge i piccoli investitori a comprare ciò che sale nelle notizie); Da, Engelberg e Gao («In Search of Attention», JF 2011:
  dopo uno scatto di attenzione, rialzo per circa due settimane e poi ritorno indietro: il verso nei primi giorni è **su**); per le monete Vo (2024, l'effetto vale più nelle monete grandi e il ritorno è solo parziale),
  Pham e altri (PLOS ONE 2024, inversioni legate all'attenzione, segno cambiato con la pandemia), Maître, Pugachyov e Weigert (CFR 25-02: +0,70% nello stesso giorno e +0,11% il giorno dopo con l'attenzione
  da Twitter). Letti solo i riassunti del motore di ricerca. Due ricerche di video su YouTube (CoinGecko trending, strategie dopo la lista): solo tutorial su come aprire la pagina, nessuna regola verificabile.
* **Chi perde dall'altra parte**: chi compra dopo averla vista nella lista arriva dopo chi è già dentro e paga il prezzo della folla (verso giù); oppure chi vende subito perde perché l'attenzione continua a
  portare compratori nei giorni dopo (verso su). Gli studi dicono **tutti e due**, per questo la misura giudica **i due versi con la spesa dell'errore divisa a metà** (punto 9).
* **Dubbi scritti prima**: (1) quando una moneta entra nella lista ha già mosso il prezzo: la regola entra dopo, non anticipa; (2) le monete di tendenza sono spesso piccole e il perpetuo costa di più:
  filtro sul volume (punto 3); (3) l'elenco di CoinGecko può essere pilotato da chi compra pubblicità o clic: si vede solo in avanti; (4) sigla uguale per monete diverse (punto 2).
* **Stima onesta su 1.000 USDT** (non calcolata su rendimenti): se c'è un effetto netto di 1,5% a caso, 3 giorni di tenuta, circa 3 casi al giorno ammessi, 12 posizioni insieme a 25 USDT di margine con leva 3: circa
  +1,5% × 3 × 365 × 75 USDT di posizione ≈ 1.200 USDT lordi: **troppo alto per essere credibile**, i casi veri saranno molto meno liquidi. Prendo come valore se riesce **150-300 USDT l'anno** e probabilità **0,10**
  (famiglia dell'attenzione: 115, 138, 90, 77 non hanno retto): **atteso circa 20-25 USDT l'anno**. È la stima più alta del giro perché i casi arrivano in fretta.

## Il dato
* `research/notizie/archivio/tendenze.csv`: ora (UTC), posizione, id di CoinGecko, sigla, nome, rango per capitalizzazione; scritto a ogni giro della raccolta (circa ogni 4 ore) da `research/notizie/raccolta.py`,
  committato dal sistema. **Il commit della riga è la prova dell'ora**: l'ora vera della riga è il più tardi fra l'ora scritta e l'ora del commit che l'ha portata in git.
* Prezzi: mark di Binance a un'ora (`markPriceKlines`), volume e funding veri dalle candele e dal registro del funding di Binance. Nessun altro dato.
* Dal 18 dicembre 2026 in avanti. **Le righe fino al 17 dicembre non si usano per nessun rendimento** (restano come periodo non guardato, per un'eventuale seconda lettura decisa dal proprietario).

## Le regole (fissate qui, prima della prima misura)
1. **Evento**: una moneta che compare in un giro della lista **e non è comparsa in nessun giro dei 7 giorni prima** (prima entrata). Una moneta già entrata non genera un altro evento prima di 7 giorni
   senza comparire.
2. **Abbinamento al perpetuo**: la sigla deve coincidere con un perpetuo in USDT di Binance dell'elenco dei nomi del mese (`research/notizie/nomi_AAAA-MM.json`), il rango per capitalizzazione deve essere
   scritto e **non oltre 1.000**, e la prima parola del nome deve coincidere (senza maiuscole) con quella del nome nell'elenco. Gli abbinamenti ambigui si scartano e si elencano nel foglio (ci sono sigle
   uguali per monete diverse, per esempio «SP»). Nessun controllo a mano caso per caso.
3. **Ammessa** se il perpetuo è attivo alla data e il volume del perpetuo nelle 24 ore **prima** dell'evento è almeno 5 milioni di USDT (dalle candele a un'ora, fino all'ora dell'evento). Bitcoin ed Ether
   non entrano mai (sono sempre in lista); stablecoin e monete avvolte neppure.
4. **Ingresso**: apertura della prima ora intera dopo l'ora vera dell'evento (punto sopra) più un'ora; **uscita** all'apertura dopo 24 ore, 72 ore e 168 ore (tre misure della stessa operazione, **la principale è 72 ore**).
5. **Rendimento di un caso**: rendimento del mark della moneta meno rendimento del mark di Bitcoin nella stessa finestra; spese di andata e ritorno 0,14% (comprendono lo scarto di prezzo; Bitcoin, Ether
   e Solana non entrano o hanno 0,12%) e il funding vero di Binance dell'intervallo (pagato o incassato secondo il verso). Si calcolano due serie: **verso su** (comprare) e **verso giù** (vendere); i due versi
   non hanno una scelta fra loro: sono le due ipotesi della misura.
6. **Cosa si scrive ogni giorno** (script `tendenza_coingecko_lettura.py`, da scrivere prima del primo giudizio, non cambia queste regole): il foglio
   `research/notizie/tendenza/AAAA-MM-GG.md` elenca gli eventi del giorno con ora vera, sigla, rango, posizione nella lista, ammessi o scartati e perché, **prima di qualunque prezzo del giorno**, e si committa.
   Una riga non si cambia; una correzione si scrive sotto con la sua ora. Una mattina saltata si scrive nel diario e non si recupera. I rendimenti si misurano solo quando le finestre sono complete.
7. **Informazioni solo descrittive** (non entrano nel giudizio, si riportano): con o senza articoli che citano la moneta nelle 24 ore prima (archivio delle notizie, `REGOLE.md` sezione 2); posizione 1-3 contro
   4-15; rango sotto 300 contro sopra; rendimento della moneta nelle 24 ore prima (dal mark, solo fino all'ingresso) sopra +15% o no; quota degli eventi nel lato venduto di G1 quel giorno
   (letta dalle risposte `ops/results`); correlazione fra i rendimenti dei casi dello stesso giorno.
8. **Quanti casi**: al giorno circa 3 ammessi (stima dal conteggio delle righe, non dai prezzi). Il conteggio dei casi si scrive ogni lunedì; se in 3 settimane ci sono meno di 40 ammessi, il volume minimo
   si abbassa a 2 milioni **una volta sola, in avanti, con la nota scritta**, e i casi con il filtro vecchio restano separati.

## Il giudizio (fissato qui)
9. **Quando**: da **30 casi con le 72 ore complete**, a ogni lunedì; ogni verso (su e giù) si giudica da solo. Il verso **serve** se la media netta a 72 ore è almeno **+1% a caso**, la direzione è giusta in
   almeno il **55%** dei casi e il t (t sui casi, e anche con i casi dello stesso giorno messi insieme: **vale il più basso**) supera la soglia della spesa dell'errore con esponente 2 **divisa a metà fra i due versi**:
   α = 0,0228 × min(1; n/60)² per i due versi insieme, soglia = Φ⁻¹(1 − α/2). Numeri: **t ≥ 2,76 a 30 casi, 2,57 a 40, 2,41 a 50, 2,28 da 60 casi in su**.
10. Dopo **150 casi** senza che nessun verso serva, la misura si ferma e si scrive il perché (verdetto «non serve», a meno che il proprietario dica altro). Prima dei 150 non si dice mai «non serve».
11. Se un verso serve: una strategia con regole scritte prima nel conto delle prove (una famiglia nuova: conto delle prove +1), cancello 0 contro G1 e F5 (quota delle monete sullo **stesso lato**, a caso circa
    25%, e correlazione per rango del segnale con quello di F5 con soglie scritte prima), revisione di backtest-auditor, paper deciso dalla sessione principale, demo e soldi veri dal proprietario.
12. Limiti dichiarati: sono eventi in avanti e non sul passato, quindi **nessuno sconto per le prove vecchie**, ma ogni dato scritto qui dentro (il filtro sul volume, il lag di un'ora, la finestra di 72 ore) è
    fissato prima e non si cambia dopo i primi casi. Nessuna regola di gestione del rischio (stop, uscita sul massimo) dentro la misura.

## Cosa si consegna
Lo script della lettura, lo script della misura (`tendenza_coingecko_misura.py`, scrive `research/notizie/tendenza/RISULTATI.md` ogni lunedì con i numeri del punto 9 e le colonne del punto 7), una riga nel
registro (idea 126 → misura in avanti TC) e la riga nel diario. Nessuna spesa, nessun servizio nuovo (CoinGecko è già raccolto).

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (strategy-scout, giro delle 20:17 del 17 dicembre; riprende l'idea 126; Barber e Odean 2008, Da, Engelberg e Gao 2011), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_tendenza_coingecko_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).

## Chiuso prima della prima misura (17 dicembre 2026, sessione principale; nessun evento valido ancora)
* Il foglio giornaliero scrive «abbinata (il volume si controlla nella misura)»: il filtro dei 5 milioni lo applica la misura, con le
  candele del giorno dopo; la regola resta la stessa.
* **Il funding**: quello vero dei file mensili di data.binance.vision quando ci sono; per i giorni del mese in corso, la stima dal premio
  come fa il paper del programma 6, segnata come stima; il giudizio si rifà con il funding vero quando esce il file del mese.
* Il funding si conta sulle due gambe (la moneta e il Bitcoin, ognuna con il suo verso); il netto senza la gamba del Bitcoin resta accanto.
* Cartella delle uscite: `research/notizie/tendenze_coingecko/`. Il volume abbassato a 2 milioni (punto 8) si decide a mano, con la nota
  scritta, se dopo 3 settimane gli ammessi sono meno di 40.
