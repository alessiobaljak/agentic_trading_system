# Prova 332: richiamo dei titoli prestati prima dello stacco. FERMATA al primo controllo dei dati

## Riepilogo
Nessun rendimento calcolato. Esame intero: **non eseguito** (né «passa» né «no»). Il primo controllo scritto nelle regole non passa.

| Controllo | Soglia | Trovato | Esito |
|---|---|---|---|
| File delle mancate consegne 2016-2024 | nessun anno mancante | 214 file su 214 usabili entro il 2024, più 2 di dicembre 2015 | passa |
| Cedole con data di registrazione | nessun anno intero mancante | 2016-2018 manca su 75.388 righe su 75.398; 2019 sul 92%; 2020 sul 7%; dal 2021 c'è sempre | **non passa** |
| Casi che passano il filtro | almeno 100 l'anno | 2016: 83 | **non passa** |

## La prova come è scritta
`REGOLE.md`: si comprano alla chiusura di X-5 e si vendono alla chiusura di X-1 i titoli con cedola nel 10% con più mancate consegne, coperti con IWM. Tre versioni.

## Implementazione
`dati.py` (scarichi), `casi.py` (universo, legame con le mancate consegne, conto dei casi), `conteggio_casi.csv`. Il conto, l'esame e il rimescolato non sono scritti. Nessun salvataggio in git da parte mia. Dati in `../dati/p332/` (140 MB).

## Versioni provate
Nessuna eseguita. Le tre sono in `varianti.csv` come «non eseguita».

## Casi per anno (contati con due ripieghi non scritti nelle regole)
Ripieghi: data di stacco al posto della data di pagamento; società di credito tolte con il solo elenco del 2024.

| Anno | Universo al giorno | Cedole in universo | Con 3 cedole | Casi V1 | Casi V3 |
|---|---|---|---|---|---|
| 2016 | 2.207 | 4.382 | 1.155 | **83** | 172 |
| 2017 | 2.253 | 4.566 | 4.364 | 265 | 612 |
| 2018 | 2.311 | 4.621 | 4.393 | 305 | 689 |
| 2019 | 2.250 | 4.582 | 4.365 | 269 | 664 |
| 2020 | 2.316 | 3.969 | 3.812 | 168 | 459 |
| 2021 | 2.646 | 4.142 | 3.804 | 159 | 412 |
| 2022 | 2.470 | 4.291 | 4.038 | 206 | 507 |
| 2023 | 2.379 | 4.327 | 4.138 | 274 | 636 |
| 2024 | 2.342 | 4.369 | 4.232 | 276 | 640 |

I casi della versione fissata sono 160-300 l'anno, non i 500-700 stimati nelle regole. Con 10 posti tenuti 4 sedute ci stanno circa 600 operazioni l'anno: i posti sarebbero spesso vuoti.

## Risultati per versione e per anno, sensibilità
Non calcolati.

## Anomalie e possibili errori
* **Alto**: le cedole di Alpaca del 2016-2019 non hanno data di registrazione, data di pagamento né codice del titolo.
* **Alto**: le cedole di Alpaca cominciano il 4 gennaio 2016: nel 2016 la regola delle 3 cedole in 400 giorni non si può applicare.
* **Medio**: l'elenco SEC delle società di credito risponde solo per il 2024.
* Le società uscite dalla borsa ci sono nelle cedole (viste FRC, MXIM, STI, BBT); la copertura completa non è misurata.

## Proposte (non eseguite), da decidere e scrivere prima di un rendimento
1. La data di registrazione non entra in nessun conto (X è lo stacco): togliere il controllo su di essa e chiederlo sulla data di stacco, presente tutti gli anni.
2. «3 cedole nei 400 giorni» sulla data di stacco al posto del pagamento.
3. Per il 2016, una di queste, in ordine di mia preferenza: (a) cedole del 2015 dai bilanci depositati alla SEC (comprende le società uscite; lavoro in più); (b) 2016 usato solo per formare la storia, valutazione 2017-2024 (cambia l'esame scritto: lo decide la sessione); (c) cedole 2015 da Yahoo (mancano quasi tutte le società uscite: sconsigliata).

## Domande aperte
1. Si accetta la sostituzione della data di registrazione e di pagamento con la data di stacco?
2. Come si tratta il 2016: (a), (b) o (c)? Con (b) va detto anche come conta il 2016 nella regola «nessun anno in perdita».
3. V2 compra a X-10: X non è garantito noto a quel giorno. Si esegue comunque?

## Non verificato
Nessun rendimento, nessun prezzo d'asta scaricato. Il conto dei casi non è definitivo: ripieghi detti sopra, «Partners» senza sigla non controllate, frazionamenti non corretti nella difficoltà, legame con le mancate consegne non controllato a campione, date di preavviso della borsa non verificate su altre fonti.

## Letture delle regole
Sono in `AMBIGUITA.md`.
