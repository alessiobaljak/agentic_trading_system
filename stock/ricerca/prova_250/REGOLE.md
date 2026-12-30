# Prova 250: le notizie dei paesi dove la società vende (momento geografico)

Scritta il 30 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun rendimento guardato, nessun risultato di altre prove.
Famiglia nuova: «vendite all'estero». Parenti solo per nome: 94, 214, 246, 82. Domanda diversa: il ritardo passa per i **paesi in cui la società incassa**, presi dalle note di bilancio.

## Perché
Una società americana che vende molto in un paese riceve da quel paese buone o cattive notizie che chi guarda solo la borsa americana incorpora in ritardo. Chi paga: chi scambia il titolo senza seguire i mercati esteri.
Fonte: Xing Huang, «Thinking Outside the Borders: Investors' Underreaction to Foreign Operations Information», Review of Financial Studies 28(11), 2015, pagine 3109-3152 (riassunto letto in rete: circa 0,8% al mese lungo-corto sul campione dello studio; testo intero non letto). Nguyen, «Geographic momentum», 2012 (citata a memoria, non verificata).
Riserve: studio su dati vecchi e pubblicato; qui usiamo l'indice del **paese**, non il settore del paese come nello studio (dato gratuito).

## Dati (tutti gratuiti)
* SEC «Financial Statement and Notes Data Sets»: `https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/AAAAqN_notes.zip`. Verificato solo che i file 2016q1, 2019q1, 2020q4, 2022q4, 2023q4, 2024q1, 2024q4 rispondono (2019q1: 518 MB). **Non verificato**: il contenuto (nessun file scaricato: il blocco ha fermato lo scarico), i nomi dei file mensili, quanti casi ci sono.
  Servono dal 2015q1 al 2024q4. Si scaricano uno alla volta, si tengono solo le righe utili, si cancella lo zip (il disco ha circa 22 GB liberi). Al massimo 1 richiesta al secondo.
* Barre giornaliere Alpaca con `correggi()` di `ricerca/rettifiche.py`, senza barre a volume zero, universo da `ricerca/simboli.py`, società da `ricerca/legame.py` (`attacca()`). SPY con dividendi da `ricerca/dati/SPY.csv`. Contanti da `ricerca/contanti.py`.
* Fondi dei paesi: EWJ, EWG, EWU, EWC, EWA, EWZ, EWW, MCHI, INDA, EWY, EWT, EWQ, EWI, EWP, EWL, EWH, EWS, EZA; delle zone: VGK (Europa), VPL (Asia e Pacifico), ILF (America latina), EEM (paesi emergenti), ACWX (tutto il mondo fuori dagli Stati Uniti).

## Passo 0: si può misurare? (prima di ogni rendimento)
1. Voci di ricavo: `Revenues`, `RevenueFromContractWithCustomerExcludingAssessedTax`, `RevenueFromContractWithCustomerIncludingAssessedTax`, `SalesRevenueNet`, `SalesRevenueGoodsNet`. Solo moduli 10-K (e rettifiche dal loro giorno di arrivo), 4 trimestri, fine periodo del bilancio.
2. Quote: valore del membro con **solo** l'asse geografico, diviso il totale senza assi.
3. La tabella membro -> fondo si scrive in `paesi.csv` guardando solo i nomi dei membri, prima dei rendimenti. Stati Uniti: nessun fondo. Un paese con il suo fondo: quello. Una zona: il fondo della zona. «Altro», «Internazionale», «Resto del mondo», membri non riconosciuti: ACWX.
4. Se i membri sommano più di 1,05 volte il totale si tolgono prima gli aggregati (Internazionale, poi le zone che contengono paesi elencati); se resta sopra, la società si scarta per quell'anno.
5. Se dal 2017 più di un mese su 10 ha meno di 150 società ammissibili, la prova è «non misurabile» e si ferma.

## Universo
Ogni fine mese: azioni ordinarie americane, le 1.000 più scambiate in dollari negli ultimi 63 giorni, prezzo di almeno 5 $, con quote estere di almeno il 20% dall'ultimo 10-K arrivato entro la chiusura di quel giorno e non più vecchio di 18 mesi. Una sola classe per società.

## Segnale (noto alla chiusura dell'ultimo giorno di borsa del mese)
F = somma, sui paesi esteri della società, di quota × (rendimento del mese del fondo del paese meno rendimento del mese dello SPY), con dividendi.

## Entrata, uscita, quote, spese
Ordini a mercato all'apertura del primo giorno del mese dopo, tenuta un mese, pesi uguali. Si scambia solo la differenza. Scarto per lato 0,02% sulle 100 più scambiate e sullo SPY, 0,05% sulle altre; tasse SEC e FINRA sulle vendite; commissione 0. Frazioni ammesse per i lunghi. Dividendi compresi. Debito 6,75% su 360 giorni sui lunghi oltre il 100%; corti: prestito 3% l'anno, quote intere, margini di `stock/README.md`, si contano quelli che con 10.000 $ non si aprono. Conto 10.000 $.

## Versioni (tre, riportate tutte)
* **V1, fissata**: 50% SPY + 50% le 40 società con F più alto (1,25% l'una). Niente debito, niente corti.
* V2: 100% le 40 con F più alto.
* V3: 100% SPY + 50% le 40 più alte − 50% le 40 più basse (costi di debito e prestito sopra).

## Lettura scritta prima (serve tutto, sulla V1, 2016-2024 dal primo mese disponibile)
1. Criterio del proprietario: rendimento composto più alto dello SPY degli stessi giorni, discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutte e due almeno 0,80: (a) `esame(V1, confronto=SPY, contanti=, sharpe_versioni=[le tre], n_versioni=3)`, voce `probabilita_di_battere_lo_spy`; (b) `esame(V1 − SPY, sharpe_versioni=[le tre differenze], n_versioni=3)`, probabilità con lo sconto.
3. Segnale rimescolato: 200 giri, F scambiato a caso fra le società ammissibili dello stesso mese; il criterio 1 deve passare in al massimo 5 giri su 100.
4. Esame intero con `ricerca/giudizio.py`: al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80. I giorni efficaci si riportano anche mai sopra i giorni veri.
Informazioni, fuori dalla lettura: quanti membri finiscono in ACWX, quota di società con dati per anno, correlazione di F con il momento a un mese del titolo stesso.

## Il 2025-2026
Solo se passa 1-4 e la revisione dà PASS: stesso codice; la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la fa fallire
Anomalia consumata dopo la pubblicazione; l'indice del paese troppo grezzo; le società grandi seguite subito; troppe quote solo «estero» senza paese; il 2018 e il 2022 tutti e due in perdita (la V1 è per gran parte esposta alla borsa: è il rischio principale per l'esame).

## Stima (opinione dello scout, non un dato)
Se riesce: 2-4 punti l'anno sopra lo SPY (V2), 1-2 (V1). Probabilità di passare tutta la lettura: circa 5%.
