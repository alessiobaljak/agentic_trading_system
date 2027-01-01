# Prova 034 - La stessa ora si ripete: candele di 1 ora, tutte le coppie

Scritte il 1° gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato: dei prezzi 2015-2024 sono stati contati solo i segnali.

## Perché dovrebbe funzionare
- Chi converte valuta per mestiere (imprese, fondi, esportatori, banche che servono i clienti) lo fa spesso alle stesse ore, ogni giorno, e paga chi gli sta di fronte. Se un'ora di una coppia è stata spinta da una parte per mesi, il flusso che la spinge può esserci anche domani.
- Fonti: Heston, Korajczyk, Sadka, «Intraday Patterns in the Cross-section of Stock Returns», Journal of Finance 2010 (azioni: il rendimento di una mezz'ora continua alla stessa mezz'ora per 40 giorni, per pochi centesimi di punto). Breedon, Ranaldo, «Intraday patterns in FX returns and order flow», Journal of Money, Credit and Banking 2013 (valute: effetto dell'ora, legato al flusso degli ordini).
- Onestà: Heston studia azioni, non valute; il guadagno lordo atteso è vicino alla spesa.
- Parenti (solo i nomi): forex 24 (direzione fissa nelle ore d'ufficio), forex 22 (programma che impara sulle candele). Domanda diversa: la regola sceglie da sola, ora per ora e coppia per coppia, solo dal passato recente di quella stessa ora.

## Dati
Prezzi a un minuto di HistData (`dati.minuti`, ora di Greenwich, prezzo di vendita), tutte le 48 coppie di `coppie.TUTTE`, dal 2015 (solo per dare storia) al 31 dicembre 2024. Spese da `spese`. Gratuiti e già scaricati.

## Gruppo deciso prima
Le 28 coppie di `coppie.PRINCIPALI + coppie.INCROCI`: sono quelle che costano meno. Accanto, senza decidere da sole: le altre 20, tutte le 48, e ogni coppia da sola (una coppia passa solo contando nella probabilità tutte le 48).

## Segnale
- L'«ora H» è l'ora dell'orologio di **Londra** (`Europe/London`, con l'ora legale). Rendimento dell'ora H nel giorno d: chiusura dell'ultimo minuto prima di H:55, diviso apertura del primo minuto da H:05, meno 1. Vale se ci sono almeno 15 minuti fra H:05 e H:54, altrimenti manca.
- Si escludono le ore che cominciano alle 16, 17 o 18 di **New York**. Giorni: da lunedì a venerdì, data di Londra.
- Per il giorno d e l'ora H: media m, scarto tipo s e numero n dei valori di quell'ora negli ultimi N giorni di calendario di lavoro **prima** di d (righe, giorno d escluso); servono almeno 50 valori (N=60) o 200 (N=250). t = m / (s / radice di n).
- L'ora è «accesa» se |t| >= 2,5; verso = segno di m.
- **Blocco**: ore accese consecutive dello stesso verso nello stesso giorno di Londra (un'ora spenta, esclusa o di verso opposto lo chiude). Si scambia solo se |somma delle m del blocco| >= K.
- Tutto il segnale del giorno d è noto alla fine del giorno d-1. Nessuna tabella delle differenze nel segnale.

## Entrata e uscita
- Entrata a mercato al primo prezzo da H:05 della prima ora del blocco (entro 5 minuti, altrimenti il blocco si salta). Uscita a mercato al primo prezzo da H:55 dell'ultima ora; se manca, al primo dopo, contando la notte se passano le 17:00 di New York.
- Le 7:05 e le 12:05 di Londra sono fuori dai 5 minuti che cominciano alle 7:00 e alle 12:00; le altre finestre con spesa per 3 di `forex/README.md` si applicano quando l'ordine ci cade dentro.
- Nessuna protezione né obiettivo (posizioni di poche ore).

## Quote e leva
Ogni operazione vale 0,5 volte il conto. Somma di tutte le posizioni aperte al massimo 5 volte: le nuove di uno stesso istante si dividono in parti uguali lo spazio libero, se non basta per 0,5 ciascuna. Accanto si riportano la massima esposizione netta su ogni valuta, la perdita peggiore dentro il giorno e i giorni 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è fuori dal periodo: si riporta solo se calcolabile con le spese di gennaio 2016, senza entrare nella serie).

## Spese
`spese.differenza` all'ora in cui si compra, `spese.scarto` su ogni ordine, per 3 nelle finestre delle notizie, `spese.notte` se serve. Tutto come in `forex/README.md`.

## Versioni (tre)
| Nome | N | K (somma delle medie del blocco) |
|---|---|---|
| **V1, fissata** | 60 | 0,025% |
| V2 | 250 | 0,025% |
| V3 | 60 | 0,040% |

K = 0,025% è circa il costo di un giro completo. Non si aggiungono altre soglie dopo.

## Casi contati (solo segnali, 2016-2024)
Blocchi l'anno sulle 28 coppie: V1 fra 737 (2024) e 3.036 (2016); V2 fra 4 (2021) e 1.183 (2016); V3 fra 113 e 1.576. Sulle 48: V1 fra 2.343 e 4.688. V2 in certi anni quasi non opera: è scritto prima. Per puro caso una soglia di t 2,5 accende circa 1 ora su 80: una buona parte dei segnali sarà rumore.

## Il conto a mente
V1: circa 1.400 operazioni l'anno x (lordo 0,035% - spesa circa 0,022%) x quota 0,5 = **circa +9% l'anno** se il passato recente di un'ora si ripete per almeno metà di quanto si vede. Con un lordo di 0,015% fa circa **-5% l'anno**. Interessi quasi zero.
Come può chiudere ogni anno: molte operazioni brevi, su 28 coppie, che si rinnovano da sole quando i flussi cambiano.
Probabilità di passare l'esame: circa 3 su 100.

## Controlli prima del calcolo intero
1. Nessun futuro: il segnale del giorno d calcolato su dati tagliati a d-1 è identico.
2. A mano: un acquisto, una vendita, un blocco di più ore, un blocco in una settimana in cui le ore legali di Londra e New York non coincidono.

## Risultati da riportare
Esame intero sulle 28 (V1 decide); guadagno medio per operazione prima e dopo le spese; lo stesso per ora di Londra; conto con differenza doppia; mesi in guadagno su 100.

## Esame
Quello di `forex/README.md` con `esame.esame`: netto positivo dopo tutte le spese, nessun anno 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni.

## Cosa deve succedere nel 2025-2026
Stesso codice, V1: netto positivo nel 2025 e nel tratto del 2026, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte, guadagno lordo medio per operazione sopra la spesa media.

## Cosa la farebbe fallire
Lordo medio sotto la spesa; segnali nati dall'allargarsi abituale della differenza a certe ore (il segnale usa il prezzo di vendita: si vede come guadagno lordo che non diventa netto); flussi che cambiano ora più in fretta di 60 giorni; i buchi del 2023.
