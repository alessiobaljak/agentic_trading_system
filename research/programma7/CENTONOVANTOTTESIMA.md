# Prova 198 (FE) — il funding estremo come evento, oltre i 42 casi di E4

Regole di strategy-scout del 12 dicembre 2026 (sera), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (sera), **scritte prima di ogni calcolo**; il numero lo assegna la sessione principale. La esegue strategy-researcher
(prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché (guadagno atteso: il più alto della lista)
* **E4 funziona ma ha troppo pochi casi**: la prova 26 (E4) ha +11,67% a evento in 7 giorni (62 eventi, p 0,0047), nel paper ha chiuso 2 operazioni a +81,9% in media
  (`ops/results/0826-12dic-stato-ribilancio.md`, riga 54). Ma il segnale è «Binance accorcia l'intervallo con funding positivo»: **63 casi in tutto**
  (24 nel 2023, 18 nel 2024, 15 nel 2025, 6 nel 2026: `programma6/VENTISEIESIMA.md`). Nel periodo di sviluppo di questa prova (2023-2024) sono circa 42; da soli
  non bastano per un conto che renda decine di punti l'anno.
* **L'idea**: l'intervallo corto è solo il segno visibile che il funding ha toccato il limite. Il fatto economico è l'affollamento estremo dei long che pagano
  moltissimo (chi paga, in media, perde: F3/F5; qui all'estremo e come evento, non come classifica). Se l'effetto sta nel livello del funding e non nel cambio
  di intervallo, la stessa regola scatta anche quando il funding è già enorme ma Binance non ha (ancora) cambiato l'intervallo, e gli eventi si moltiplicano.
  Se l'effetto sta solo nel cambio d'intervallo, FE senza gli eventi di E4 fa zero e lo si saprà: è la domanda.
* **Non è già provata** (`--cerca`: E4, tetto, estrem, intervallo, funding): 26 e 70 usano il cambio d'intervallo; 27 lo stesso su Gate; idea 80 (barrata) guarda il
  prezzo attorno al regolamento, non una posizione di 7 giorni; G1/F5/G11 ordinano il funding in classifica (quinti) ogni giorno o settimana, non lo trattano come
  evento a soglia assoluta con uscita a +30%.
* **Stima onesta**: se riesce (+4% a evento sui casi nuovi, circa 40 casi l'anno, 5% del conto a operazione): circa +8 punti l'anno (+80 USDT su 1.000; con il 300%
  fino a +150). **Probabilità 0,08** (E4 ha p 0,0047 ma visto una volta; Gate non l'ha confermato; il guadagno di E4 è quasi tutto prezzo, quindi l'ipotesi
  «livello, non cambio» è plausibile ma non provata). **Atteso circa 7 USDT**; per operazione se riesce +4-8%.
* **Rischio**: sovrapposizione con G1 (che vende il quinto col funding più alto): si misura la correlazione sugli stessi giorni.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo regolamento con funding vero fino al 31 dicembre 2024.** Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`): nessun uso, nemmeno
  guardare, finché la prova non passa esame e revisione; poi lo apre la sessione principale una volta, stesso codice, nessun ritocco. Per passare lì: media a evento
  positiva dopo i costi, metà del guadagno dello sviluppo almeno e peggiore perdita di un evento non oltre la peggiore dello sviluppo.

## Dati (già disponibili)
* Funding per regolamento con la colonna dell'intervallo, quelli già letti da `programma6/ventiseiesima.eventi(pan)` (file mensili del funding; funzione `eventi`
  mostra come si leggono). Pannello `vault.pannello_sviluppo()`; candele a 1 ora `vault.ore_sviluppo(simbolo)` per l'uscita a +30%.
* Cancello 0: **dire quanti eventi per variante e per anno escono fino al 31 dicembre 2024**, con e senza gli eventi che sono anche E4. Se gli eventi FE che non sono E4
  sono **meno di 60**, la prova si ferma e si scrive (non si abbassa la soglia).

## Il segnale (fissato)
* **Funding equivalente a 8 ore** di un regolamento = tasso del regolamento × (8 / intervallo in ore).
* **Evento** = il primo regolamento in cui il funding equivalente a 8 ore è **≥ +S** e lo era anche al regolamento precedente (due regolamenti di fila: tolto il
  rumore di un tick). S è la variante.
* Un evento per moneta ogni 14 giorni (il primo). Fuori il Bitcoin e l'Ether. Il perpetuo deve esistere da almeno 30 giorni. Serve la candela con volume il giorno
  dell'evento.
* **Entrata**: all'apertura del giorno UTC dopo il secondo regolamento (come E4: giorno dopo). **Uscita**: +30% contro (massimo orario) oppure apertura di 7 giorni
  dopo. Short la moneta e long il Bitcoin per lo stesso valore (come 105 e 26); costi a mercato 0,05%, scarto 0,02% (0,01% sul Bitcoin), funding vero delle due gambe.

## Le 2 varianti (fisse, nessun'altra)
* **A**: S = 0,15% (funding annuo equivalente circa 164%).
* **B**: S = 0,30% (circa 330%).
Non si provano altre soglie, altre tenute, il lato long (E3 è già fallita), né filtri (mercato, dimensione).

## Esame (scritto prima, per eventi con pochi casi)
* Come le prove a eventi (`trentesima.esame`): media a evento sopra zero con p ≤ 0,01 diviso il numero di prove a eventi che scrive la sessione principale;
  bootstrap sulle settimane (eventi della stessa settimana insieme); positiva nelle due metà (per data); positiva senza i 5 migliori.
* **Giudizio con pochi casi**: la decisione vale sugli eventi **che non sono E4** (nuovi, mai visti nei prezzi); gli eventi E4 si riportano a parte. Si guarda anche
  l'intervallo al 95% della media (se include zero e la media è sotto +2%, no). Un solo evento non può pesare più del 25% del guadagno totale (si dice quale è).
* In più: correlazione con G1 e con E4 sugli stessi giorni; il guadagno diviso in prezzo e funding; per anno (2022-2024; gli anni con meno di 5 eventi non contano come
  «anno negativo» ma si dicono); confronto con la stessa moneta in giorni a caso (controllo come la 105).
* **Promettente solo se**: valida come sopra sugli eventi non E4 **e** correlazione con G1 sotto 0,3 **e** almeno 60 eventi non E4. Se passa, in avanti si misura nel paper a eventi accanto a E4.

## Conto delle prove
Famiglia «eventi del funding» (con 26 e 27), 2 varianti: +2 al conto, la sessione principale conferma con `asticella.py`.

## Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<NOME>.md`, `risultati_<nome>/` (eventi_A.csv, eventi_B.csv), varianti in `research/trials/`. A schermo al massimo 20 righe.
Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`198: FE: il funding estremo come evento: short la moneta (long il Bitcoin) dal giorno dopo il secondo regolamento di fila con funding a 8 ore ≥ 0,15% (A) o ≥ 0,30% (B), uscita a +30% o 7 giorni; giudizio sugli eventi che non sono E4; sviluppo fino al 31 dicembre 2024.`
