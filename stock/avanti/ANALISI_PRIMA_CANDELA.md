# Perché la prima candela perde sul demo — analisi del 4 dicembre 2026

Solo lettura dei file del repository: il diario (`diario.csv`), i file dei giorni (`giorni/<giorno>.json`, il capitale della
strategia), le regole (`REGOLE.md`), il resoconto (`resoconto.md`), la prova 23 (`stock/prove/P023_risultati.md` e la serie
`stock/prove/serie/P023_prima_candela_15m.csv`, rendimenti del conto con i costi stimati) e la misura 79 (`stock/prove/M079_risultati.md`).
Nessun prezzo: solo dollari guadagnati o persi, punti base (pb), percentuali e conteggi. Nessuna modifica alle regole né al programma.

> **Correzioni del revisore indipendente (4 dicembre 2026, rifatti i conti da zero: i numeri principali tornano).** Dove questo
> rapporto e il revisore non coincidono, vale il revisore:
> * **La sfortuna è solo una parte.** La prova 23 (la stessa regola sul passato, con i costi) **perde in media** (Sharpe −0,43,
>   bocciata): in 16 giorni ci si aspettava già −0,29%. La sfortuna è solo l'eccesso, circa −1,7 punti; il demo ha fatto peggio di circa
>   l'80% dei tratti di 16 giorni del passato. L'intervallo onesto della quota di tratti andati così o peggio è **17-34%** (il 26,2% «al
>   lordo della commissione» non vale: la serie della prova 23 la commissione la toglie già; il 36,4% «a parità di oscillazione»
>   moltiplicava anche la media).
> * **Il segnale non ha perso «in un mese in discesa».** Il 25 novembre da solo fa −2'653 $ ai prezzi della regola; negli altri 15
>   giorni il segnale è stato **positivo** (+2'116 $). Il legame con la discesa del mercato non è misurato.
> * **I costi veri sono simili a quelli supposti, non più bassi**: circa 5-6 punti base a operazione contro 6,1 della prova 23
>   (l'errore per giorno è ±2,6), più la chiusura delle 15:55 che non si misura. Uno stop di MSFT del 12/11 eseguito 89,5 punti base
>   sopra lo stop falsava la media degli stop: senza di lui gli altri 73 escono in media 3 punti base oltre lo stop.
> * Il conto del 9 novembre (ritardo) suppone che nessuno stop sia stato toccato fra le 9:45 e le 9:57: è un'ipotesi, non una misura.
> * L'idea dell'ordine limite per le vendite rischia di perdere proprio le vendite vincenti (restano senza esecuzione quando il prezzo
>   scende subito).
>
> **Cosa vuol dire:** la misura in avanti aveva una domanda precisa (`REGOLE.md`: «con gli ordini veri quanto costa davvero, e il
> vantaggio resta?»). Sui costi la risposta è arrivata: **costano quanto supposto**, quindi la regola resta quella che sul passato,
> con i costi, perde. Per vedere il vantaggio con un t di 3 servirebbero circa 2'400 giorni di borsa.

## Conclusione in tre frasi

1. **Da dove viene la perdita.** In 16 giorni la prima candela ha perso 1'956,76 dollari dopo la commissione stimata (−1,95% del
   capitale): un quarto dal segnale, che in un mese in discesa ha perso anche ai prezzi della regola (−537 dollari, quasi tutto il 25
   novembre: dieci vendite tutte allo stop, −2'873 dollari), e tre quarti dai costi: il ritardo del 9 novembre (−740 dollari),
   l'ingresso e l'uscita degli altri giorni (−359) e la commissione stimata (−320).
2. **È dentro il normale del passato.** Nella prova 23 (2016-2024, con i costi) il 20,5% dei tratti di 16 giorni di borsa è andato
   male come il demo o peggio (il 36% a parità di oscillazione), e i costi misurati nei giorni puntuali (circa 4,6 pb a operazione, più
   la chiusura delle 15:55 che non si può misurare) non sono più alti di quelli supposti sul passato (circa 6,3 pb).
3. **Cosa si potrebbe provare (solo idee, nessuna modifica).** Rifare a tavolino la prova 23 con i costi misurati; vedere sul passato
   se saltare o dimezzare i giorni con 8 o più segnali dalla stessa parte cambia il risultato, e se un ordine limite al riferimento
   aiuta le vendite (pagano +7,1 pb); ognuna è una prova nuova con le regole scritte prima, e sul demo una modifica è una misura nuova
   con un nome nuovo (`REGOLE.md`); il demo misura i costi, non il vantaggio (per vederlo con un t di 3 servirebbero circa 2'400
   giorni di borsa).

## 1. I dati

* **Giorni nel giudizio: 16** (dal 2026-11-09 al 2026-12-03), **160 operazioni** chiuse; l'11 novembre è fuori regola (10 righe,
  −94,49 dollari: nel diario, fuori dal giudizio, come nel resoconto). Nessun ordine «già oltre lo stop» nei giorni del giudizio.
* **Totale: −1'636,76 dollari** prima delle commissioni; commissione stimata di Interactive Brokers 320,00; **netto −1'956,76**.
* Rendimento composto sul capitale del giorno (`valore_conto` dei file dei giorni): **−1,64% lordo, −1,95% netto**. Media giornaliera
  netta −0,118%, deviazione 1,091%, **t −0,43** (un giorno è un'osservazione); giorni in guadagno 8 su 16.
* È il resoconto del 30 novembre (13 giorni, −2'281,26 dollari) più il 1°-3 dicembre (+644,50); sui suoi 120 ingressi puntuali
  questa analisi ritrova il suo costo d'ingresso (+3,1 pb di media, +3,3 di mediana, +357,31 dollari).

## 2. Da dove viene la perdita: la scomposizione in dollari

Per ogni operazione: il **segnale ai prezzi della regola** è il guadagno dal riferimento (la chiusura della candela delle 9:44, il prezzo
della decisione) all'uscita della regola (il prezzo dello stop, il prezzo dell'obiettivo o, per la chiusura delle 15:55, il prezzo
eseguito); il **costo d'ingresso** è la differenza fra prezzo eseguito e riferimento, a sfavore; il **costo d'uscita** è la differenza
fra prezzo dello stop (o dell'obiettivo) e prezzo eseguito.

| Parte | Dollari | A operazione (pb del valore investito) |
|---|---|---|
| Segnale ai prezzi della regola | −537,17 | −3,5 |
| Costo d'ingresso, 9 novembre (ingresso alle 9:57, 12 minuti dopo la regola) | −740,49 | — |
| Costo d'ingresso, gli altri 15 giorni (150 ingressi) | −239,85 | −1,7 |
| Uscita allo stop oltre il prezzo dello stop (74 stop) | −121,07 | −0,8 |
| Uscita all'obiettivo (1) | +1,80 | — |
| **Guadagno del diario** | **−1'636,76** (la somma delle parti dà −1'636,78: arrotondamenti) | −11,0 |
| Commissione stimata di Interactive Brokers | −320,00 | −2,1 |
| **Netto** | **−1'956,76** | −13,1 |

Il valore medio di un posto è circa 9'543 dollari (un decimo del capitale × 0,98). Il ritardo del 9 novembre vale da solo il 45% della
perdita prima delle commissioni: quel giorno il prezzo si era già mosso nella direzione del segnale (costo medio +77,4 pb).

## 3. Le uscite, i lati, i titoli

Rischio = |riferimento − stop| per azione; «in R» = guadagno / (quantità × rischio). Fonte: `diario.csv`, calcolo di questa analisi.

| Uscita | Operazioni | Guadagno $ | Medio $ | Medio pb | Medio in R | Vincenti |
|---|---|---|---|---|---|---|
| stop | 74 (46%) | −12'329,40 | −166,61 | −174,4 | −1,05 | 1% |
| obiettivo | 1 | +131,58 | +131,58 | +134,9 | +8,50 | 100% |
| chiusura delle 15:55 | 85 | +10'561,06 | +124,25 | +129,6 | +0,83 | 78% |
| **tutte** | **160** | **−1'636,76** | **−10,23** | **−11,0** | **+0,01** | **42% (68)** |

* **In multipli del rischio le operazioni sono in pari**: media +0,01 R (−0,04 senza l'unico obiettivo), mediana −0,33 R. Lo stop
  costa in media 1,05 R (lo 0,05 in più è il costo d'ingresso e d'uscita). L'obiettivo a 10 volte il rischio è arrivato una volta su
  160 (MSFT venduta il 10 novembre, con uno stop largo solo 16 pb; è uno dei 3 casi in cui IEX ha dato la direzione opposta a tutte le
  borse, `M079_risultati.md`). La chiusura migliore è arrivata a +4,80 R. Lo stop è largo in mediana 171 pb (media 201).
* **Lo stop arriva presto**: 15 stop entro 15 minuti dall'ingresso, **30 entro la prima mezz'ora** (41% degli stop, 19% di tutte le
  operazioni, −4'951,38 dollari), 48 entro un'ora; mediana 40 minuti; 16 dopo le 12:00 di New York.
* **Per lato**: comprati 74, −1'771,06 dollari (vincenti 43%, stop 38); venduti 86, +134,30 (vincenti 42%, stop 36). Senza il 25
  novembre le vendite fanno +3'006,91.
* **Per titolo** (operazioni, dollari): INTC 13, −1'184,69; META 16, −737,25; MU 16, −496,33; AMZN 16, −296,33; MSFT 16, −107,74;
  AAPL 16, +0,12; TSLA 16, +18,21; SNDK 16, +27,33; GOOGL 3, +167,65; AMD 16, +259,03; NVDA 16, +713,24. Nessun titolo da solo spiega
  la perdita; INTC (solo novembre) e GOOGL (solo dicembre) si scambiano con l'elenco del mese.

Per giorno (comprati / venduti, stop, guadagno in dollari prima della commissione stimata, che toglie 20 dollari al giorno):

| Giorno | C / V | Stop | Guadagno $ | Giorno | C / V | Stop | Guadagno $ |
|---|---|---|---|---|---|---|---|
| 2026-11-09 | 9 / 1 | 2 | +659,93 | 2026-11-20 | 3 / 7 | 6 | +2'049,95 |
| 2026-11-10 | 7 / 3 | 3 | −121,71 | 2026-11-23 | 1 / 9 | 5 | −251,44 |
| 2026-11-12 | 9 / 1 | 5 | +324,86 | 2026-11-24 | 5 / 5 | 2 | +738,22 |
| 2026-11-13 | 3 / 7 | 2 | +274,97 | 2026-11-25 | 0 / 10 | 10 | −2'872,61 |
| 2026-11-16 | 5 / 5 | 4 | −900,94 | 2026-11-30 | 5 / 5 | 5 | −367,73 |
| 2026-11-17 | 3 / 7 | 4 | +164,64 | 2026-12-01 | 6 / 4 | 4 | +660,51 |
| 2026-11-18 | 2 / 8 | 3 | −789,44 | 2026-12-02 | 3 / 7 | 7 | −639,23 |
| 2026-11-19 | 8 / 2 | 8 | −1'189,96 | 2026-12-03 | 5 / 5 | 4 | +623,22 |

**Un giorno pesa più di tutto il resto**: il 25 novembre dieci vendite su dieci sono uscite allo stop (5 entro 15 minuti, le altre
dopo 2,5-3 ore), −2'872,61 dollari; senza quel giorno il totale prima delle commissioni sarebbe +1'235,85. Le 10 operazioni di un
giorno sono quasi una scommessa sola sulla direzione del mercato: i 6 giorni con 8 o più segnali dalla stessa parte hanno fatto
−4'118 dollari (fra questi però il 9 e il 12 novembre, 9 comprati su 10, hanno guadagnato), gli altri 10 giorni +2'482. Con 16 giorni
è solo un indizio. Lo SPY nei 13 giorni del resoconto ha fatto −5,29% dall'apertura alla chiusura (`resoconto.md`): un mercato in discesa.

## 4. Il costo vero dell'ingresso

Costo = segno del lato × (prezzo eseguito / riferimento − 1), in pb; positivo = a sfavore. Fonte: `diario.csv`.

* **Tutti i 160 ingressi**: media **+6,4 pb**, mediana +2,9, **+980,34 dollari**; a sfavore 93 su 160.
* **I 150 ingressi puntuali** (entro le 9:50, tutti i giorni tranne il 9 novembre): media **+1,7 pb** (errore standard ±1,6), mediana +2,2,
  **+239,85 dollari**. Il 9 novembre (ingresso alle 9:57): media +77,4 pb, +740,49 dollari.
* **Per lato** (puntuali): acquisti **−5,5 pb** (±2,5, cioè pagati meno del riferimento), vendite **+7,1 pb** (±1,9). Nei secondi
  fra la candela e l'ordine il prezzo in media ha continuato a scendere: aiuta chi compra, pesa su chi vende. Le operazioni dello
  stesso giorno sono legate, quindi gli errori qui sono più piccoli del vero: è un'indicazione, non una misura sicura.
* **Il costo a operazione, misurato** (giorni puntuali): ingresso 1,7 pb + uscita allo stop 0,8 pb (+1,7 pb a stop, media) +
  commissione stimata 2,1 pb ≈ **4,6 pb**, più la chiusura a mercato delle 15:55, che non ha un prezzo di riferimento e non si misura.
  **Supposto dalla prova 23**: circa **6,3 pb** a operazione (stima ricavata dai suoi numeri: +132,6% senza costi e −35,8% con i costi
  in 2'182 giorni, 21'015 posti-giorno con un'operazione). I costi misurati non sono più alti di quelli supposti; il demo di Alpaca però
  esegue al prezzo migliore esposto senza code (`REGOLE.md`), quindi è un po' più comodo del vero.
* **La borsa IEX non è la causa** (misura 79, 14 giorni, 140 titoli-giorno, senza costi): piano con IEX −8,15 pb a operazione, con
  tutte le borse −13,00 pb; IEX cambia la direzione in 3 casi su 140. Il segnale ha perso con tutte e due le fonti.

## 5. Il confronto con il passato (prova 23, prima candela a 15 minuti)

**Per operazione** (`P023_risultati.md`): la prova 23 dà −0,019% a posto nei giorni con operazioni, con i costi (t −2,0, 21'015);
il demo **−13,1 pb** netti. Prima dei costi il passato dà circa **+4,3 pb** a operazione (stima ricavata come sopra); il segnale del
demo ai prezzi della regola **−3,5 pb**. Sui giorni lo scarto del segnale del demo dalla media del passato senza costi è z −0,25: con
16 giorni non si distingue. **La quota di stop e la parte vincente a operazione** il file della prova 23 non le ha (e i calcoli per
titolo non sono su questa macchina). Il solo riferimento nel repository è la prova 17 sugli indici (`P017_risultati.md`, 15 minuti):
stop 70% sullo SPY (1'569 su 2'233), 64% sul QQQ (1'437 su 2'230), contro il 46% del demo sulle azioni. **Giorni in guadagno**
(dalla serie): 42% nella prova 23 (57% in perdita, gli altri a zero), 50% nel demo (8 su 16).

**I tratti di 16 giorni consecutivi** (serie della prova 23, dal 2016-05-02 al 2024-12-31, 2'182 giorni, con i costi; rendimento
composto di ogni finestra mobile, 2'167 finestre):

| | Valore |
|---|---|
| Mediana dei tratti | −0,57% |
| 5° percentile / 1° percentile | −3,76% / −7,15% |
| Peggiore / migliore | −17,66% / +16,22% |
| Demo netto (−1,95%): tratti andati così male o peggio | **20,5%** |
| Demo lordo, senza la commissione (−1,64%) | 26,2% |
| A parità di oscillazione (la serie portata alla deviazione giornaliera del demo, 1,091% contro 0,669%: 1,63 volte) | 36,4% |
| Solo tratti che non si sovrappongono (136) | 24,3% |
| Il 9 novembre con il costo d'ingresso medio dei giorni puntuali (stima: −1,25%) | 34,7% |

Scarto della media giornaliera netta del demo da quella della prova 23 con i costi: z −0,60. **Lettura: è sfortuna normale, non un
segnale.** Un tratto così capita in un quinto o in un terzo dei casi; anche il passato, con i costi, ha la mediana dei tratti sotto zero.
Il demo conferma quello che la prova 23 diceva già (Sharpe con i costi −0,43, bocciata): con questi costi la regola non guadagna.

**Quanto servirebbe per vedere il vantaggio.** Con il vantaggio prima dei costi del passato (+0,041% al giorno) un t di 3 chiede circa
**2'400 giorni di borsa** con l'oscillazione della prova 23 e circa 6'400 con quella del demo: il demo non lo vedrà in tempi utili. La
risposta che può dare in poche settimane è sui costi, ed è già arrivata (sezione 4).

## Come si rifà

Script fuori dal repository. Righe del diario con `giorno` ≠ 2026-11-11 e `uscita` in stop / obiettivo / chiusura; segno +1 `buy`,
−1 `sell`; puntuale = `ora_ingresso` entro le 9:50 di New York; rendimento netto del giorno = (Σ `guadagno` − Σ `commissione_ib`) /
`valore_conto` del file del giorno; finestre = prodotto di (1 + rendimento) su 16 righe consecutive della serie della prova 23.
