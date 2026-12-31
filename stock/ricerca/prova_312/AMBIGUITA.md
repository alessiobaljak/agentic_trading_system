# Prova 312: ambiguità chiuse prima di ogni rendimento

Chiuse il 31 dicembre 2026 alle 20:57 (ora universale), prima di scaricare i prezzi al minuto e prima di ogni conto.

1. **Fondi.** Elenco proprio (`dati/p312/fondi_cik.csv` e nome del titolo): società con codice di attività 6221, 6722 o 6726 alla SEC; titoli il cui nome di Alpaca dice ETF, ETN, fondo e simili; simboli noti di strumenti quotati a leva o sulle materie prime (elenco in `casi.py`).
2. **Frazionamenti e raggruppamenti.** Si esclude il giorno se è nell'elenco delle operazioni societarie di Alpaca (frazionamenti, raggruppamenti, dividendi in azioni) oppure se il rapporto fra variazione corretta e grezza della chiusura si scosta di oltre il 10% da 1 (scorpori e simili). Poi `correggi()`. Le barre con dollari scambiati zero si buttano prima.
3. **Apertura grezza** (soglia 5 $): chiusura grezza del giorno prima per (apertura corretta / chiusura corretta del giorno prima).
4. **«Più dollari scambiati»** quando i casi di un giorno sono più di 10: la mediana delle 20 sedute precedenti (nota alle 9:30; i dollari del giorno sarebbero uno sguardo avanti). La scelta si fa fra i casi che hanno la barra delle 9:35.
5. **Barra delle 9:35**: la barra al minuto che comincia alle 9:35:00; il prezzo è la sua apertura. Prezzi grezzi di Alpaca, `asof` alla data del caso.
6. **Asta di chiusura**: lo scambio più grande con i codici di chiusura (come `scarica_aste.py`). Se l'asta manca ma il titolo scambia negli ultimi 10 minuti, vale la chiusura grezza del giorno. Se non scambia negli ultimi 10 minuti è «sospeso»: si ricompra al primo prezzo successivo (apertura grezza del giorno di borsa dopo, o del primo con scambi), e si contano i casi.
7. **Dato mancante** (per la soglia del 5%): nessuna barra al minuto fra le 9:30 e le 10:00, oppure prezzo palesemente di un altro titolo (chiusura grezza delle due fonti diversa di oltre il 25%). La sola barra delle 9:35 mancante con altre barre presenti è una sospensione o un minuto senza scambi: si salta e non conta nel 5%.
8. **Rimescolato**, «senza salto»: salto sotto il 20% (la soglia della V1). Il titolo a caso deve essere nello stesso universo quel giorno. Stesso tetto di 10 al giorno e stesse spese della V1. Seme 312.
9. **Periodo**: dal 1° febbraio 2016 (primo giorno dei casi contati nelle regole) al 31 dicembre 2024, tutte le sedute, anche senza casi.
10. **Contanti**: il conto resta in contanti ogni notte, quindi prende l'interesse (buoni del Tesoro a tre mesi, `contanti.py`) su tutto il valore ogni giorno; il resto è il guadagno oltre gli interessi.
11. **«I valori di README»** come informazione: 0,05% in entrata e 0 in uscita (asta). **«Il doppio di quelli scelti»**: 0,60% e 0,10%. Scelto (nota della sessione): 0,30% e 0,05%.

## Dove sta ogni costo di `stock/README.md`
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `prova.py`, `SEC`, sulla vendita in entrata (valore di oggi anche sul passato) |
| Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $; registro scambi 0,000003 $ per azione per lato | `prova.py`, `TAF`, `CAT` |
| Scarto e slittamento | `prova.py`, `ENTRA` 0,30%, `ESCI` 0,05% |
| 0,0043 $ per azione per lato | `prova.py`, `AZIONE` |
| Prestito 3% l'anno, un giorno su 360 per caso | `prova.py`, `PRESTITO`, sul valore vero; giorni di calendario in più se resta aperto |
| Dividendi | niente resta aperto di notte; per i casi sospesi non contati (si dice nel rapporto) |
| Adesione a operazioni volontarie | nessuna |
| Debito oltre il 100% | non c'è: venduto al massimo 100% |
| Margine dei corti | `prova.py`: si conta nei giorni in cui il margine minimo (30%, o 5 $ ad azione) sarebbe stato superato alla chiusura; conto mai sotto zero |
| Tetto di notte 200% | non si tocca |
| Regola del giornaliero | non applicata al passato (nota della sessione) |

12. **Aggiunto il 31/12/2026 alle 22:01 (ora universale), dopo il controllo dei dati e prima di ogni rendimento.** Con `asof` alla data del caso mancava il 9,9% dei casi della V1 (128 senza barre, 8 di un altro titolo), sopra il 5% delle regole. La causa è nella richiesta, non nel dato: il simbolo di `barre_tutte` è quello di oggi e alla data del caso non esisteva ancora (provati 16 casi, nessuna barra con `asof`, barre presenti e prezzo uguale all'apertura giornaliera senza `asof`). Lettura: prima la richiesta con `asof` come scritto; solo se non dà barre o dà un altro titolo si rifà senza `asof`, e si accetta se la chiusura torna entro il 25% con la serie giornaliera. La soglia del 5% si applica a quello che manca dopo.
