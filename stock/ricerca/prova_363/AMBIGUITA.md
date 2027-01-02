# Prova 363: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 08:34 (ora UTC). Fino a qui nessun rendimento calcolato. Lettura scelta: la più ovvia, o quella del codice del conteggio che le regole dicono di riusare.

## Dati
1. Massimo, minimo: da `dati/p176d_barre.parquet` (casa) quando ha tutti i giorni della serie nella finestra, altrimenti barre di Alpaca `feed=sip`, `adjustment=all` (scaricate). Controllo prima di usarlo, su 2019 e 2022: i rapporti massimo/chiusura, minimo/chiusura, apertura/chiusura differiscono di oltre 0,1 punti in meno di 4 righe su 1.000 (`dati/p363/tmp/confronta_p176d.py`). Si usano i **rapporti** col prezzo di chiusura della stessa fonte, moltiplicati per la chiusura corretta di casa: le due fonti possono avere basi di correzione diverse.
2. Apertura: `o_a` di `barre_tutte.parquet` (barre di Alpaca `all`), una sola fonte per tutte le date, anche molto dopo la finestra del segnale.
3. Chiusure corrette: `correggi()` applicata per serie su tutta la storia prima di ogni indicatore (il conteggio dello scout non la applicava: i conteggi possono differire di poco).
4. Riscontro di una serie esterna con la casa, come nelle regole (variazioni di chiusura, scarto oltre 3 punti in più di 3 giorni su 100: fuori, e si conta), fatto per serie e per finestra annuale (agosto dell'anno prima - dicembre dell'anno), anche per p176d.
5. Finestra: indicatori da gennaio dell'anno prima (come il conteggio), massimo e minimo da agosto dell'anno prima. Barre a volume zero (dollari zero) buttate. Niente dopo il 31/12/2024.
6. Universo: titoli di prova CBX, IGZ, ZBZX sempre, IBO fino al 2018; fondi per nome (espressione del conteggio, salvo «Common Stock»/«Ordinary Share»); `cik` da `legame_tutte.parquet` nel giorno del segnale.
7. Stessa serie sotto due nomi (stesso giorno, stesso prezzo grezzo e stessi dollari scambiati): fra i segnali di un giorno conta una volta sola.

## Segnale
8. RSI di Wilder, ADX e «fila» esattamente come `conta.py` (medie esponenziali di Wilder; giorno invariato: fila zero; RSI senza movimenti = 50; percentuale = quanti dei 100 rendimenti precedenti sono strettamente più bassi).
9. Parità di ConnorsRSI: ordine alfabetico del simbolo.

## Ordine, entrata, uscita
10. Limite = chiusura di t × 0,92 (B 0,96; C 0,90), in prezzi corretti (così un frazionamento o una cedola fra t e t+1 non finge un riempimento). Riempito solo se il minimo di t+1 è **strettamente sotto**; prezzo = il più basso fra limite e apertura. Senza barra a t+1: non riempito (contato).
11. Posti: 10; un titolo che esce all'asta di domani libera il posto già stasera (come il conteggio). Gli ordini non riempiti non si sostituiscono.
12. Quantità: azioni intere a prezzo grezzo, decise la sera: parte di ciascun ordine = il minore fra 10% del valore della sera e i contanti disponibili (contanti più incasso stimato delle uscite di domani, meno quanto già impegnato dagli ordini della sera), divisa per limite × 1,0005. Se non sta un'azione: nessun ordine (contato), il posto resta consumato per quella sera.
13. Uscita: ConnorsRSI sopra 70 a una chiusura dal giorno d'entrata in poi; vendita all'apertura della prima barra successiva. Se la serie finisce prima del 31/12/2024 con il titolo in mano (o non c'è una barra successiva): uscita all'ultima chiusura. Titoli aperti al 31/12/2024: valutati alla chiusura, senza vendita.
14. Nei giorni senza barra il titolo è valutato all'ultima chiusura.

## Spese: dove stanno (in `motore.py`)
| Voce di `stock/README.md` | Nel calcolo |
|---|---|
| commissione 0 | nessuna voce |
| scarto 0,05% sull'entrata (regole: per tutti i titoli) | `SCARTO`, sul prezzo d'acquisto |
| asta senza scarto, 0,0043 $ per azione | `ASTA`, sulle vendite in asta e sull'uscita forzata |
| tassa SEC 20,60 $ per milione venduto | `SEC` |
| tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `FINRA`, `FINRA_MAX` |
| dividendi | nei prezzi corretti `all` |
| interesse sui contanti | `ricerca/contanti.py`, sui contanti della sera prima |
| prestito, margine, debito, corti, adesioni volontarie | non si applicano: solo acquisti, senza debito |
| quote intere | punto 12, prezzo grezzo |

## Lettura
15. Serie dei rendimenti dal 4/1/2016 al 31/12/2024 (metà 2016 in contanti: «il 2016 conta com'è»). SPY: `Adj Close` di `SPY.csv`.
16. Le due probabilità: (a) `probabilita_di_battere_lo_spy` dell'esame; (b) l'esame sulla serie differenza (strategia meno SPY) con lo sconto per le 3 versioni. Più la probabilità con sconto della strategia (quella del giudizio). Tutte anche con i giorni efficaci mai sopra i giorni veri.
17. Segnale rimescolato (200 giri, seme 363): ogni sera lo stesso numero di ordini della versione A vera (al massimo i posti liberi di quel giro); per ciascun ordine vero un titolo preso a caso fra le serie «scaricate» dell'anno (almeno un giorno con ConnorsRSI sotto 10 nell'universo) che quel giorno hanno cik, prezzo grezzo sopra 5 $, media di 250.000 azioni, variabilità a 100 giorni nello stesso quinto (quinti calcolati fra quelle di quel giorno), diverso dai titoli tenuti e da quelli già ordinati quella sera. Stesso limite, stessa uscita, stesse spese.
18. Informazioni accanto (solo A, fuori dall'esame): riempimento solo se il minimo va sotto limite × 0,995; senza i titoli con media a 21 sedute sotto 1 milione di $ al giorno; uscite forzate con il 50% in meno.
19. Mesi in guadagno: mesi con almeno 10 sedute, guadagno composto del conto (interessi compresi).
