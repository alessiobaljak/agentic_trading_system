# Prova 10: verifica delle regole (scritta PRIMA del calcolo, 12 dicembre 2026)

Scelte prudenti, riusando `prova_001/VERIFICA.md` e `prova_001/esame.py` (importato, non modificato). Nessuna cambia l'esito in modo
prevedibile; se un risultato dipendesse da una scelta lo scrivo nei risultati.

1. **I 12 fondi non nascono insieme** (IWM maggio 2000, QQQ marzo 1999). Scelta: l'universo è fisso a 12: la serie comincia dal primo
   venerdì in cui tutti i 12 hanno il rendimento a 5 giorni (circa giugno 2000). Prima: niente (non si usa un universo ridotto).
2. **Rendimento giornaliero della serie**: apertura-aggiustata di oggi contro quella del giorno di borsa dopo, per i giorni in cui si tiene la
   posizione (entrata all'apertura del primo giorno dopo il venerdì). Per ogni settimana il valore parte da 1 e le gambe vanno alla deriva
   (peso fisso all'entrata, nessun ribilanciamento dentro la settimana). La settimana dopo si riparte dai pesi bersaglio: un fondo che resta
   nello stesso lato non si scambia (nessun costo), anche se il peso è derivato.
3. **Ultima settimana**: l'ultima apertura utile è il 31 dicembre 2024; i giorni che servirebbero l'apertura del 2 gennaio 2025 non si fanno
   (periodo chiuso). La serie finisce all'ultimo giorno il cui giorno dopo è nel 2024.
4. **Costi nel giorno**: i costi di uno scambio all'apertura del giorno d si tolgono dal rendimento del giorno d (quello che comincia
   a quell'apertura). Costo per lato 0,01% (aste, come scritto) × variazione del peso; tassa SEC 0,00206% × valore venduto (uscita dei lunghi
   e entrata dei corti; non i riacquisti dei corti). Prestito: 3%/365 × 0,5 × giorni di calendario fra due aperture consecutive,
   tolto ogni giorno in cui si ha un corto (venerdì notte = 3 giorni, festività = i giorni veri). Un fondo che passa da lungo a corto paga
   uscita ed entrata.
5. **Parità e «ultimo giorno della settimana»**: ultimo giorno di borsa della settimana di calendario (lunedì-venerdì) presente nei dati;
   settimane corte contano. Il rendimento a 5 giorni è sui giorni di borsa del fondo stesso. Parità: ordine alfabetico del simbolo.
6. **Variante 2**: filtro = deviazione standard (ddof=1) dei rendimenti giornalieri chiusura-chiusura aggiustati di SPY sugli ultimi 20
   giorni fino al venerdì, contro la mediana dei 252 valori della stessa misura dei 252 giorni di borsa prima (venerdì escluso).
   Sopra (strettamente) = si fa; altrimenti contanti a zero (si esce all'apertura con i costi di uscita; niente prestito). La serie
   parte dal primo venerdì in cui il filtro si può calcolare E tutti i 12 fondi hanno dati (la più tarda delle due).
7. **Alpaca**: provo `barre_alpaca(..., "1Day", adjustment="all")` dal 2016 al 2024 per i 12 fondi e SPY; stesso codice. Se le chiavi
   non funzionano o i dati hanno buchi, scrivo che non si è potuto e non cambio il verdetto (che è su Yahoo). Il confronto è informativo.
8. **Esame**: come `prova_001/esame.py` (famiglie = 1, 252 giorni, ritardi 20/65, anni solari tutti positivi sulla media×252 comprese le
   parti d'anno). Sharpe senza tasso senza rischio, anche per SPY. SPY tenuto = apertura-apertura sugli stessi giorni della serie
   (stessa convenzione). Per passare il confronto servono Sharpe più alto, probabilità di battere lo SPY almeno 0,80 e beta fra −0,3 e +0,3
   (regressione giornaliera con SPY apertura-apertura); l'alfa ha il suo t semplice e robusto (ritardi 20, calcolo a mano).
   Il flag finale è la somma di tutto (anche più severo di `esame.py`, che guarda solo lo Sharpe).
9. **Probabilità contando le 10 famiglie** (solo accanto): soglia di confronto = Sharpe atteso massimo di 10 prove nulle con varianza
   1/(giorni efficaci−1) (formula di Bailey e López de Prado). Non è nel verdetto.
10. **«Ultimi 5 anni»** = giorni dal 1° gennaio 2020, riesame sulla stessa serie.
11. **Registro**: `varianti.csv` in questa cartella (le regole della prova lo chiedono qui, non in research/trials).
