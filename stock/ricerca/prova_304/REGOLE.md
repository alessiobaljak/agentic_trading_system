# Prova 304: i contratti dello Stato che arrivano prima dei ricavi

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e la fonte
Dato mai usato nella ricerca: gli impegni di spesa dello Stato americano per ogni fornitore (USAspending, https://api.usaspending.gov). Un impegno diventa ricavo nei trimestri dopo: chi guarda solo i bilanci lo vede tardi, soprattutto
nelle società piccole e medie, dove un contratto pesa molto sul fatturato e pochi analisti lo seguono. Paga chi vende prima che il ricavo compaia. Studi trovati sul tema: risultati misti, nessuno solido; il perché è il dato e il ragionamento.

Parenti (solo nomi): 246, 273, 288. Domanda diversa: la fonte è lo Stato, non i bilanci dei clienti né la spesa per i rapporti politici.

## Dati e disponibilità (gratuiti)
* `POST /api/v2/search/spending_by_category/recipient/` con `award_type_codes` A, B, C, D, a finestre di un trimestre (controllato il 31 dicembre 2026: risponde; i primi 2.000 destinatari per trimestre). Al massimo 1 richiesta al secondo.
* **Ritardo di pubblicazione**: i dati della Difesa escono con 90 giorni di ritardo. Si usa un trimestre solo dopo **6 mesi** dalla sua fine. Le correzioni successive restano un limite, da scrivere nel rapporto.
* Legame destinatario → società quotata: nome normalizzato (senza suffissi legali) uguale al nome della società nella SEC, con i nomi vecchi; il destinatario è spesso una controllata: si aggiungono solo le corrispondenze di un elenco scritto a mano
  **prima di ogni rendimento** (file `legami.csv`, con la fonte di ciascuna, valida solo dalla data dell'acquisizione). Se le società legate con impegni sono meno di 100 per trimestre, la prova si ferma.
* Ricavi: voci dei ricavi in `stock/ricerca/dati/conti/` (dopo `accettato`). Prezzi e società: `stock/ricerca/serie_complete.py`, `rettifiche.py`; barre a volume zero buttate.

## Universo e segnale
Azioni ordinarie con prezzo almeno 5 $ fra le 2.000 più scambiate, con impegni negli ultimi quattro trimestri usabili pari ad almeno il 5% dei ricavi degli ultimi quattro trimestri.
**Segnale** = (impegni dei 4 trimestri usabili − impegni dei 4 prima) / ricavi degli ultimi 4 trimestri. Noto alla chiusura del primo giorno di borsa di marzo, giugno, settembre e dicembre.

## Entrata, uscita, quote
Entrata all'asta di chiusura di quel giorno, uscita all'asta del giro dopo. Quote uguali.

## Versioni (tre; **fissata la V1**)
* **V1 (fissata)**: lunghe le 25 col segnale più alto (100%), venduto allo scoperto IWM per 100%.
* V2: lunghe le 25 col più alto (100%), corte le 25 col più basso (100%).
* V3: come V1 con 150% per lato.

Con 10.000 $ ogni corto di V2 è di 400 $: si contano quelli non apribili a quote intere.

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto e tassa FINRA; 0,0043 $ per azione per lato alle aste; prestito dei corti 3% l'anno (accanto, informazione, prestito zero); dividendi; interesse 6,75% l'anno su 360 giorni sui lunghi oltre il 100%;
margine con chiusura forzata; contanti secondo `stock/ricerca/contanti.py`.

## La lettura, scritta prima
Sulla V1, sul 2016-2024, tutte insieme:
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: il segnale assegnato a caso fra le società dell'universo nello stesso giro (100 giri, seme 304): il criterio 1 passa al massimo 5 volte.
4. Esame intero (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80. Accanto, gli anni col guadagno composto e i giorni efficaci mai sopra i veri.

Nessun modello stimato.

## Secondo periodo, solo se passa tutto e c'è il PASS del revisore
Dal 1° gennaio 2025, stesso codice (e stesso `legami.csv`, con le sole acquisizioni nuove aggiunte dalla stessa regola), V1: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la farebbe fallire
Impegni già noti al mercato dai comunicati; poche società legate; risultato deciso dal settore della difesa nel suo insieme; un anno in perdita.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Quote**: il numero che conta è il conto da 10.000 $, comprati con le frazioni, venduti allo scoperto a quote intere (arrotondate per difetto); la copertura si calcola sulle posizioni che si aprono davvero. Accanto, come informazione, le frazioni anche per i corti.
* **Inizio**: conto e SPY partono dalla stessa seduta, la prima in cui un segnale è possibile; il 2016 si giudica su quei mesi.
* **Prima il legame**: `legami.csv` si chiude e si salva prima di scaricare un prezzo; se le società legate sono meno di 100 per trimestre ci si ferma lì. Il controllo si fa anche su 40 legami presi a caso: più di 2 sbagliati, ci si ferma.
* **Ritardo**: 6 mesi per tutti gli impegni, non solo quelli della Difesa.
