# Prova 291 — FT: la regola di F5 sui perpetui di Binance su azioni, fondi e materie prime (solo in avanti)

Bozza di strategy-scout del 22 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**: nessun rendimento, media di funding o grafico guardato. La numera e la committa la sessione principale; la esegue strategy-researcher (prima in modalità verifica).

## 1. Il perché
* **Mercato nuovo, con chi paga**: su questi contratti comprano a leva i clienti di una borsa di monete, anche quando Wall Street è chiusa. Il tasso di interesse fisso è stato azzerato su almeno due azioni (avviso di Binance del febbraio 2026), quindi il funding lì è quasi solo premio pagato dalla folla. Fonti, non verificate da noi: rapporto di 1Token (20 giugno - 10 luglio 2026, media di più borse: circa 12,6% l'anno contro 2,8% delle monete grandi, https://blog.1token.tech/tradfi-perpetual-arbitrage/); rapporto di BitMEX del primo trimestre 2026 (argento: funding nel fine settimana circa tre volte quello dei giorni feriali, https://www.bitmex.com/blog/2026q1-derivatives-report).
* **Indipendente da F5 sulle monete**: altro universo, altri prezzi.
* **Registro**: nessuna prova usa il funding di questi contratti (`--cerca` azioni, TradFi, XAU: vuoto); la 151 ha provato solo l'inversione del fine settimana (dati troppo corti, numeri negativi); l'idea 41 è il trader in giornata.
* **Contro**: contratti correlati fra loro, pochi mesi di storia, il funding può essere schiacciato da chi fa arbitraggio con le azioni vere. Stima a occhio: se regge, +20% l'anno sulla parte di conto assegnata, probabilità 0,15-0,20.

## 2. Perché solo in avanti
I dati esistono solo dal 2026, cioè nel periodo chiuso (`research/VAULT.md`, regola 6): **niente calcolo sul passato**. Si misura a tavolino dalle decisioni di lunedì **28 dicembre 2026** (o dal primo lunedì dopo il commit, se più tardi). Del passato si leggono solo le candele e il funding che servono al segnale e alla volatilità di quel lunedì.

## 3. Regole (una variante sola, nessuna scelta)
* **Universo**: perpetui in USDT di Binance che non sono monete (in `exchangeInfo`: `underlyingSubType` con «TradFi», o `underlyingType` diverso da COIN) e che seguono un prezzo pubblico: azioni, fondi, indici, metalli, energia, valute. **Esclusi** i contratti su società non quotate e gli indici di monete. Almeno 30 giorni di vita (F5 ne chiede 200: nessuno o quasi li avrebbe), mediana del volume dei 30 giorni almeno 5 milioni di USDT, candela della domenica presente. L'elenco di ogni lunedì si salva, e un contratto chiuso dopo resta nei conti fino alla chiusura.
* **Segnale**: meno la somma del funding dei 7 giorni fino a lunedì 00:00 (con qualunque intervallo di pagamento).
* **Liste e pesi**: quelle di F5 (`pesi_banda`: entrata al 20%, uscita al 40%, pesi secondo l'inverso della volatilità dei 30 giorni), ogni lato al 150% (300% in tutto), tetto del 30% del conto per contratto (l'eccesso va sugli altri dello stesso lato; se non basta resta in contanti).
* **Meno di 20 contratti ammessi**: quella settimana in contanti.
* **Esecuzione**: **lunedì all'apertura dell'ora 15:00 UTC** (Wall Street aperta d'estate e d'inverno; alle 00:05 il prezzo è quello del fine settimana, con poco libro). Se lunedì la borsa americana è chiusa, si fa lo stesso e si segna.
* **Costi**: 0,05% a mercato, scarto 0,02%, funding vero di ogni pagamento. Accanto, senza peso, gli stessi conti con scarto 0,10%.
* **Operazioni societarie**: se Binance annuncia un frazionamento o un adeguamento del contratto, quella posizione si chiude al prezzo prima dell'adeguamento. I dividendi restano nel prezzo come sono.

## 4. Controlli di dati prima del primo lunedì (senza rendimenti)
1. Numero di contratti ammessi il 28 dicembre: se sotto 20, la prova aspetta il primo lunedì con 20.
2. Quota di contratti con funding dei 7 giorni esattamente zero o uguale al valore di base: se sopra il 60% la classifica è vuota; si scrive e la prova si ferma.
3. Tasso di interesse dei contratti (documentazione di Binance) e tipo di ogni contratto, salvati con l'elenco.

## 5. Cosa si consegna ogni primo lunedì del mese
Rendimento netto diviso in prezzo, funding e spese; Sharpe; discesa; settimane positive; numero di contratti per lato e peso massimo; rendimento senza le 3 settimane migliori; correlazione settimanale con F5 sulle stesse settimane; quota del risultato venuta dai metalli, dall'energia, dalle azioni.

## 6. Esame
* I numeri escono **ogni lunedì** (nessuna attesa fissa: decisione del proprietario del 1° novembre 2026); con almeno 26 settimane e il netto negativo la misura si chiude.
* Altrimenti si continua; passa quando `asticella.esame(nuove, candidate)["candidate"]["FT"]["in_vigore"]` è superato (Sharpe corretto da 0,80, t da 3, anno o anni positivi) con almeno 26 settimane, funding più prezzo positivo senza le 3 settimane migliori, e correlazione con F5 sotto 0,5. Poi backtest-auditor. Niente paper, demo o soldi veri prima.

## Conto delle prove
1 variante, famiglia nuova.

## Domande aperte per la sessione principale
* Di quale area sono i perpetui su azioni (backlog, «motore-7»): la bozza sta nelle crypto come la 151.
* Se il conto del proprietario (Svizzera) può operarli: da controllare prima di ogni proposta di demo o di soldi veri.

## Consegna
`research/programma7/duecentonovantunesima.py`, `RISULTATI_DUECENTONOVANTUNESIMA.md`, `risultati_duecentonovantunesima/`, `research/trials/duecentonovantunesima.csv`. Le chiamate ai dati del mese in corso vanno fatte da dove `fapi.binance.com` risponde (la macchina); i file mensili e giornalieri di data.binance.vision rispondono anche da qui.

## Riga del registro proposta
`FT: la regola di F5 (funding dei 7 giorni, banda 20-40%) sui perpetui di Binance su azioni, fondi e materie prime, il lunedì alle 15:00 UTC, 300%, tetto 30%; una variante, solo in avanti dal 28 dicembre 2026.`

## Aggiunto prima della partenza (sessione principale, 22 dicembre 2026)
Prima del 28 dicembre strategy-researcher la controlla in modalità verifica e scrive il programma della misura del lunedì. Solo a tavolino: nessun paper del bot e nessun demo finché il proprietario non
dice di quale area sono questi contratti (crypto o azioni) e se il suo conto dalla Svizzera li può usare.

## Chiuso prima della partenza (sessione principale, 23 dicembre 2026, 08:32 UTC; verifica in `verifica_duecentonovantunesima.md`)
Le venti scelte della verifica sono accettate tutte. Le principali: domenica presente = volume sopra zero; vita da `onboardDate`; volume = mediana dei 30 giorni di calendario; esclusi società non quotate e
indici di monete secondo i tipi di Binance, i fondi a leva restano; funding dei 7 giorni fino alle 00:00 di lunedì comprese; settimana da lunedì 15:00 a lunedì 15:00 UTC; una decisione tardiva vale
ma si segna. Controlli di partenza passati con i dati del 21 dicembre: 83 contratti ammessi (75 azioni e fondi, 5 metalli, 3 energia), funding zero o di base 10,8% (soglia 60%).
Ogni lunedì fra le 13:00 e le 15:00 UTC: `python3 -m research.programma7.duecentonovantunesima`, si guardano gli annunci di Binance sui frazionamenti, si committa subito la decisione.

## Corretto prima della partenza (sessione principale, 28 dicembre 2026, 13:50 UTC; nessun rendimento visto, prima entrata alle 15:00)
**I dividendi non entrano nel segnale.** Su questi contratti Binance paga i dividendi come un funding in più (avvisi «Special Dividend Funding Amount» del 14-26 dicembre 2026): il 21 dicembre alle 01:00 QQQ ha avuto −0,1745% e Broadcom −0,1855%, quasi
tutta la loro somma dei 7 giorni, e la prima decisione li metteva fra i comprati (26% e 13% del conto) per quello. Il perché della prova è il premio pagato dalla folla, non il dividendo. Regola: con due pagamenti nella stessa ora, il più grande in valore assoluto è
il dividendo e resta fuori dal segnale. **Il rendimento della settimana conta invece tutti i pagamenti**, dividendi compresi, perché il prezzo scende dello stesso valore. La decisione calcolata alle 13:43 con la regola di prima è in
`risultati_duecentonovantunesima/decisione_prima_della_correzione_2026-12-28.json` (e nella storia di git): non si usa. Da sapere: i fondi a leva non ricevono il dividendo dal funding, il loro prezzo può scendere allo stacco (avviso del 26 dicembre).
