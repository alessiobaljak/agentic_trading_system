# Prova 235: comprare l'assicurazione sul VIX quando costa meno del previsto (regole scritte il 30 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
Il contratto a termine sul VIX (l'indice della paura) di solito costa più di quanto il VIX varrà alla scadenza: è il premio dell'assicurazione. Ing-Haw Cheng, «The VIX Premium», Review of Financial Studies 32(1),
2019, pagine 180-227 (econpapers.repec.org/RePEc:oup:rfinst:v:32:y:2019:i:1:p:180-227): quando i segnali di rischio salgono il premio scende, fino a diventare negativo, perché chi aveva comprato l'assicurazione
incassa e vende proprio mentre il rischio cresce. In quei giorni l'assicurazione è a sconto, all'inizio delle discese. Chi paga: chi vende il contratto sotto il suo valore atteso. Lo studio usa il segnale per
**ridurre** la vendita dell'assicurazione; comprarla è un passo in più mio. I suoi dati finiscono verso il 2015: il 2016-2024 è quindi quasi tutto nuovo, e lo studio può non reggere più.
È anche una risposta alla richiesta del proprietario di cercare strategie che guadagnano quando la borsa scende.

Parenti (solo nomi): 34, 36 (VIX come segnale sullo SPY, premio della varianza), 58 (fondi sulla volatilità secondo VIX contro VIX a tre mesi). Domanda diversa: il segnale è il **prezzo del contratto a termine
meno una previsione statistica del VIX alla sua scadenza**, e si compra l'assicurazione solo quando quel numero è negativo.

## Dati
* Contratti a termine VIX, un file per scadenza, Cboe, gratuito: `https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_AAAA-MM-GG.csv` (provato il 30 dicembre: colonne con `Settle`).
  Le scadenze settimanali si scartano, solo quelle mensili.
* VIX giornaliero dal 1990: Cboe `https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv` (o FRED `VIXCLS`) [non provato].
* SPY, VIXY, SVXY: barre giornaliere e aste di Alpaca; rendimento totale dello SPY da Yahoo. SVXY cambia leva da −1 a −0,5 il 28 febbraio 2018: si usa la serie com'è stata.

## Segnale (noto la sera del giorno t, dopo il prezzo di regolamento del contratto)
1. F = prezzo di regolamento del primo contratto mensile con almeno 10 sedute alla scadenza; h = sedute mancanti.
2. Previsione: modello autoregressivo a media mobile di ordine (2,2) sul logaritmo del VIX, stimato ogni primo giorno del mese sui dati dal 1990 fino al giorno prima; previsione a h sedute, riportata in livello con la correzione
   della media (metà della varianza dell'errore).
3. Premio p = F − previsione. «Assicurazione a sconto» se p < 0.
Primo passo del ricercatore, prima di ogni rendimento: contare i giorni con p < 0 e il numero di episodi separati. Si ferma se gli episodi sono meno di 20.

## Universo, entrata, uscita, quote
SPY, VIXY, SVXY. Ordini all'asta d'apertura del giorno t+1 quando cambia lo stato; quote rimesse a posto solo al cambio di stato e il primo giorno del mese. Azioni intere, 10.000 $, niente debito, niente scoperto.

## Versioni (tre; fissata la V1)
* **V1 (fissata)**: SPY 100%; quando p < 0, SPY 90% e VIXY 10%.
* V2: SPY 100%; quando p < 0, SPY 80% e VIXY 20%.
* V3 (senza SPY, contanti il resto): p ≥ 0 SVXY 30%; p < 0 VIXY 30%.

## Spese (`stock/README.md`)
Commissione 0; tasse SEC e FINRA; aste senza scarto, 0,0043 $ per azione per lato. Il costo di tenuta di VIXY e SVXY è già nel prezzo. Accanto, per informazione: V1 con scarto 0,05% per lato.

## Lettura scritta prima (2016-2024, per la V1)
1. Rende più dello SPY degli stessi giorni con discesa massima non peggiore.
2. Probabilità di battere lo SPY almeno 0,80 (i due numeri di `stock/README.md`), `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato: gli episodi (stesse lunghezze) spostati a caso nel periodo, 100 giri; il criterio passa al massimo in 5.
4. **Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Si riportano anche V2 e V3, il guadagno di V1 nei soli giorni in cui lo SPY scende di oltre il 2% e il contributo di marzo 2020 (quanto resta senza).

## Periodo chiuso 2025-2026
Solo con lettura ed esame superati e PASS del revisore. Stesso codice: più dello SPY degli stessi giorni, discesa non superiore.

## Cosa la fa fallire
Il premio negativo arriva a discesa già fatta e il VIXY perde nel rimbalzo; il guadagno viene solo da marzo 2020; il costo di tenuta di VIXY supera la protezione.

## Si consegna
`AMBIGUITA.md`, codice, `varianti.csv`, serie giornaliere, `RISULTATI.md` con ogni condizione e il suo numero.

## Stima (giudizio mio, non un calcolo)
Se riesce: 1-4 punti l'anno sopra lo SPY e discesa più bassa. Probabilità di passare tutto: circa 1 su 20. La parte difficile è l'esame: con lo SPY sempre tenuto gli anni di discesa vanno quasi del tutto compensati.
