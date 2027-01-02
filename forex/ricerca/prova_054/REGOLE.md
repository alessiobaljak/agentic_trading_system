# Prova 054: il venerdì pomeriggio contro il movimento della settimana, tutte le 48 coppie

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Area forex.

## Perché dovrebbe funzionare
* Idea nostra. Dopo una settimana molto mossa, chi è dalla parte sbagliata deve chiudere prima del fine settimana (limiti di rischio, margini, paura del salto di domenica) **a qualunque prezzo**: il venerdì spinge il movimento oltre. Chi prende l'altro lato viene pagato quando la pressione finisce, alla riapertura.
* Rischio contrario, scritto prima: una notizia nel fine settimana continua il movimento.
* Nessuno studio che abbia la stessa regola. Parente (solo il nome): prova 20 (il salto del fine settimana). Domanda diversa: si entra **prima** del fine settimana, sul movimento di tutta la settimana, non sul salto di domenica.

## Dati (tutti già presenti)
Prezzi a un minuto: `dati.minuti(coppia, range(2015, 2025))`; il 2015 solo storia per la volatilità. `spese.py`, `banche_centrali.csv`, `dati.calendario()`. Nessun dato dopo il 31/12/2024.

## Universo
Gruppo deciso prima: **tutte le 48 coppie**. Accanto, senza decidere: le 28 (principali e incroci), le altre 20, ogni coppia da sola (1 volta il conto; `sharpe_versioni` = gli Sharpe delle 48).

## Segnale (ora di New York, con la sua ora legale)
* P_ven = ultimo prezzo di vendita noto prima delle **15:00 di venerdì** (non più vecchio di 30 minuti).
* P_prima = ultimo prezzo prima delle 16:00 del venerdì precedente (se manca: del giorno prima).
* sigma = deviazione standard delle variazioni logaritmiche giornaliere (prezzi delle 16:00) dei 60 giorni fino a giovedì (almeno 40), moltiplicata per radice di 5.
* z = ln(P_ven / P_prima) / sigma.
* Se z ≥ soglia si **vende** la coppia; se z ≤ −soglia si **compra**.

## Entrata e uscita
* Entrata a mercato al primo prezzo dalle 15:00 (per esempio apertura del minuto delle 15:01); se non c'è entro 5 minuti, niente operazione. Venerdì senza prezzi (feste): niente.
* Uscita A e B: **lunedì alle 9:00 di New York** (il primo giorno di `calendario()` dopo il venerdì). Uscita C: martedì alle 16:00 (o il secondo giorno di calendario dopo).
* Manca il prezzo di uscita: primo prezzo dopo; se nel frattempo passano le 17:00 si conta la notte.
* Niente protezioni né obiettivi.

## Quote
Ogni operazione min(0,25 ; 4 / n) volte il conto, n = operazioni aperte quel venerdì. Massimo totale 4. Conto 10.000 $.

## Spese (tutte accese)
Chi compra (all'entrata o per richiudere) paga prezzo × (1 + `differenza(coppia, istante, forti)`), chi vende riceve il prezzo; `scarto(coppia)` su ogni ordine; commissione già dentro; `forti` entro 5 minuti da banche centrali e orari fissi del README. `notte()` per il venerdì (una notte; giovedì tripla non tocca) e per le notti successive della versione C. Lira turca: anche il conto con 20 punti in più per chi vende lire. Dollari al cambio del giorno prima.

## Versioni (tre, fissata la A)
* **A (fissata)**: soglia 1, uscita lunedì alle 9:00.
* B: soglia 2, uscita lunedì alle 9:00.
* C: soglia 1, uscita martedì alle 16:00.

Le soglie e gli orari sono scelte nostre.

## Il conto a mente
* Contati 2016-2024 (solo casi): soglia 1, circa **740 operazioni l'anno** (in media 14 per venerdì, 90 volte su 100 fino a 25, massimo 39); soglia 2, circa 140. Giro medio (differenza e scarto) 4,6 punti base; notte circa 0,3.
* Volume circa 150 volte il conto l'anno. Nessuna fonte per il guadagno: ipotesi nostra 10 punti base lordi a operazione, cioè 150 × (10 − 4,9) = **+7% l'anno**; con 5 punti base il risultato è zero. Con la soglia 2: circa 140 × 0,25 × (20 − 5,1), ipotesi 20 lordi, = +5%.
* Come può chiudere in guadagno ogni anno: molte operazioni, ogni settimana, in tutti i climi di mercato; serve però che il ritorno medio superi circa 5 punti base.

## Esame (2016-2024)
`esame.esame` sulla A con le tre versioni: netto positivo, nessun anno in perdita, t robusto da 3, probabilità da 0,80. Accanto: mesi in guadagno su 100, guadagno medio per operazione prima e dopo le spese, guadagno di venerdì sera e del salto separati, perdita peggiore dentro il giorno, esposizione netta massima per valuta, conto con differenza doppia, giorni 7/10/2016, 3/1/2019, 5/8/2024, settimane saltate per prezzi mancanti (il 2023 il venerdì 15-16 manca spesso).

## 2025-2026 (solo se passa, dopo il revisore)
Stesso codice, versione A: netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Movimenti che continuano dopo il fine settimana; un salto di domenica contrario (rischio che non si può proteggere); differenza larga del venerdì sera; molte operazioni sulla stessa valuta (una sola scommessa).

## Controllo prima del calcolo
A mano: un acquisto, una vendita, una notte, un'operazione con venerdì nelle settimane fra i due cambi d'ora. Nei file salvati niente prezzi.
