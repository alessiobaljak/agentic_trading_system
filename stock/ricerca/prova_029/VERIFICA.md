# Prova 29: verifica delle regole (12 dicembre 2026, scritta prima di ogni calcolo)

Esito: **la prova NON si può eseguire come è scritta. Mi fermo: nessun calcolo fatto, nessuna variante registrata.**

## Problema che blocca (cambia l'esito)
1. **Il settore (codice SIC) non esiste nei dati scaricati.** Le regole dicono: «le prime due cifre del codice SIC di EDGAR
   (`stock/ricerca/dati/p22_sec/` e `p27_sec/`, campo `sic` delle `submissions`)». Verificato:
   * i file `sub_*.json.gz` di p22 (1.292) e p27 (1.292) sono liste ridotte di moduli 8-K (forma, voci, data, ora, numero), scritte da
     `riduci_sub` in `prova_022/scarica_sec.py` e `prova_027/scarica.py`: il campo `sic` è stato scartato al momento di salvare;
   * cercato «sic» dentro i file: nessuna corrispondenza; i file `fatti_*` hanno solo dati di bilancio; `sec_company_tickers.json`
     ha solo CIK, simbolo, nome; `titoli_alpaca.csv` ha solo borsa e stato.
   * Senza settore non si può fare né la neutralizzazione dei segnali per settore, né il portafoglio neutrale per settore: sono il
     cuore della prova, non un dettaglio. Il gruppo «altro» per tutti i titoli annullerebbe di fatto queste due regole.
   * Per averlo bisogna scaricare di nuovo le `submissions` da EDGAR (1.300 richieste circa, solo il campo `sic`): a me è vietato
     scaricare dati. Non uso sostituti (nomi delle società, SPDR di settore, altro): sarebbe un'interpretazione che cambia l'esito.
   * Cosa serve dalla sessione principale: o scaricare i SIC (un piccolo file simbolo → SIC, con la data del download scritta: il SIC
     attuale è un dato di oggi applicato al passato, un piccolo sguardo nel futuro da dichiarare: i titoli cambiano settore di rado)
     oppure riscrivere le regole senza settori. In entrambi i casi servono nuove regole committate.

## Altre ambiguità (non bloccano da sole; come le chiudo, se si prosegue)
2. **I segnali sono 37, non 43** (già riportato in prova 18). Uso i 37 di `segnali.tutti()`. N dello sconto: «6 + 111 = 117», come scritto.
3. **«Classifica normalizzata da −0,5 a +0,5»**: rango percentuale fra gli ammessi del giorno con segnale valido, `(rango−1)/(n−1) − 0,5`,
   parità a rango medio. Segnale mancante per un titolo: dopo la neutralizzazione per settore vale 0 (media), non si scarta il titolo,
   a meno che mancassero tutti i segnali (allora il titolo non ha punteggio).
4. **Neutralizzazione per settore**: si toglie la media del settore calcolata sui titoli ammessi del giorno (settore con un solo titolo = 0).
5. **Addestramento**: il bersaglio del giorno s usa i rendimenti da s+1 a s+21 (chiusura s+21 / chiusura s − 1, meno la media degli
   ammessi del giorno s). Al ricalcolo del giorno R (primo giorno di borsa del mese) si usano solo i giorni s con s+21 ≤ R−1, cioè
   s ≤ R−22: il bersaglio più lontano usa solo la chiusura fino a R−1. «21 giorni di borsa prima» lo leggo alla lettera con questa
   scelta prudente (un giorno in più di margine rispetto a s ≤ R−21). Almeno 504 giorni di storia di addestramento.
6. **Titoli usciti dalla borsa nel bersaglio**: si tiene l'ultima chiusura (come il motore); bersaglio calcolato anche con chiusura
   riempita in avanti. Nessun filtro sui salti assurdi (non si cambiano i dati); un taglio dei bersagli ai percentili 1-99 non è nelle regole
   e non lo faccio (lo propongo soltanto).
7. **Modello (a)**: ridge con λ = 1 su classifiche normalizzate, con intercetta non penalizzata, un solo modello su tutti i titoli-giorni.
   **(b)**: correlazione media giornaliera fra segnale e bersaglio (per giorno, poi media nel tempo); t = media / (dev. std / √giorni
   usati), senza correzione per sovrapposizione dei bersagli (non scritta); entrano i segnali con |t| > 2, peso segno/K.
   **(c)**: `HistGradientBoostingRegressor` (LightGBM non installato; il brief dice che pip va bene ma è un'installazione che non
   serve se sklearn è ammesso dalle regole: uso sklearn, 200 iterazioni, profondità 3, tasso 0,05, seme 29, early stopping spento).
   Per la velocità, sottocampiono i titoli-giorni del passato? **No**: non è scritto; si usano tutti (costo di tempo, non di esito).
8. **Pesi per rischio**: 1/dev. std. dei rendimenti degli ultimi 63 giorni fino a t compreso (NaN → il titolo non entra). Dopo la
   neutralità per settore (tolto l'eccesso di un lato in un settore rispetto all'altro, sul lato più grande, in proporzione ai pesi)
   si riporta ogni lato a 0,5. Se un lato resta vuoto il giorno non ha posizione.
9. **Controllo dei cambi (ii)**: si tiene un titolo comprato finché il punteggio resta nel 20% più alto degli ammessi del giorno
   (venduti: 20% più basso); si entra solo nel 10%. Il numero di titoli per lato non è fisso: pesi per rischio e neutralità dopo la
   selezione. Titolo non più ammesso → esce.
10. **Motore**: la prova 18 tiene H giorni con portafogli sovrapposti; qui il portafoglio è il bersaglio di oggi (come H = 1: guadagno
    dal giorno t+1, ribilancio ogni giorno) con le stesse regole di costi di `fabbrica.simula`, riusando `simula(P, 1, ...)` con P =
    pesi/chiusura. Il bersaglio a 21 giorni è del modello, non della tenuta.
11. **Il «5 segnali con il peso medio più alto»**: per (a) valore assoluto del coefficiente medio, per (b) la frequenza di scelta × segno,
    per (c) non c'è peso diretto: importanza per permutazione non è nelle regole; scrivo «non definito» per (c).
12. **Periodo**: solo fino al 31/12/2024 (`vault.controlla_serie`); le righe sul periodo chiuso 2025-2026 non si calcolano (la prova non è aperta).
13. **Registro delle varianti**: `varianti.csv` con le stesse colonne della prova 18, in sola aggiunta.
14. **Il comando `git log`** sulla storia dell'area stock è bloccato all'agente: non ho potuto controllare la data di commit delle regole (il brief dice 57e174b).

## Test previsto (scritto dopo la risoluzione del punto 1)
Segnale finto = rendimento futuro a 21 giorni (deve dare Sharpe enorme); spostato di un giorno nel passato deve crollare; controllo che
nessun giorno di addestramento abbia data dopo R−22 e bersaglio che usi chiusure oltre R−1; pesi per rischio con dati fino a t.
