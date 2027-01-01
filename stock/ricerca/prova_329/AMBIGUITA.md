# Prova 329: ambiguità chiuse prima di ogni rendimento
Scritte il 1° gennaio 2027 alle 05:55 UTC, prima di scaricare le aste e le barre al minuto e prima di calcolare qualsiasi rendimento. Lettura sempre la più ovvia.

## Universo
1. «Le 500 società ... chiusura fra 5 e 250 $»: prima si applicano fondi, barre a volume zero e prezzo, poi si prendono le 500 più scambiate. (`dati/p329/conta.py` dello scout faceva prima le 500 e poi il prezzo, senza tetto.)
2. Controvalore mediano: 20 barre della stessa serie, quella di t compresa. Nella versione 2 fino a t-1 (il controvalore di t alle 15:45 non si conosce).
3. Fondi («elenco proprio»): nomi di oggi che dicono fondo (espressione in `universo.py`), più le serie `DWTI`, `UWTI`, `SPYU`, `ETH`, `MSTX`. Il nome di oggi non vale quando il simbolo è stato riusato: una serie di società con simbolo poi preso da un fondo resta (`BITA` di Bitauto, `AAAP`, `INFO`, `SDC`, `ULTI`, `WT`).
4. Titoli di prova della borsa trovati in `barre_tutte.parquet` (`IBO` 2017-2018, `IGZ`, `CBX`, `CBO`): tolti. Difetto dei dati comuni, segnalato e non corretto.
5. Nome e vecchio nome: righe con stesso giorno, stessa chiusura e stesso controvalore contano una volta. Due classi di azioni della stessa società restano due titoli.

## Segnale, entrata, uscita
6. Centesimi: da `c_r` arrotondata al centesimo.
7. Divieto del 10%: V1 e V3 chiusura corretta di t contro quella di t-1; V2 prezzo delle 15:44 contro la chiusura di t-1. Il titolo saltato non viene sostituito.
8. Prezzi: asta ufficiale (apertura e chiusura) di Alpaca, come chiede `stock/README.md`. Se manca un'asta o dista oltre il 5% dalla barra giornaliera, per quel titolo e giorno si usa la barra, e si conta. Senza barra quel giorno l'ordine non si esegue.
9. Barre e aste chieste senza `asof`. Il prezzo delle 15:44 che dista oltre il 20% dalla chiusura del giorno è un altro titolo: scartato e contato.
10. Giorni con chiusura alle 13:00: la versione 2 usa il minuto 12:44.
11. Quote intere: parte = 5% del conto di quel momento, numero di azioni = parte divisa per l'ultimo prezzo noto all'ordine (V1 e V3: `c_r` di t; V2: prezzo delle 15:44), per difetto. Comprate e vendute.
12. V2: guadagno da chiusura di t a chiusura di t+1 con il fattore corretto/grezzo delle barre dopo `correggi()` (dividendi e frazionamenti: chi compra incassa, chi vende paga).
13. Giorni: dal primo t con 20 barre (febbraio 2016) al 31 dicembre 2024. Il conto a 10.000 $ si compone giorno dopo giorno.

## Contanti, giudizio
14. I contanti del conto non rendono interessi (Alpaca non li paga di suo); l'esame toglie il rendimento dei buoni del Tesoro, come per tutte le prove. Accanto, solo come informazione, il conto con gli interessi accreditati.
15. «Le due probabilità»: (a) Sharpe sopra quello dello SPY (`confronto_spy`), (b) serie strategia meno SPY con lo sconto per 3 versioni (Sharpe delle tre serie differenza).
16. Segnale rimescolato: ogni giorno due gruppi disgiunti presi a caso dall'universo, grandi quanto i gruppi veri (al massimo 20), seme 329, 100 giri, stesse regole di vendita saltata, quote e spese.

## Dove sta ogni costo di `stock/README.md` (`conto.py`, funzione `giorno`)
| Costo | Valore | Nel calcolo |
|---|---|---|
| Commissione | 0 | nessuna voce |
| Tassa SEC | 20,60 $ per milione venduto | su uscita dei comprati ed entrata dei venduti |
| Tassa FINRA | 0,000166 $ per azione venduta, al massimo 8,30 $ | stessi ordini |
| Aste | 0,0043 $ per azione per lato, senza scarto | su ogni entrata e uscita |
| Scarto 0,02% per lato | solo informazione | variante «scarto» |
| Prestito | 3% l'anno sul valore venduto | V1 e V3: 3%/252 per giorno di posizione; V2: 3%/360 per giorno di calendario. Informazione: 0% e 15% |
| Titoli difficili da prestare | solo informazione | variante che salta i venduti non segnati `facile_prestito` oggi (assenti dall'elenco compresi) |
| Dividendi | comprati incassano, venduti pagano | V2 nel fattore corretto; V1 e V3 non tengono la notte |
| Operazioni volontarie | 100 $ | non si presentano (tenute di un giorno) |
| Debito e margine | nessun debito: comprato al massimo 100% | interessi sul debito: zero. Margine minimo (30% corti, 25% lunghi, al massimo circa 55% del conto) non si tocca; conto mai sotto zero, controllato |
| Notte | comprato più venduto al massimo 200% | V2: circa 200%, riportato; ribilanciata ogni giorno |

## Aggiunte dopo il calcolo (1° gennaio 2027, 07:22 UTC), dichiarate come tali
* Primo giro di `conto.py` interrotto da un controllo prima di ogni risultato: la versione 2 comincia un giorno dopo (3 febbraio 2016, le servono 20 giorni fino a t-1). Ogni versione si confronta con lo SPY dei suoi giorni. Righe «interrotta» in `varianti.csv`.
* Versione 2, scostamento trovato dopo: il margine dei candidati (560 fra 3 e 400 $) non basta sempre per 500 titoli fra 5 e 250 $: 624 giorni su 2.243 ne hanno meno di 500 (minimo 471). Mancano i meno scambiati. Non rifatto.
