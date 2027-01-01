# Prova 325: comprare chi è nella sua stagione di vendite basse, vendere chi è in quella alta
Regole scritte il 1° gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato. **In fondo alla fila**: il conto a mente non arriva allo SPY.

## Perché dovrebbe funzionare
Molte società hanno stagioni di vendita molto diverse. Nella stagione bassa se ne parla poco, pochi le comprano e il prezzo resta indietro; nella stagione alta succede il contrario. Chi perde: chi compra quando la società è in vista.
* Fonte: Grullon, Kaba e Núñez-Torres, «When low beats high: Riding the sales seasonality premium», Journal of Financial Economics (2020; SSRN 3174181): stagione bassa meno stagione alta rende circa l'8,4% l'anno oltre il rischio.
  Riassunto di CXO Advisory: il guadagno viene soprattutto dal lato comprato.
* Parenti (solo il nome, domanda diversa): 195 e 301 (stagionalità degli **utili** intorno ai conti), 213 (stesso mese del calendario sui prezzi). Qui il segnale sono le **vendite** e si tiene per tutto il trimestre.

## Dati
* Ricavi trimestrali dai depositi SEC (XBRL, gratuiti; provata una richiesta a `api/xbrl/frames` per un trimestre: risponde con circa 2.600 società). Si possono usare le basi comuni `ricerca/dati/conti/`, se contengono i ricavi (**non controllato**),
  altrimenti `companyfacts` della SEC. Ogni numero vale solo dal giorno dopo il deposito. Il quarto trimestre è l'anno meno i primi tre. Più voci di ricavo: si usa la stessa voce per tutti i trimestri di un calcolo.
* Prezzi e società: `barre_tutte.parquet`, `legame_tutte.parquet`, `serie_complete.py`, `rettifiche.py`. Solo dati fino al 31 dicembre 2024. I ricavi XBRL partono dal 2009: bastano per il 2016.

## Segnale
Il primo giorno di borsa di ogni mese, per ogni società:
1. trimestre fiscale in corso a quella data, ricavato dalla chiusura dell'anno fiscale;
2. indice di stagione = media, sui due anni fiscali completi già depositati, di (ricavi di quel trimestre / ricavi dell'anno). Servono tutti gli otto trimestri, con ricavi positivi.
Universo: azioni ordinarie americane con chiusura almeno 5 $ e mediana a 63 sedute degli scambi almeno 20 milioni di dollari; fuori finanza (codici di settore 6000-6999), servizi pubblici (4900-4999) e fondi.
Una società compare in una sola classe.

## Entrata, uscita, quote
* Decisione con i dati fino alla chiusura del giorno prima; scambi all'asta di chiusura del primo giorno di borsa del mese. Chi resta in lista si riporta al peso scritto.
* Lunghi: i 25 con l'indice più basso. Corti: i 25 con l'indice più alto. Pesi uguali. Si saltano i corti scesi del 10% quel giorno o il giorno prima (regola SEC 201).
* Titoli usciti dalla borsa: ultimo prezzo o prezzo dell'operazione. Quote intere per i corti: si riporta quanti non si aprono con 10.000 $.

## Spese (`stock/README.md`)
Commissioni zero; scarto 0,02% per lato sulle 100 più scambiate, 0,05% sulle altre (applicato anche in asta, per prudenza), 0,0043 $ per azione per lato, tasse SEC e FINRA; prestito 3% l'anno (accanto, come informazione: zero, cinque volte, senza i titoli oggi non facili);
dividendi, interessi sui contanti e margine come nel README.

## Versioni (tre, la prima è quella fissata)
* V1 (fissata): 25 lunghi al 90% del conto e 25 corti al 90%, riportati ai pesi ogni mese (totale 180%).
* V2: i 25 lunghi al 90%, coperti vendendo lo SPY per il 90%.
* V3: i 25 lunghi al 100%, senza copertura.
Tutte in `varianti.csv`.

## Il conto a mente
8,4 punti dello studio per 0,9 = 7,6; meno prestito (2,7) e scambi (circa 0,5), più interessi sui contanti (1-2): circa 5-6 punti l'anno. **Non arriva allo SPY** di un anno medio (10 o più), nemmeno se lo studio ha ragione.

## Come può guadagnare un anno di borsa in forte calo
V1 non tiene la borsa: conta solo la differenza fra stagione bassa e alta. V3 sì, e per questo non è quella fissata.

## Lettura (scritta prima)
1. Criterio del proprietario: più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, solo queste versioni).
3. Segnale rimescolato, 100 giri: indici di stagione scambiati a caso fra le società dello stesso mese. Il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

## Periodo chiuso
Solo se passa tutto e il revisore dà PASS: stesso codice, dal 1° gennaio 2025. Deve rendere più dello SPY degli stessi giorni con una discesa non peggiore.

## Cosa la farebbe fallire
Effetto sparito dopo la pubblicazione; pochi titoli estremi tutti dello stesso settore (giocattoli, dichiarazioni fiscali, agricoltura); ricavi scritti con voci diverse negli anni; il prestito che si mangia il guadagno.

## Prima di ogni rendimento
Contare per anno le società con l'indice calcolabile nell'universo (servono almeno 200) e i settori dei 25 più bassi e dei 25 più alti.
