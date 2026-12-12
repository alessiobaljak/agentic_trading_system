# Prova 5: verifica delle regole (ambiguità e come le chiudo), scritta PRIMA del calcolo, 12 dicembre 2026

Non posso aprire la storia di git (blocco dell'area): ho controllato che `REGOLE.md` sia tracciato e senza modifiche (`git ls-files` e
`git status`), non la data del commit. Nessuna scelta è guidata da un risultato (non ho calcolato nulla). Sempre la scelta più prudente.

1. **Prezzi aggiustati, volume**: come in prova 3 (VERIFICA punti 1-2): i file sono già aggiustati («all»), apertura = Open del file; il volume
   è quello di Alpaca (non c'è il grezzo, non si riscarica). Giorni = barre del titolo (60 barre prima, 55 barre di distanza).
2. **Giorno di reazione, senza posti e senza soglia di prezzo**: stessa regola della prova 3 (volume ≥ 3 volte la mediana delle 60 barre prima,
   distanza ≥ 55 barre dall'ultimo accettato, esclusi terzi venerdì di marzo/giugno/settembre/dicembre, primo e ultimo giorno di borsa del mese
   di ingresso/uscita dall'universo come proxy dell'indice). Per prevedere si usano tutti i giorni accettati del titolo, anche quando il titolo
   non era nell'universo quel giorno (il volume lo conosciamo; usare meno dati sarebbe meno prudente solo per la quantità, non per lo sguardo
   avanti). Non serve la barra R−1 né il prezzo ≥ 5 a R (non c'è reazione di prezzo in questa prova).
3. **Giorno previsto**: D = R + 364 giorni di calendario, con R accettato di sicuro prima della settimana in esame (R+364 cade in W, quindi R è
   almeno 361 giorni prima del lunedì di W: noto). Si usa solo l'anno prima (ogni R, spostato una volta). Il primo anno (2016) non ha previsioni:
   la serie parte quando le settimane hanno almeno 10 titoli (non prima del 2017). Le settimane saltate (meno di 10) restano giorni a zero dopo
   la partenza, come in prova 3.
4. **Settimana W**: da lunedì a venerdì di calendario; se D cade in un giorno senza barra (festa) conta lo stesso come in W. Entrata all'apertura
   del primo giorno di borsa di W, uscita alla chiusura dell'ultimo (settimane con festa più corte, nessun cambio di regola).
5. **Titolo ammesso (settimana)**: nella lista mensile del mese del giorno di entrata; chiusura del giorno di borsa precedente l'entrata ≥ 5 $;
   almeno 60 barre di storia; apertura e chiusura del giorno di entrata positive. Il numero n per i pesi (1/n) è il numero degli ammessi; se n < 10
   la settimana si salta. Il peso è fisso 1/n sul capitale costante (come prova 3: serie sul capitale costante, nessuna ricomposizione).
6. **Variante 2 (3 giorni)**: i giorni sono giorni di borsa: i_D = primo giorno di borsa ≥ D (D festa → il giorno dopo); entrata all'apertura di
   i_D−1, uscita alla chiusura di i_D+1. Ogni giorno t i titoli tenuti sono quelli con la finestra che contiene t; peso 1/m_t (m_t = quanti sono
   quel giorno) così il valore azioni è 1; se m_t < 10 quel giorno non si tiene niente (le posizioni escono alla chiusura del giorno prima, ricompaiono
   all'apertura se il giorno dopo m ≥ 10). L'ammissione del titolo (punto 5) si guarda al giorno di entrata della sua finestra. I cambi di peso fra
   un giorno e l'altro pagano costo (alla chiusura, metà aliquota). Scelta di lettura: «tutte le finestre insieme, peso uguale ogni giorno».
7. **Variante 3**: R1 (giorno accettato che prevede W) è tenuto solo se esiste un altro giorno accettato R2 dello stesso titolo con
   R1 − R2 fra 361 e 367 giorni di calendario (364 ± 3). Se più R2, basta uno. Il resto come variante 1 (il controllo n ≥ 10 si fa dopo il filtro).
8. **Costo per fascia (100 più scambiate)**: classifica della mediana a 60 giorni del valore scambiato (volume × prezzo medio) al giorno di borsa
   precedente l'entrata, fra i membri del mese di entrata; l'aliquota resta quella dell'entrata per tutta la posizione. Aste: metà aliquota per ogni
   scambio (entrate all'apertura, uscite e ribilanciamenti alla chiusura): 0,01%/0,025% e SPY 0,01%.
9. **SPY**: corto per un valore uguale al valore azioni in portafoglio quel giorno (somma dei pesi): entra all'apertura con le azioni, esce alla
   chiusura con le azioni; nelle varianti 1 e 3 si chiude ogni venerdì e si riapre il lunedì (nessuna compensazione), nella 2 resta aperto se il
   giorno dopo si tiene ancora qualcosa. Se un titolo esce dalla borsa durante la settimana, si esce all'ultima chiusura disponibile del titolo
   (scritto), il peso non si ridistribuisce e lo SPY si riduce dello stesso valore (costo pagato).
10. **Tassa SEC**: sulle vendite: azioni vendute (uscite e riduzioni di peso) e SPY venduto (apertura del corto e aumenti). Prestito 3%: sul valore
    SPY corto tenuto la notte (dopo gli scambi alla chiusura del giorno), per i giorni di calendario fino alla seduta successiva, tolto al giorno
    in cui comincia la notte. Nelle varianti 1 e 3 il fine settimana non si tiene.
11. **Esame**: riuso `prova_001/esame.py` senza modifiche, stessi calcoli di prova 3 (beta e alfa con Newey e West a 20 ritardi; la probabilità con
    10 famiglie come numero non ufficiale, N=10 come in prova 3). Il confronto con lo SPY tenuto sugli stessi giorni della serie; le settimane saltate
    hanno rendimento 0 nella serie e SPY il suo rendimento in quei giorni (confronto prudente, come in prova 3). Anni positivi: media × 252 > 0 per
    ogni anno presente.
12. **Registro varianti**: `prova_005/varianti.csv` in sola aggiunta (colonne come prova 3).
13. **Sotto i 300 posizioni entrate**: si scrive, l'esame si calcola lo stesso.

Esito: nessuna ambiguità cambia l'esito in modo noto prima del calcolo; il punto 6 (finestra 3 giorni come unione con peso 1/m_t) è la lettura
più fedele a «valore azioni sempre 1»; una lettura alternativa (peso fisso per finestra) sarebbe una variante non prevista e non la provo.
