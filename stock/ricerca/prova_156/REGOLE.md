# Prova 156: i fondi obbligazionari quotati comprati quando valgono meno di quello che contengono, sopra uno SPY intero, regole scritte prima, 23 dicembre 2026

## Perché
Un fondo quotato ha due prezzi: quello di borsa e il valore di quello che contiene (il «valore della quota», calcolato ogni sera). Sulle obbligazioni gli intermediari che dovrebbero tenerli uniti fanno fatica (titoli
poco scambiati): chi ha fretta di vendere il fondo, spesso nei crolli, accetta un prezzo più basso, e lo scarto poi rientra. Perde chi vende di fretta. Studio: Fulkerson, Jordan e Riley, «Predictability in Bond ETF
Returns», *Journal of Fixed Income* 2014 (lunghi i fondi a sconto, corti quelli a premio; il numero circolato, circa 1% al mese prima delle spese, viene da un riassunto di Alpha Architect e non è ricontrollato
sull'originale). Il periodo dello studio finisce prima del 2016: il 2016-2024 è quasi tutto fuori campione.
**Cercato** in registro, leve ed elenco (sconto, premio, valore della quota, fondi chiusi, Petajisto, Fulkerson): la 71 e la 148 usano i fondi **chiusi** (non hanno il meccanismo che riporta il prezzo al valore);
la 154 usa lo stesso file dello State Street ma solo il numero delle quote. **Il premio o sconto dei fondi quotati non è mai stato provato.** Nuova famiglia «sconto dei fondi quotati».
Nessun rendimento né segnale guardato. Stima nostra: circa 1,5 punti l'anno sopra lo SPY se regge, probabilità 0,25; guadagno atteso circa 0,4.

## Dati (provati il 23 dicembre 2026, gratuiti, senza registrazione)
* Valore della quota di ogni giorno: `https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{simbolo}.xlsx` (come `prova_154/scarica.py`). Rispondono 23 fondi su 24
  provati (non EMHY): JNK SJNK SPIB SPSB SPLB SPAB SPTL SPTI TIPX SPIP BWX EBND IBND BWZ TFI SHM HYMB CWB PSK SRLN FLRN SPMB WIP. Storia fino al 2024 da 2007-2013 secondo il fondo.
* Prezzi: Yahoo, chiusura `Close` non aggiustata per i dividendi (per il segnale) e `Adj Close` (per i rendimenti); controllo con Alpaca 2016-2024 (in Alpaca JNK parte dal 6/5/2019, TFI e SHM dal 15/3/2016).
* **Trappola verificata**: il valore della quota NON è corretto per i frazionamenti e i raggruppamenti (JNK: 36 il 3/5/2019, 108 il 6/5/2019, mentre il prezzo Yahoo è 108 da prima). Si divide il valore per il
  prodotto dei rapporti successivi di `yfinance .splits` (JNK, SPLB, SPAB, SPTL, SPTI, SPIP, BWX, TFI, SHM, HYMB ne hanno). Controllo obbligatorio: nessun salto dello scarto oltre 5 punti nel giorno di un frazionamento;
  i giorni con scarto oltre il 30% sono errori di dato, da elencare. Scambiato mediano 2016-2024: da 0,5 milioni di dollari al giorno (BWZ) a oltre 100: con 10.000 $ bastano.
* Coppia di copertura (fondo grande e simile, fissata ora): JNK→HYG, SJNK→SHYG, SPIB→VCIT, SPSB→VCSH, SPLB→VCLT, SPAB→AGG, SPTL→TLT, SPTI→IEF, TIPX→TIP, SPIP→TIP, WIP→TIP, BWX→IGOV, BWZ→IGOV, IBND→IGOV,
  EBND→EMLC, TFI→MUB, SHM→SUB, HYMB→MUB, CWB→ICVT, PSK→PFF, SRLN→BKLN, FLRN→FLOT, SPMB→MBB. Un fondo entra quando esistono 60 sedute sia sue sia della coppia.
* Serie tagliate al 31/12/2024 **prima** di salvare (`stock/ricerca/vault.py`); contanti `ricerca/contanti.py`.

## Segnale
`d = chiusura / valore − 1` dello stesso giorno; `s = d − mediana di d nelle 60 sedute precedenti` (toglie lo scarto abituale di ogni fondo). Il valore del giorno t è noto la sera di t: si ordina il giorno t+1.

## Regola di base
SPY sempre al 100%. Quando `s ≤ −0,50 punti`, alla chiusura di t+1 si compra il fondo per il 10% del conto e si vende allo scoperto la sua coppia per lo stesso importo. Si chiude alla chiusura del giorno dopo il primo
giorno con `s ≥ 0`, o dopo 20 sedute. Al massimo 5 posizioni (esposizione lorda massima 200%, il limite di notte di Alpaca); se i segnali sono di più si prendono i `s` più bassi. Una sola posizione per fondo.

## Varianti (6)
| V | Cosa cambia |
|---|---|
| V1 (**fissata ora**) | la regola di base |
| V2 | soglia −1,00 punti |
| V3 | senza copertura: solo il fondo, al massimo 10 posizioni del 10% a debito |
| V4 | entrata all'apertura di t+1 invece che alla chiusura |
| V5 | ogni venerdì (ultima seduta della settimana), al posto della soglia: i 4 fondi con `s` più basso, 10% l'uno, coperti, tenuti una settimana (segnale del giorno prima) |
| V6 | controllo: come V1 ma si compra quando `s ≥ +0,50` |

## Porta (contata prima di ogni rendimento)
Si contano gli eventi di V1 (entrate distinte). Se sono meno di 100, o meno di 40 fuori dal 2020, la prova è «non misurabile» e si dice.

## Costi
0,05% per lato sul fondo (accanto 0,02% e 0,10%), 0,02% sulla coppia; tassa SEC; prestito del corto 0,5% l'anno (accanto 3%); debito 6,75% su 360, giorni di calendario, contato sul saldo di regolamento (T+1,
trappola 54); l'incasso dello scoperto **non** riduce il debito (prudente); dividendi del corto pagati (prezzi aggiustati). Scoperto a quote intere sul conto da 10.000 $: riportare di quanto cambia. Controllo di
oggi che le coppie siano prestabili (`easy_to_borrow`), dichiarando che il passato non è noto.

## Periodo, esame, lettura, consegne
* Sviluppo 2016-2024; niente dal 2025. Esame `ricerca/prova_001/esame.py` con `contanti=`; accanto il **criterio del proprietario** (rendimento sul conto sopra lo SPY E discesa non peggiore, confronto della discesa
  con tolleranza 1e-9: trappola 57). Accanto, senza giudicare: 2009-2015 (solo Yahoo); la parte aggiunta per anno e per gruppo di fondi; senza marzo e aprile 2020; numero di eventi e di giorni con posizioni.
* **Caso**: 1.000 rimescolamenti (date di entrata di ogni fondo spostate in cerchio di un numero a caso di sedute, stesso numero di eventi e stesse tenute) e **quante volte la lettura intera qui sotto passa lo stesso**
  (trappola 58).
* **Lettura fissata ora**: interessante solo se V1 passa il criterio, la parte aggiunta è positiva al netto di costi e debito anche togliendo marzo e aprile 2020, sta sopra il 95° percentile dei rimescolamenti e V6
  non guadagna. Allora va al revisore; per paper e demo decide la sessione e il proprietario; il periodo chiuso lo apre la sessione principale.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md`, `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo).
