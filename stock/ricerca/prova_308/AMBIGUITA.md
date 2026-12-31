# Prova 308: ambiguità chiuse (31 dicembre 2026, 18:40 UTC, prima di ogni rendimento)

## Letture scelte
1. **2015.** Le barre partono dal 4 gennaio 2016: i segnali del 2015 non hanno prezzi. Il conto parte senza posizioni il 4 gennaio 2016.
2. **Controvalore mediano di 60 sedute**: mediana delle barre presenti nelle ultime 60 sedute fino a quella del segnale, con almeno 20 barre. Il 2016 è quindi incompleto (primi segnali da febbraio).
3. **Azioni ordinarie**: fuori fondi (elenco `prova_272/fondi_esclusi.csv` e nome), privilegiate, warrant, unità, diritti, obbligazioni e certificati di deposito esteri. Una serie per società (la più scambiata quel giorno).
4. **Società veicolo e voce 2.01**: fuori i depositi con codice settore 6770 (quello che dà la ricerca SEC, cioè quello attuale) e quelli con 2.01 fra le voci. Fuori i moduli di rettifica (8-K/A).
5. **Seduta del segnale**: ora di accettazione di New York; dalle 16:00, o in giorno di borsa chiusa, la seduta dopo. L'ora si prende dall'elenco depositi della società (`data.sec.gov/submissions`), controllata a campione sull'indice del deposito. Senza ora: seduta dopo la data di deposito.
6. **Entrata** alla chiusura della seduta segnale + 5; **uscita** alla chiusura di entrata + 126 (63, 252). Serie finita prima: ultimo prezzo. Motivo (acquisto, fallimento, altro) dai moduli SEC della società (voce 1.03; voci 2.01 o 5.01, moduli di offerta o di fusione).
7. **Quote**: all'entrata min(patrimonio / posizioni aperte, 5% del patrimonio), in azioni intere al prezzo vero; meno di 1 azione = non si apre (contata). Se con la nuova i corti superano il 100% del conto, le altre si riducono in proporzione (limite del 200% di Alpaca). Il primo giorno di borsa del mese tutte tornano alla parte uguale. Lo spazio lasciato dalle uscite non si ridistribuisce prima di allora.
8. **IWM**: comprato a frazioni, per lo stesso valore dei corti, aggiornato quando cambiano le posizioni e a inizio mese.
9. **Difficili da prestare.** La nota della sessione chiede i lotti interi di 100 azioni per i titoli difficili; le regole vietano di usare il segno di oggi per escludere nel passato. Scelta prudente per il conto che decide: prestito 3% a lotti di 100 per chi **non** risulta oggi facile da prestare (compresi i titoli spariti), 3% sul valore per gli altri. Accanto, solo informazione: senza lotti; lotti su tutti; senza i titoli oggi non facili.
10. **Interessi sui contanti**: sul patrimonio non investito in IWM (il ricavato dei corti non rende), buoni del Tesoro a 3 mesi.
11. **Segnale rimescolato**: stessa seduta, società a caso dell'universo nello stesso quinto di controvalore mediano (quinti su tutto l'universo di quel giorno), diversa dalla vera; 1.000 giri, seme 308.
12. **Due probabilità**: (a) Sharpe oltre i contanti sopra quello dello SPY; (b) serie differenza strategia meno SPY con lo sconto per 3 versioni; giorni efficaci anche limitati ai giorni veri.
13. **Frazionamenti**: salti controllati con l'elenco vero di Alpaca già scaricato (`dati/p285/splits_tutti.json`, dato grezzo) e scorpori con `rettifiche.correggi()`.

## Dove sta ogni costo (file `conto.py`)
| Voce di `stock/README.md` | Dove |
|---|---|
| Commissione 0; scarto 0,05% per lato azioni, 0,02% IWM (le regole; niente aste) | `SCARTO`, `SCARTO_IWM` |
| Tassa SEC 20,60 $ per milione e FINRA sulle vendite (apertura del corto, vendite di IWM) | `tasse()` |
| Prestito 3% (0% e 15% accanto), lotti di 100 | `prestito`, `lotti` |
| Dividendi | prezzi «all» di Alpaca (i corti li pagano) e `AdjClose` di IWM |
| Debito 6,75% su 360 giorni per i lunghi oltre il 100%, ricavato dei corti non compensa (compensato accanto) | `DEBITO`, `compensato` |
| Margine dei corti e 30% sul fondo, chiusura forzata alla chiusura | `minimo_margine` |
| Limite 200% all'apertura | riduzione delle altre quote |
| Quote intere allo scoperto, conto da 10.000 $ | `n`, `capitale` |
| Adesioni volontarie (100 $) | non ce ne sono: un corto non aderisce |
