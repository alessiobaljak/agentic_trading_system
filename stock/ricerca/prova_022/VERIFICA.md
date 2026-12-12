# Prova 22: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Esito: **la prova NON parte, per un blocco sui dati (punto 1).** Nessuna variante calcolata, nessun dato scaricato oltre ai tre controlli di accesso qui sotto.

## Blocco (cambia l'esito: riportato alla sessione principale)
1. **`https://www.sec.gov/files/company_tickers.json` risponde 403** («SEC.gov | Request Rate Threshold Exceeded»), con entrambe le intestazioni provate
   (`ricerca-generica` e `ricerca-azioni/1.0`), anche dopo una pausa di 20 secondi e con una sola richiesta. È il limite di frequenza della SEC applicato
   all'indirizzo condiviso da cui esce la sessione (non l'abbiamo superato noi). Senza questo elenco non c'è il passaggio simbolo → CIK, e quindi niente
   `submissions` (date dei comunicati) né `companyfacts` (EPS, bilanci, azioni, riacquisti) per nessun titolo.
   Funzionano invece: `data.sec.gov` (`submissions` e `companyfacts` di Apple: 200, 3,9 MB) e `cdn.finra.org` (file del 29/12/2017: 200).
   Famiglie colpite: tutte tranne due segnali FINRA su tre: restano senza CIK 84 varianti su 108 (EAR 16, SUE 16, bilanci 24, riacquisti/emissioni 16,
   combinazione 8, premio 4); `CORTO_SU_AZIONI` (8) usa le azioni in circolazione dalla SEC, quindi manca anche lei. Possono partire senza SEC solo
   `GIORNI_COPERTURA` e `CORTO_VARIAZIONE` (16 varianti).
   Non aggiro il blocco: costruire il passaggio simbolo → CIK da un'altra fonte (non scritta nelle regole) sarebbe un'altra scelta di dati e un'altra
   copertura del campione. Serve una decisione: (a) riprovare più tardi (il limite si può sciogliere da solo); (b) permettere un'altra fonte per
   l'elenco simbolo → CIK; (c) eseguire intanto solo le 16 varianti FINRA senza SEC (parziale: lo sconto resta N = 108).

## Altre ambiguità e come le chiudo (non cambiano l'esito; se la prova riparte)
2. **Intestazione e frequenza**: le regole dicono `ricerca-generica` e 8 richieste al secondo; il brief dice una intestazione generica come `ricerca-azioni/1.0`
   e restare sotto 5. Chiusura: `ricerca-azioni/1.0`, al massimo 4 richieste al secondo (la più prudente).
3. **Giorno della segnalazione**: «primo giorno di borsa dopo il deposito» = il segnale entra alla chiusura di quel giorno e si guadagna dal giorno ancora dopo
   (come il motore della prova 18: mai sulla barra del segnale). Per EAR r è il giorno di reazione; il segnale entra alla chiusura di r (finestra 1) o r+1 (finestra 3)
   come scritto, senza ulteriore ritardo.
4. **Direzione dei segnali**: più alto = comprato. EAR, SUE, REDDITIVITA alti comprati; ACCANTONAMENTI, CRESCITA_ATTIVO, AZIONI_12M, GIORNI_COPERTURA,
   CORTO_SU_AZIONI, CORTO_VARIAZIONE con il segno meno scritto nelle regole (meno è meglio); RIACQUISTI alto comprato.
5. **Valori di flusso dei bilanci (XBRL)**: i valori di 10-Q sono da inizio anno. Per il trimestre singolo: trimestre = progressivo − progressivo precedente
   (dello stesso anno fiscale, preso dal primo deposito di ciascuno). Il quarto trimestre di EPS = annuale − somma dei tre trimestri (approssimazione scritta).
   Se manca un pezzo, il valore non c'è. Per RIACQUISTI: somma degli ultimi 4 trimestri singoli così costruiti.
6. **SUE**: la differenza di un trimestre con quello dello stesso trimestre un anno prima (stessa fine di periodo ± 15 giorni, durata ~91 giorni); la deviazione
   standard (campione, ddof=1) delle ultime 8 differenze note alla data (servono tutte e 8); «su prezzo» divide per la chiusura di t (aggiustata come negli altri file
   della ricerca; limite dichiarato).
7. **ACCANTONAMENTI / CRESCITA_ATTIVO / REDDITIVITA**: dall'ultimo 10-K depositato (periodo annuale, ~365 giorni); attivo medio = media fra fine anno e fine anno
   precedente (serve il precedente); utile lordo mancante (banche e simili): nessun segnale per REDDITIVITA.
8. **Azioni in circolazione** (`dei/EntityCommonStockSharesOutstanding`): valore di copertina del primo deposito, valido dalla sua data `filed` (più il giorno dopo);
   «12 mesi» = rapporto con il valore depositato 365 ± 45 giorni prima. Società con più classi: si prende il valore più grande depositato lo stesso giorno
   (scelta dichiarata, non verificabile).
9. **FINRA**: abbinamento per simbolo esatto del file (campo simbolo), nessun aggancio di simboli cambiati. Variazione % = quella del file o, se manca, calcolata fra
   due pubblicazioni consecutive dello stesso titolo. Il dato entra alla chiusura del 9° giorno di borsa dopo la data di liquidazione (calendario dei giorni di borsa
   dei prezzi di SPY); vale fino all'ingresso del dato successivo, al massimo 400 giorni (i file sono quindicinali).
10. **PREMIO**: «data attesa» = data di reazione del trimestre dell'anno prima + 364 giorni; se nell'anno prima ci sono più comunicati 2.02, si usano tutti. W giorni
    di borsa a partire dal giorno t incluso (compra alla chiusura di t, tiene fino alla chiusura del giorno dopo l'ultimo dei W); pesi uguali; metà capitale lungo,
    metà corto (SPY o azioni senza data attesa a pesi uguali); costi e prestito del motore; si usa lo stesso motore con posizioni calcolate per giorno
    (non una classifica, nessuna quota; minimo 50 titoli ammessi con data valida nell'universo).
11. **Combinazione F**: media dei ranghi percentuali (0-1) fra gli ammessi con segnale; servono almeno 3 dei 4.
12. **Esame**: `prova_001/esame.py` non modificato; N = 108; famiglie con `conto.gruppi` (taglio 0,5); FINRA giudicata su 2018-2024 (ogni anno positivo su quegli anni)
    con la stessa V simmetrica. Il numero di famiglie e lo sconto sono quelli del conto della prova 18 con N = 108.
13. **Controllo di data**: prima di ogni segnale una funzione controlla che nessun valore sia usato con data di deposito successiva al giorno t (come
    `vault.controlla_serie`); i documenti SEC e i file FINRA dopo il 31/12/2024 non si scaricano (si taglia sul `filed` e sulla data di liquidazione).
14. **Controllo del commit**: il commit e665a82 delle regole non ho potuto rileggerlo con `git log` (bloccato dalla regola dell'area «stock» sulla storia); i file
    `REGOLE.md` e `griglia.py` risultano senza modifiche non salvate (`git status`). `griglia.py` stampa 108 varianti, 7 famiglie, nomi tutti distinti: coincide con le regole.
