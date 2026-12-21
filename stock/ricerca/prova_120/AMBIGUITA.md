# Prova 120: ambiguità che cambiano i risultati (21 dicembre 2026). Calcolo delle miscele NON fatto.

## 1. Il periodo comune (cambia i risultati in modo forte)
Le regole dicono: «Periodo comune: dal primo giorno in cui tutte e venti hanno un dato (la 13 comincia il 28 novembre 2016) al 31 dicembre 2024; giorni mancanti di una serie = rendimento sul conto zero (si contano)».
Le due frasi non stanno insieme. I primi giorni veri delle serie (misurati sui file, `risultati/controllo_leva1.csv`):
la 13 il 28/11/2016 (2036 giorni), la 55 il **4/4/2017** (1949), la **62 il 14/1/2019** (1502), la 22 il 5/7/2016, la 64 l'11/4/2016, la 19 l'1/2/2016, le altre da gennaio 2016.
Quindi la 13 NON è l'ultima a cominciare: «tutte e venti hanno un dato» comincia il **14 gennaio 2019** (2019-2024, circa 1500 giorni, 6 anni), non il 28 novembre 2016.
Tre letture, ognuna dà numeri molto diversi (e la 62 ha −37% di discesa e 2022 tutto dentro):
* **A (alla lettera)**: tutte le varianti dal 14/1/2019 al 31/12/2024, ogni serie sempre presente; si perdono 2016-2018 e il giudizio è su 6 anni. Il confronto con lo SPY sugli stessi giorni cambia (2019-2024).
* **B (dal 28/11/2016, serie assenti fuori dalla miscela)**: la 55 e la 62 entrano quando hanno dati; i pesi si ridistribuiscono sulle presenti (con i pesi inversi alla volatilità e il tetto 25%). Non è «rendimento zero».
* **C (dal 28/11/2016, assenti a rendimento zero sul conto)**: è la frase letterale dei giorni mancanti e la contabilità della 118, ma la 62 resterebbe a conto zero per 2,2 anni con peso fino al 25%: fa scendere rendimento e Sharpe per una ragione che non è la strategia.
Serve scegliere A, B o C **per tutte le sei varianti** (anche per le tre senza la 13: la 62 e la 55 restano comunque più tardi di tutte). Anche il controllo a pesi a caso e a elenco a caso usa lo stesso periodo.

## 2. Letture minori (non cambiano la scelta, le tengo come scritte sotto se mi dici di procedere)
* **Serie 20**: «CAL» ha 320 colonne; con tipo C0 la più alta è la QQQ (Sharpe 0,95), non la SPY (0,91). Uso la SPY perché `ELENCO_PROVE.md` (0,91, +9,9%, −13,3%) e la 118 sono sulla SPY.
* **Tipo della 88**: la colonna `V3_sul_conto` ha i contanti dentro; la tratto come la 118 (conto = contanti + L × (colonna − contanti), nessun debito), anche se l'elenco la chiama E.
* **C1 (60, 62, 64, 69, 85)**: giorni fermi (serie = contanti) sono 0 per 60, 62 e 64 (i contanti sono sempre dentro la serie parzialmente), 738 per la 69, 1000 per la 85. Applico la regola scritta (contanti tolti solo nei giorni fermi) e lunga = 1 nei giorni non fermi, lorda = 1 (dove non è scritta). A leva 2 questo moltiplica anche i contanti dentro la serie nei giorni parziali (ovvio effetto piccolo, scritto).
* **Pesi dei primi mesi**: «una serie con meno di 126 giorni di storia ha peso uguale agli altri»: la leggo come peso pari alla media dei pesi delle altre, prima del tetto.
* **Pesi a caso**: un solo vettore Dirichlet per estrazione, fisso, ribilanciato ogni mese.
* **2025-2026**: la 60 (V2) e la 62 non hanno serie giornaliera del periodo chiuso salvata (solo V1 e V5 per la 60; niente per la 62): la miscela 2025-2026 si fa senza di loro, come dice l'incarico; tutte le altre 18 hanno il 2025-2026. La 85 finisce il 30/11/2026 (dicembre: rendimento zero, contato).
* **Commit delle regole**: non verificato, il controllo di storia di git è bloccato in questa area; mi fido di ac2b3cc come scritto nell'incarico.

## Controllo obbligatorio a leva 1: PASSATO per tutte e 20 le serie
Ogni serie, sul suo 2016-2024, torna con Sharpe, annuo e discesa di `ELENCO_PROVE.md` (tolleranze della 118): `risultati/controllo_leva1.csv`, 20 su 20 «coincide = True». Codice di caricamento pronto: `serie.py` (letto solo file salvati, contabilità della 118 riusata).

## Cosa serve per procedere
Una risposta su A, B o C (punto 1). Poi il resto è pronto da scrivere e lanciare senza altre interpretazioni.
