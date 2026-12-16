# Prova 77: accordi per contanti con i simboli trovati per nome (16 dicembre 2026)

**Cosa può sbagliare:** (1) «pari merito = scartato» e «candidato unico» sono letture mie (VERIFICA 4); (2) l'accordo A/B è misurato sui simboli ricavati, non su quelli che passano i prezzi (VERIFICA 7: sulla seconda lettura sarebbe 94,8%, ma decide la prima); (3) lo stato attivo/uscito è quello di oggi.

### Riepilogo
**NON MISURABILE**, nessun rendimento calcolato. Copertura finale 983 su 2.260 = **43,5%** (soglia 60%); accordo fra le due strade **79,2%** (301 su 380; soglia 90%). Sono sotto soglia tutte e due le condizioni. 6 varianti registrate come «NON MISURABILE».
### La prova come è scritta e scala di tempo
«Sotto il 60% degli eventi trovati: "non misurabile", nessun rendimento» e «la quota in cui coincidono deve essere ≥ 90%; altrimenti la strada B è respinta e la prova dice "non misurabile" senza calcolare» (REGOLE.md). Scala: eventi con decisione a D+5, ordine a D+6, tenuta 180 giorni di borsa.
### Implementazione
`simboli.py`, `prova.py`, `scarica_prezzi.py`, `test_prova077_simboli.py` (8 test passati; i test su peso, ordine a D+6, nessuna informazione dopo D+5, incasso senza costo non esistono perché il conto non è stato scritto), `VERIFICA.md`, `risultati/{copertura.md, simboli_eventi.csv, varianti.csv, LEGGIMI.md}`. Regole al commit 99409d5 (dal brief; non committato il codice).
### Varianti provate
6 su 6 «NON MISURABILE», nessuna calcolata: `risultati/varianti.csv`.
### Risultati
Valido: A da sola 931 (41,2%, uguale alla 70), B da sola 367 (16,2%), A=B 255, regola finale 983 (43,5%). Simboli ricavati: A 1.413, B 543, tutti e due 380 (79 diversi). Per anno validi/trovati: 2016 84/303, 2017 109/283, 2018 114/293, 2019 105/266, 2020 97/214, 2021 196/344, 2022 152/292, 2023 126/265 (2016-2019 sotto il 40%). Per modulo: SC14D9C 129/242, SC 14D9 37/150, PREM14A 489/1.082, DEFM14A 328/786. Scartati: nessuna strada 684, simbolo passato ad altra società (d) 165, prezzo sotto 3 $ 119, senza prezzi 90, nessun prezzo in D 86, A≠B 79. Esposizione, marzo 2020, 2022, accordi falliti: non misurati.
### Variante migliore e sensibilità
Non applicabile.
### Anomalie e possibili errori di motore o dati
Il nome della SEC è quello di oggi, non quello dell'epoca (Maxim: strada A «MAXIM», B «MXIM»; Cypress A «CYQ», B «CY»; Gen Digital A «NLOK», B «GEN»): nei 79 disaccordi spesso la A è sbagliata. L'elenco Alpaca non contiene CTXS, TWTR, MDVN. Nessun errore di motore trovato.
### Varianti non previste che proporrei (non eseguite)
Gli eventi solo dal 2021 (copertura 52-57%, ancora sotto 60%); la strada A solo dove B conferma (copertura minore); una terza fonte (tabella CIK-simbolo storica della SEC, oggi non disponibile su data.sec.gov) per i 684 senza simbolo.
### Domande aperte
1. «Candidato unico»: tolto prima il filtro di volume o dopo? (ho scelto prima). 2. L'accordo del 90% si misura sui simboli ricavati o su quelli validi? (ho scelto i primi: 79,2% contro 94,8%; con la seconda lettura la sola condizione dell'accordo passerebbe, ma la copertura resta 43,5%: la conclusione non cambia). 3. Peso senza il salto oltre L/tetto (VERIFICA 11): da confermare se la prova riparte.
### Letture delle regole che ho dovuto scegliere
`VERIFICA.md`, punti 2-11.
