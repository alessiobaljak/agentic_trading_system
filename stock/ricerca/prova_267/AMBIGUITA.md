# Prova 267: ambiguità chiuse prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 00:31 UTC, prima di ogni calcolo di rendimenti. Visti fin qui solo testi della SEC, date e prezzi per il controllo dei dati.

## Passo bloccato
Un comando che correggeva `eventi.py` (tre simboli mancanti: FSEA per la seconda fase di First Seacoast del 2023, BVFL, CPBI; più due etichette di fase)
e rifaceva lo scarico è stato fermato dal controllo delle aree (messaggio: «=» è dell'area «crypto»; il comando scriveva solo nella cartella della prova: lettura errata
del testo). Come da incarico **non è stato rifatto in altro modo**: le tre casse restano senza prezzi e fuori dal calcolo (contate).
Nello stesso comando c'era anche la stampa delle barre intorno ai cambi di azioni: quel controllo, richiesto dall'incarico, è stato scritto a parte in `controllo_a_mano.py`.

## Letture
1. **Completamento**: primo 8-K che annuncia la conclusione (non la sola chiusura dell'offerta o la data attesa); giorno di deposito. Correzioni in `eventi.py`.
2. **Fuori**: Citizens Community (offerta legata a una fusione), SSB Bancorp (nessun 8-K di conclusione; OTC), Magnolia (conclusione a gennaio 2025).
3. **Fase**: conta come seconda fase ogni evento la cui serie di prezzi ha barre più di 30 giorni prima dell'8-K (dato, non etichetta). Allora il segnale chiede la prima barra con data dopo l'8-K; per la prima fase basta una barra.
4. **Entrata**: apertura della prima seduta (calendario dello SPY) con data dopo il deposito dell'8-K e dopo la prima barra richiesta. Se quel giorno il titolo non ha barre, la prima seduta in cui ne ha.
5. **756 sedute**: sedute di borsa; l'entrata è la seduta 1, l'uscita è all'apertura della seduta di indice entrata+756. B entra all'apertura di entrata+252 (seduta 253) ed esce come A.
6. **Posti**: in ordine di giorno di entrata, poi data dell'8-K, poi simbolo; le uscite del giorno liberano il posto prima delle entrate. B conta i posti al suo giorno di entrata. Due eventi della stessa società sono due posizioni.
7. **Cambio di azioni nelle seconde fasi**: la serie «all» di Alpaca non lo rettifica (controllato su HONE, FFBW, BCOW). Alle posizioni tenute attraverso il cambio le quote si moltiplicano per il rapporto dell'8-K alla prima barra delle azioni nuove: FFBW 1,1730 (17/1/2020), BCOW 1,3163 (15/7/2021).
8. **Sparizione**: serie finita prima del 1/12/2024. Comprata (8-K o proxy di fusione: RNDB, FSBC, HVBC, PCSB) = ultima chiusura. Altrimenti (quasi tutte passaggi volontari al mercato OTC) ultima chiusura ridotta del 30%, alla lettera, anche se il titolo continua a scambiare fuori borsa. Vendita all'apertura della seduta dopo l'ultima barra.
9. **Valutazione** nei giorni senza barre: ultima chiusura. Barre a volume zero buttate.
10. **SPY**: Yahoo (`dati/SPY.csv`), rettificato con dividendi; apertura rettificata = Open x Adj/Close. Il confronto SPY parte dall'apertura del 4/1/2016 senza spese.
11. **SPY in A e B** = conto meno le casse, dopo le spese, ribilanciato solo nei giorni di entrata o uscita. In C lo SPY torna al 100% del conto negli stessi giorni, e il corto in KRE (quote intere sul prezzo grezzo) torna uguale al valore delle casse.
12. **Casse**: barre Alpaca «all» (dividendi e frazionamenti dentro) passate da `correggi()`; grezze per contare le azioni (tasse per azione). `asof` = 30 giorni dopo l'8-K.
13. **Rimescolato**: banche con codici 602x e 603x (dai bilanci in `dati/conti`), fuori dalle 66, legate alla serie di prezzi con `legame.py`, con la barra quel giorno; stesso giorno di entrata e di uscita delle casse di A. Se la banca a caso sparisce prima, ultima chiusura senza il 30% (più severo per la strategia). Seme 267.
14. **Criterio 1**: totale composto più alto dello SPY e discesa peggiore non più profonda.
15. **Sharpe delle tre versioni**: oltre i contanti per l'esame; per la serie differenza, gli Sharpe delle tre differenze.

## Dove sta ogni costo di `stock/README.md` (in `prova.py`)
| Voce | Dove |
|---|---|
| Commissione 0 | niente |
| Tassa SEC 20,60 $ per milione venduto | `spese()`, sulle vendite, per tutti gli anni |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ | `spese()` |
| Registro degli scambi 0,000003 $ per azione | `spese()` |
| Aste, 0,0043 $ per azione per lato | `spese()` (entrate e uscite in apertura) |
| Scarto: 0,50% casse (regole), 0,02% SPY e KRE | `spese()` |
| Prestito KRE 3% l'anno su 360 giorni; accanto la versione a prestito zero | `simula()`, `prestito=` |
| Dividendi incassati e pagati | prezzi rettificati (SPY, casse, KRE) |
| Adesione volontaria 100 $ | nessuna |
| Debito 6,75% l'anno su 360 giorni, corti che non lo riducono; accanto la versione compensata | `simula()`, `compensa=` |
| Margini (lunghi 25%, fondi 30%, corti) e chiusura forzata | `simula()`, controllo ogni giorno; contati i giorni sotto il minimo |
| Quote intere allo scoperto | `simula()`, KRE |
