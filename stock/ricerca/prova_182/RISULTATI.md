# Prova 182: stop e presa di profitto di notte sulla 176 V2, 2018-2024 (24/12/2026)
**Secondo la lettura scritta prima, lo stop al 5% NON serve.** 2025-2026 non toccato. 10.000 $, leva 1, 25 per lato, 1.761 notti, 88.050 posizioni.

| versione | guadagno annuo % | discesa % | notte peggiore % | giorni buoni % | mesi buoni % | scatti | anni migliorati |
|---|---|---|---|---|---|---|---|
| senza niente | 30,4 | -8,6 | -4,9 | 58,0 | 78,6 | - | - |
| stop 3% | 6,3 | -18,1 | -3,1 | 49,6 | 54,8 | 8.450 | 0 su 7 |
| **stop 5% (fissata)** | **17,9** | **-9,2** | **-2,9** | 54,4 | 69,0 | 3.185 | 0 su 7 |
| stop 10% | 26,2 | -9,3 | -3,6 | 57,2 | 73,8 | 670 | 1 su 7 |
| presa 3% | 30,7 | -6,8 | -4,1 | 62,4 | 85,7 | 11.575 | 5 su 7 |
| presa 5% | 28,0 | -7,6 | -4,1 | 60,1 | 79,8 | 4.636 | 4 su 7 |
| presa 10% | 25,9 | -8,7 | -4,5 | 58,4 | 72,6 | 1.100 | 2 su 7 |

| stop 5%, anno | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| guadagno % (senza) | -1,7 (0,6) | 6,9 (10,3) | 73,3 (98,5) | 25,0 (56,4) | 8,1 (19,8) | 13,0 (22,4) | 13,5 (26,5) |
| discesa % (senza) | -4,6 (-3,4) | -2,4 (-2,3) | -3,7 (-4,9) | -5,5 (-5,6) | -9,2 (-8,6) | -4,0 (-3,3) | -4,4 (-4,1) |

**Lettura voce per voce (stop 5%)**: discesa più grande migliora **no** (-9,2 contro -8,6); notte peggiore migliora **sì** (-2,9 contro -4,9); guadagno annuo non cala oltre 1 punto **no** (-12,6 punti); rapporto guadagno / discesa migliora in almeno 5 anni su 7 **no** (0).

**Quante volte scatta**: 3.185 (3,6% delle posizioni); 3.039 uscite, 146 senza un'altra barra (uscita all'apertura). Mossa media all'uscita -6,5%; aspettando l'apertura -5,2%: l'uscita perde in media 1,3 punti ed è meglio dell'attesa nel 35% dei casi, in perdita in tutti i sette anni.
**Fuori orario**: 85,9% delle posizioni ha almeno una barra con scambi oltre quella di chiusura. `boats` ha dati dal 13/9/2024.

**Controllo a caso** (200 volte, stesse uscite per notte e stessa ora, posizioni a caso; mediana, dal 5% al 95%): guadagno annuo 27,7 (26,6 / 28,7) contro 17,9 del vero; discesa -8,5 (-9,0 / -7,9) contro -9,2; notte peggiore -3,4 (-4,2 / -2,7) contro -2,9 (l'80% dei casi ha una notte peggiore del vero); anni migliorati 2 (1 / 4) contro 0.

**Presa di profitto** (non è la versione fissata): la 3% supererebbe le quattro voci della lettura, ma è letta dopo aver visto le sei; non ha controllo a caso. Uscita media +3,24%, uguale a quella dell'attesa: cambia la dispersione, quasi non il guadagno.

**Versioni provate: 6**, più la strategia senza niente. Registro `risultati/varianti.csv`, 14 righe: due passate.
**Due passate**: la prima (`risultati/prima_passata/`) aveva 3.854 posizioni senza barre, per un mio errore nel chiedere i simboli cambiati di nome (`AMBIGUITA.md`, in fondo). Corretta: stop 5% da 19,4 a 17,9 annuo; lettura invariata. Seconda passata: escluse dallo scatto 390 posizioni per stacco, 38 per prezzo lontano o senza barra delle 15:55; 87.622 utilizzabili.
**Anomalie e limiti**:
- In `conto_finale.py` (riusato senza modifiche) la notte del 31/12/2024 ha `giorni` vuoto: i venduti di quella notte non entrano nel conto.
- 573 simboli senza rapporto aggiustata / non aggiustata nei pannelli: per loro gli stacchi vengono solo dalle azioni societarie di Alpaca, che può non trovarli sotto il nome nuovo.
- Uscita al prezzo peggiore della barra (come da regole): fuori orario le barre possono essere larghe; il controllo a caso usa lo stesso prezzo peggiore.
- Non ho potuto verificare il salvataggio delle regole in git (storia bloccata).

**Proposta non eseguita**: una prova nuova, con regole scritte prima, sulla presa di profitto al 3% (controllo a caso, uscita con ordine limite alla soglia).
**Letture scelte**: `AMBIGUITA.md` (15 punti e la correzione). Seme 182. Codice: `scarica.py` (poi `scarica.py ripassa`), `prova.py`.
