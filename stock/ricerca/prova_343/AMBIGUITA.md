# Prova 343: letture scelte, chiuse prima di ogni rendimento
Scritte il 1° gennaio 2027 alle 13:57 UTC, mentre le barre si stavano ancora scaricando: nessun rendimento calcolato.

## Dati e giorni
1. **Feste federali**: calendario `USFederalHolidayCalendar` di pandas (giorno osservato; Juneteenth dal 2021; Columbus Day e Veterans Day compresi). Si salta la settimana con una festa fra lunedì e mercoledì; restano solo i mercoledì con borsa aperta. Le chiusure per ordine del presidente non sono in quel calendario: restano, perché le regole chiedono per toglierle anche la conferma del rinvio (non cercata: l'archivio dell'agenzia è vietato).
2. **Controllo del volume**: USO, 10:30-10:59 contro 10:00-10:29, sui giorni scelti; deve salire in almeno 8 su 10. Se no, mi fermo.
3. **XLE** è nell'elenco dei dati ma nessuna versione lo usa: non si scarica. Lo SPY (versione 3 e confronto) è il rendimento totale di Yahoo (`dati/SPY.csv`), con i dividendi.
4. **Giornate corte**: asta di chiusura di USO prima delle 15:00 = niente.
5. **Barra mancante**: servono la barra di USO delle 10:30 e delle 10:59 e la barra delle 15:30 del titolo comprato. Asta di chiusura mancante: si esce alla chiusura della barra delle 15:59 con scarto 0,05% (si contano i casi).
6. Prezzi non rettificati (tutto nello stesso giorno).

## Operazione e spese (dove sta ciascun costo: `prova.py`, funzione `operazione`)
7. Entrata all'apertura della barra delle 15:30, peggiorata dello 0,05%. Uscita all'asta di chiusura, senza scarto.
8. **Quote intere anche in acquisto** (l'asta di chiusura accetta solo quote intere): quante ne stanno nel 100% del conto del giorno prima.
9. 0,0043 $ per azione sul lato in asta (l'entrata è a mercato, non in asta); tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (al massimo 8,30 $) sulle vendite, ai valori di oggi per tutti gli anni.
10. **Prestito** (vendite allo scoperto, versione 2): 3% l'anno su 360 giorni, un giorno per operazione, sul valore vero (prudente: la posizione non passa la notte). Accanto: zero e cinque volte.
11. Commissioni zero. Dividendi: nessuno sui fondi sul petrolio. Debito: nessuno di notte. Adesioni volontarie: nessuna. Margine: si controlla che il conto non vada mai sotto zero. SPY: 0,02% solo sull'acquisto iniziale della versione 3; il confronto SPY senza spese (più severo per la strategia).
12. **Contanti**: i soldi fermi rendono ogni giorno il tasso dei buoni del Tesoro a 3 mesi (`contanti.py`); così il guadagno «oltre i contanti» dell'esame è il solo risultato delle operazioni. Alpaca di norma non paga questo interesse: accanto si riporta il conto senza.

## Versioni
13. **Versione 2, regola 201**: la vendita si salta se il minimo di USO del giorno fino alle 15:29 è sotto il 90% della chiusura prima, o se lo è stato il giorno prima. Oggi Alpaca segna USO **non vendibile allo scoperto** (controllato il 1° gennaio 2027): accanto si riporta la versione 2 con i soli acquisti.
14. **Versione 3**: si calcola come scritta, con la versione 1 al 100% del conto sopra lo SPY al 100%. Rendimento del giorno = SPY totale (sempre al 100%) + guadagno dell'operazione diviso il conto del giorno prima. Oggi Alpaca chiede su UCO e SCO un margine del 100%: insieme allo SPY al 100% quella misura non si potrebbe aprire. Accanto, solo come informazione, la versione 3 con UCO/SCO al 50% (totale 150%). La versione fissata (1) non è toccata.

## Lettura ed esame
15. Le due probabilità: `confronto_spy.probabilita_di_battere_lo_spy` della versione, e la probabilità con lo sconto per 3 versioni della serie differenza (versione meno SPY). L'esame usa la probabilità con lo sconto sulla serie della versione. Accanto, il tutto con i giorni efficaci mai sopra i giorni veri.
16. **Segnale rimescolato**: 100 giri, seme 343, i versi mescolati fra i giorni in cui la versione 1 opera.
17. **Informazione giovedì e venerdì**: i giovedì e venerdì di borsa delle stesse settimane dei mercoledì scelti, stessa regola della versione 1.
