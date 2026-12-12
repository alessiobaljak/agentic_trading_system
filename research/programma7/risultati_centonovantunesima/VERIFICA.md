# Verifica della prova 191 (modalità verifica, 12 dicembre 2026)

Regole committate (0b19e49). Dati: cancello 0 pulito (nessuna ora mancante nelle due candele per BTC ed ETH; nessun regolamento nell'intervallo).
Nessuna ambiguità che cambi i numeri in modo da fermare la prova. Letture scelte (tutte da ripetere nel rapporto):

1. Settimane intere lunedì-domenica dal 4 gennaio 2021 al 29 dicembre 2024 (208 settimane, 1.456 giorni): i 3 giorni 1-3 gennaio 2021 e i 2 del 30-31 dicembre 2024 non entrano
   (la settimana 30 dicembre - 5 gennaio uscirebbe dallo sviluppo). Effetto trascurabile (5 giorni su 1.461).
2. Ordine limite «come la 56»: limite all'apertura dell'ora (entrata: apertura 21:00, uscita: apertura 23:00); eseguito se il minimo sta sotto l'apertura (acquisto) o il massimo sopra (vendita),
   costo 0,02% senza scarto; altrimenti mercato all'apertura dell'ora dopo, costo 0,05% + scarto + movimento contro. L'uscita di ripiego cade alle 00:00, cioè sull'istante del regolamento:
   funding tenuto a zero come scritto nelle regole (22 giorni su BTC, 27 su ETH).
3. Rendimento lordo del giorno: apertura 23:00 / apertura 21:00 - 1 (prezzi nominali; i movimenti dell'ora di ripiego stanno nei costi come nella 56). Sommato per settimana (non composto).
4. «Ritardo di un'ora nell'entrata»: entrata alle 22:00, uscita invariata alle 23:00 (posizione di un'ora). «Non lo annulla del tutto» = netto composto totale con il ritardo ancora positivo.
5. «Netto positivo anche nel 2023-2024 da solo» = rendimento composto giornaliero 2023-2024 positivo.
6. Composto all'anno e Sharpe su 365 giorni dalla serie giornaliera; esame sulle settimane (indice = lunedì in giorni). Beta verso Bitcoin: regressione giornaliera sul rendimento 00:00-00:00 del Bitcoin.
7. Mazzo dell'esame: tagliato al periodo di sviluppo come nella prova 189.
