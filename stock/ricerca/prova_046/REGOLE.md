# Prova 46: i 212 segnali degli studi pubblicati, setaccio in blocco (regole scritte prima del calcolo, 14 dicembre 2026)

Decisione del proprietario (14 dicembre 2026): «ok procedi con i 200 segnali [...] il tuo obbiettivo è trovare una strategia vincente».

## Perché
Le 45 prove fatte erano 45 idee, una per volta. Open Source Asset Pricing (Chen e Zimmermann, «Open Source Cross-Sectional Asset
Pricing», Critical Finance Review 2022; pacchetto Python `openassetpricing`, gratuito) pubblica i rendimenti mensili dei portafogli
di 212 segnali tratti da studi pubblicati, costruiti tutti allo stesso modo sul dato CRSP/Compustat (che noi non abbiamo). Un solo
setaccio li prova tutti insieme, con lo sconto per tutte le prove contate. I sopravvissuti si ricostruiscono poi con i nostri dati e
i costi veri (fase 2, regole a parte, scritte dopo la fase 1 ma prima di ogni calcolo della fase 2).

## Dato (fase 1)
* `openassetpricing`, ultima versione disponibile il giorno del calcolo (scriverne anno e revisione). Portafogli **lungo meno corto
  (`port == "LS"`)** di ogni segnale, rendimento mensile in percento.
* **Tre versioni**, tutte calcolate e tutte contate nello sconto:
  * V-A `ex_nyse_p20_me` (solo società sopra il 20° percentile della capitalizzazione NYSE: la più vicina a ciò che si può comprare);
  * V-B `deciles_vw` (decili pesati per valore);
  * V-C `op` (il portafoglio dello studio originale), solo accanto: **non può essere promossa** (spesso pesi uguali su titoli piccoli).
* **Periodo giudicato: gennaio 2016 - dicembre 2024** (108 mesi; quasi tutti i segnali sono pubblicati prima, quindi è un periodo
  «dopo lo studio»). Accanto, senza giudicare: 2008-2015. Il 2025 c'è nel dato ma è **periodo chiuso**: si taglia con
  `vault.taglia` prima di ogni conto e non si guarda.
* Un segnale con meno di 100 mesi validi nel periodo giudicato si scrive «dato insufficiente» e conta comunque nello sconto.

## Costi (fase 1)
Il dato è senza costi. Si sottrae un costo forfettario prudente: **0,30% al mese** al lungo meno corto (circa il 3,6% l'anno: giro
di una parte del portafoglio ogni mese al costo per lato di `stock/README.md`, più il prestito dei corti). Accanto, senza giudicare:
0 e 0,60% al mese. I costi veri si misurano solo in fase 2.

## Esame (fase 1), sulla serie mensile netta 2016-2024
Passa alla fase 2 un segnale-versione (solo V-A o V-B) che soddisfa tutte:
1. **t robusto almeno 3** (varianza lunga di Newey-West con 6 ritardi su dati mensili, come `esame.rapporto_robusto`);
2. **probabilità che non sia fortuna almeno 0,80** con lo sconto per le prove, metodo di `prova_018/conto.py` con `sr_prove` =
   gli Sharpe annui (×√12) di **tutte** le serie calcolate (212 × 3 versioni, anche V-C) e N = il loro numero, dispersione V
   simmetrica come nelle prove 28 e 42;
3. **ogni anno solare 2016-2024 positivo** (somma dei mesi netti);
4. **batte lo SPY**: probabilità almeno 0,80 che lo Sharpe della serie superi quello dello SPY tenuto negli stessi mesi (stesso
   metodo di `esame.py` per il confronto, su dati mensili). Rendimenti mensili dello SPY da Yahoo (aggiustati).
Se nessuno passa, si scrivono comunque i primi 20 per t robusto e per probabilità, e quanti passano ciascuna condizione.
Un segnale con il segno opposto a quello dello studio (rendimento medio negativo) **non** si gira: si scrive e basta.

## Fase 2 (solo per chi passa, regole in un file nuovo prima del calcolo)
Ricostruire il segnale con dati nostri (Alpaca, EDGAR, Yahoo) sulle 500-1000 società più grandi, con i costi misurati delle prove
30 e 39 e il prestito; poi backtest-auditor; poi il periodo chiuso 2025-2026 (per questi segnali c'è anche il 2025 di OAP).

## Prodotti
`RISULTATI.md` (al massimo 60 righe), `tabella.csv` (una riga per segnale e versione: mesi, Sharpe netto, t robusto, anni negativi,
probabilità con sconto, probabilità di battere lo SPY, esito), `varianti.csv` (tutte le serie), test con nome `test_prova046_*.py`.
