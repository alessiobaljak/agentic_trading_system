# Prova 202 — OS: il rendimento fatto nelle ore piene resta, quello fatto nel fine settimana ritorna (a settimana come F5)

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (notte), **scritte prima di ogni calcolo**; la sessione principale le numera e le committa. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Llorente, Michaely, Saar e Wang, «Dynamic Volume-Return Relation of Individual Stocks», Review of Financial Studies 15(4), 2002 (le variazioni di prezzo con poco scambio ritornano, quelle con molto scambio continuano);
  Lou, Polk e Skouras, «A Tug of War: Overnight versus Intraday Expected Returns», Journal of Financial Economics 134, 2019 (il rendimento si divide in ore diverse con partecipanti diversi e ognuna ha una sua persistenza);
  Heston, Korajczyk e Sadka, «Intraday Patterns in the Cross-Section of Stock Returns», Journal of Finance 65, 2010 (il rendimento di una fascia oraria si ripete nella stessa fascia). Numeri non verificati sui testi.
* **Ragionamento (chi perde dall'altra parte)**: nelle ore delle borse americane (feriali, 13:00-21:00 UTC) negoziano i fondi con le informazioni e la profondità del mercato è alta: lì il prezzo si sposta per un motivo. Nel fine settimana il libro è sottile
  e a muovere il prezzo sono pochi ordini a mercato: chi li ha mossi paga, e il prezzo ritorna. Chi compra una moneta salita solo nel fine settimana paga una spinta che non è informazione.
* **Cosa è già stato provato (controllato)**: `--cerca sessione`, `weekend`, `fine settimana`, `ore`: le idee di sessione del programma 5 (J-007, J-008) erano eventi su Bitcoin e sono bruciate; 192 (IV) condiziona la settimana al volume del giorno, non all'orario; 130 e 191 sono Bitcoin tenuto in alcune ore;
  idea 25 è il giorno della settimana (vedi la 203). Nessuna divide il rendimento delle monete per fascia oraria e lo mette in classifica.
* **Stima onesta (1.000 USDT l'anno)**: se riesce +20 punti l'anno (+200 USDT); probabilità **0,03** (due segnali sorella; il momento a 4 settimane fra monete è già coperto da M1-M8 e dalle prove sul momento e sull'inversione, qui conta solo la parte nuova per fascia); **atteso circa 6 USDT**,
  spese come F5 (6-7 punti l'anno, prova 192).

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
Sviluppo: dal primo lunedì con 28 giorni di ore valide (circa febbraio 2021) ai lunedì con settimana finita entro il 31 dicembre 2024. Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`): nessun uso. Per passare lì: netto positivo e Sharpe almeno la metà, stesso codice.

## Dati (già nel repository)
Candele a 1 ora `vault.ore_sviluppo(simbolo)` per le monete dell'universo; pannello `vault.pannello_sviluppo()` per l'universo di 100 monete del lunedì (`ps["U"]`), volatilità a 30 giorni `sigma_30`, motore e pesi della 189 (`centottantanovesima.contesto`, `pesi`, `quota_comune`).

## Il segnale (fissato)
Ogni lunedì 00:00 UTC, con le sole ore fino alla domenica prima (ultime 28 giorni = 672 ore); rendimento orario = log(chiusura / chiusura dell'ora prima); una moneta entra se ha almeno il 90% delle ore della fascia, altrimenti resta fuori.
* **A — ore piene**: somma dei rendimenti orari delle ore dal lunedì al venerdì, 13:00-21:00 UTC (orario fisso tutto l'anno, senza ora legale; si scrive). **Long il 20% più alto, short il 20% più basso** (il segno viene dagli studi: la parte informata continua).
* **B — ore sottili**: somma dei rendimenti orari di tutte le ore del sabato e della domenica (UTC) delle 4 ultime settimane. **Short il 20% più alto, long il 20% più basso** (il segno viene dagli studi: la parte non informata ritorna).
Entrata nel 20%, uscita oltre il 40% e pesi **come F5** (inverso della volatilità a 30 giorni, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero, costi confermati). Il segno opposto non si prova e, se esce molto negativo, non si ribalta (sarebbe una prova nuova).

## Le 2 varianti (fisse)
A e B come sopra. Non si provano altre fasce (Asia 00-08, Europa 08-16 e simili), altre finestre (14, 56 giorni), il segno opposto.

## Cancello 0 (descrittivo, senza guardare i rendimenti dei lunedì)
1. Monete per lunedì con il segnale (almeno 40 su 100, altrimenti si scrive e la settimana salta).
2. **Contro F5 e G1 (lezione delle prove 189-197)**: quota di monete **sullo stesso lato** (a caso circa 25%) e correlazione per rango del segnale con quello di F5, sui lunedì; **si ferma** se la quota sullo stesso lato è sopra 40% o il rango sopra +0,5 in valore assoluto;
   se il rango è sotto −0,3 si scrive che è il contrario di F5.
3. **Contro il momento semplice**: correlazione per rango del segnale con il rendimento a 28 giorni totale (somma di tutte le ore). **Si ferma** sopra 0,8 in valore assoluto (sarebbe il momento semplice con un altro nome; le ore piene sono circa un terzo delle ore, quindi A dovrebbe stare intorno a 0,5-0,6).

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette di A e B. Il 2021 conta solo dal 1° febbraio (si dice).
In più: correlazione con F5 e G1 sugli stessi lunedì, Sharpe dopo F5, beta verso il Bitcoin, spese e funding l'anno, il conto senza la settimana migliore e senza il 2021.
**Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 e regge senza la settimana migliore.

## Conto delle prove
Famiglia nuova («rendimento per fascia oraria»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentoduesima.py`, `RISULTATI_DUECENTODUESIMA.md`, `risultati_duecentoduesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`202: OS: il rendimento per fascia oraria fra le monete, a settimana come F5 (Llorente e altri 2002; Lou-Polk-Skouras 2019; Heston-Korajczyk-Sadka 2010): A ore piene (feriali 13-21 UTC) long l'alto, B fine settimana short l'alto; 28 giorni, quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
