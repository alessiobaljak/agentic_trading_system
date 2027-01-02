# Prova 69: letture delle regole chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 10:42 UTC, dopo aver letto regole, `forex/README.md` e strumenti comuni. Nessun rendimento calcolato a quest'ora.
Regole salvate in git (commit corrente 427a22bf).

## Letture
1. **Giorni**: si scambia ogni giorno da lunedì a venerdì del 2016-2024 se ci sono i prezzi. Un'operazione del 25 dicembre o del 1° gennaio si somma al giorno di calendario dopo (README).
2. **Graduatoria**: tassi di `spese.tassi()` alla data del giorno (valore del giorno prima). Una sola graduatoria dal tasso più alto, a parità ordine alfabetico della sigla; nella C le tre ultime sono le ultime tre di quella stessa graduatoria.
3. **Quote**: la composizione si fissa alle 00:00. Se manca il prezzo di una coppia, quella resta fuori e le altre non cambiano quota. B: ogni valuta pesa il minore fra 1 e 3 diviso il numero delle valute sopra il dollaro.
4. **Entrata**: apertura del primo minuto che comincia fra le 8:00 e le 8:05 di New York compresi. **Uscita**: apertura del primo minuto che comincia dalle 15:55 in poi, senza limite. "Uscita slittata" = dopo le 16:00.
5. **Notte**: una per ogni ora 17:00 di New York di un giorno lun-ven passata con la posizione aperta (`spese.notte`, data di quel giorno). In quel caso la posizione si valuta anche alle 17:00 (ultimo prezzo prima) e il resto va nel giorno dopo.
6. **Notizie forti** (spesa per 3): entro 5 minuti, prima o dopo, dalle ore fisse del README (8:30, 10:00, 14:00 di New York; 7:00 dal 2020 o 9:30 prima e 12:00 di Londra; 13:45 fino a giugno 2022 o 14:15 di Francoforte) e dalle riunioni di `banche_centrali.csv`. Nelle settimane in cui l'ora legale di Londra e New York non coincide, le 8:00 di New York sono le 12:00 di Londra e l'entrata paga per 3.
7. **Cambio in dollari**: ultimo prezzo a un minuto della coppia col dollaro noto all'istante dell'entrata e dell'uscita (solo per gli incroci della lettura sulle 48 coppie).
8. **Controllo 1**: coppie-giorno del gruppo della A su tutti i giorni lun-ven (feste comprese, lettura più severa); saltata = manca l'entrata, oppure non c'è un prezzo d'uscita prima delle 17:00 dello stesso giorno. Si riportano le due parti.
9. **Controllo 2**: media su tutti i giorni 2016-2024 con un prezzo alle 8:00 di `spese.differenza` (senza il per 3) più due scarti.
10. **Lettura sulle 48 coppie**: 1 volta il conto, comprata se il tasso della prima valuta è più alto, venduta se più basso, ferma se uguale. La probabilità conta gli Sharpe di tutte le 48 coppie più le 3 versioni (51). `serie_coppie_A.csv.gz` e `per_coppia.csv` sono questa lettura.
11. **Differenza doppia**: si raddoppia tutto il valore dato da `spese.differenza` (commissione compresa), lo scarto no.
12. **15 gennaio 2015**: `tassi.csv` comincia il 28 dicembre 2015, il giorno non si calcola (servirebbero tassi del futuro).
13. **Perdita peggiore dentro il giorno**: somma delle posizioni aperte, alla chiusura di ogni minuto fra le 8:00 e le 16:59 di New York, al netto delle spese di entrata e dello scarto d'uscita.
14. **Prima e dopo le spese**: "prima" = movimento del prezzo di vendita fra entrata e uscita, senza differenza, scarto e notte; "dopo" = netto. Medie per posizione, in punti base del valore della posizione.

## Dove sta ogni spesa del README
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora; lira mese per mese; 16:55-17:00 più larga | `spese.differenza` all'istante in cui si compra (entrata se comprata, uscita se venduta) |
| Commissione 0,007% a giro, mai triplicata | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto` su entrata e uscita |
| Notizie forti: differenza di mercato e scarto per 3 | `forti` di `spese.differenza` e scarto per 3, lettura 6 |
| Interessi della notte con margine, notte tripla, giovedì per USDCAD e USDTRY | `spese.notte`, solo se l'uscita passa le 17:00 |
| Lira turca venduta: 20 punti in più | si conta quante volte è venduta e passa la notte; se mai, conto a parte |
| Ordini a limite e a stop, protezioni | non ce ne sono |
| Guadagno in dollari | `dati.guadagno` col cambio dell'uscita (lettura 7) |
