# Prova 214: i vicini di casa. Risultato: NON PASSA

### Riepilogo
V1 rende 10,89% l'anno contro 15,09% dello SPY sugli stessi giorni (discesa -21,0% contro -33,8%). Condizioni: 1 no, 2 no, 3 no, 4 sì. Il periodo 2025-2026 non è stato guardato.

### La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (non modificate). Mensile, conti giornalieri, dal 2/2/2016 al 31/12/2024 (prima entrata 1/2/2016).

### Implementazione
`scarica.py` (sedi dalla SEC), `dati.py` (universo, legame, prezzi), `prova.py` (conto, lettura, rimescolato). Dati in `stock/ricerca/dati/p214/`. Commit non annotato: l'incarico vieta la storia di git, quindi non è stato neppure verificato che le regole fossero salvate.

### Varianti provate
Due (V1, V2), registrate in `varianti.csv`. Nessun'altra. 1.000 giri di segnale rimescolato.

### Risultati
| | annuo composto | discesa più grande | Sharpe oltre i contanti | volatilità |
|---|---|---|---|---|
| V1 | 10,89% | -21,0% | 0,76 | 12,0% |
| V2 | 14,81% | -34,4% | 0,74 | 18,4% |
| SPY | 15,09% | -33,8% | 0,78 | |

| condizione (V1) | numero | soglia | esito |
|---|---|---|---|
| 1: annuo e discesa contro SPY | 10,89% contro 15,09%; -21,0% contro -33,8% | sopra e non peggiore | no |
| 2: probabilità sullo Sharpe, con sconto | 0,46 | 0,80 | no |
| 3: probabilità sulla differenza, con sconto | 0,002 | 0,80 | no |
| 4: giri rimescolati che passano la 1 | 0 su 1.000 (1+2+3: 0) | al massimo 50 | sì |

Accanto (fuori dalla lettura): V1 negativa nel 2018 e nel 2022, t 2,59; V2 negativa negli stessi anni, t 2,40. V2: condizione 2 = 0,44, condizione 3 = 0,20.

| anno | 2016 (da feb.) | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 12,2 | 17,1 | -5,4 | 20,4 | 19,4 | 16,8 | -7,1 | 11,5 | 16,1 |
| V2 | 21,7 | 21,5 | -7,2 | 30,6 | 24,4 | 24,4 | -16,7 | 23,3 | 20,2 |
| SPY | 17,3 | 21,7 | -5,0 | 31,1 | 18,5 | 28,6 | -18,2 | 26,2 | 24,9 |

V1: in media 195 lunghi e 195 corti; il quinto lungo rende 4,8 punti di contributo l'anno (lordi), il corto ne toglie 3,3; spese 0,55 punti, prestito 0,92. Nessuna seduta sotto il margine.
Rimescolato: annuo di V1 fra 8,3% e 9,7% (5-95%), nessun giro arriva al 10,89% vero. Il segnale vero quindi aggiunge qualcosa rispetto a sedi a caso, ma non abbastanza contro lo SPY.

### Variante migliore e sensibilità
V2 per rendimento (14,81%), comunque sotto lo SPY e con discesa peggiore. V1 ha meno discesa perché ha meno esposizione netta (beta 0,67).

### Anomalie e limiti dei dati
* L'elenco comune di Alpaca e le barre mensili non hanno molte società uscite: usato il pannello giornaliero `p176d_barre.parquet`.
* Nel pannello manca la storia prima di certi cambi di simbolo (esempi: Fiserv fino a giugno 2023, Dow, Regal Rexnord). Controllo sui primi 1.000 delle barre mensili: assenti l'1,9%.
* La sede è quella scritta nel profilo SEC al deposito, a volte vecchia (Tesla resta a Palo Alto fino al 2024, Oracle a Redwood City fino al 2022).
* Il 12,6% delle righe titolo-mese con prezzo almeno 5 $ non ha società (in gran parte estere); l'1,9% delle righe con società non ha un 10-K o 10-Q.
* Qualche scorporo non corretto da Alpaca fra i titoli tenuti (MTW marzo 2016, PNK aprile 2016) e un'uscita da fallimento (SGY marzo 2017); peso per titolo circa 0,15% del conto. Non corretti.
* Circa 977 titoli su 1.500 hanno almeno 5 vicini.

### Varianti non previste che proporrei
Nessuna.

### Domande aperte
Nessuna.

### Non verificato
Nessuna revisione indipendente; conto non rifatto con un secondo programma; prestabilità storica dei corti ignota (non si esclude nessuno); tasse SEC e FINRA e tasso del prestito sono le ipotesi di `stock/README.md`.

### Letture scelte
I 17 punti di `AMBIGUITA.md`.
