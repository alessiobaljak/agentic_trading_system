# Prova 265 (FC): F5 con il funding delle due borse

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026 (vedi la 264). F5 sceglie le monete dal funding di Binance. Il funding di una borsa sola ha rumore suo (chi fa le leve su
quella borsa in quei giorni); la **media dei due funding** dice meglio quanto è affollata davvero la moneta. È un ritocco di F5 con un perché semplice.

## Le regole (fisse)
F5 al 300% nel motore della prova 174 (variante A, stop del conto vero), giorni fino al 29 dicembre 2024 come le prove 257-258, con un solo cambio: il
funding usato per il rango è **la media del funding di Binance e di Bybit** del giorno (se Bybit non ha la moneta quel giorno, solo Binance). Tutto il resto
uguale (universo, banda, lati, ribilancio il lunedì, costi, funding pagato quello di Binance). Una variante sola (A). Si scrive anche la quota delle monete
scelte uguali a F5.

## Quando passa
Contro F5 nello stesso motore sugli stessi giorni: Sharpe almeno 0,10 sopra e guadagno più alto, discesa non più profonda, nessun anno negativo, esame in vigore,
differenza settimana per settimana con t (settimane efficaci) almeno 2.

## Dati, costi, periodo
**I dati di Bybit** sono in `ops/results/bybit/` (scaricati dalla macchina il 18 dicembre, `LEGGIMI.md`): si leggono **solo i file degli anni 2020-2024**; i file del 2025 e del 2026 sono il periodo chiuso (`research/VAULT.md`) e non si aprono. La riga di funding di LDOUSDT con l'ora 0 del 1970 si scarta. Il funding di Bybit si somma per giorno UTC (dalle 00:00 alle 24:00) come quello di Binance nel pannello. Le monete si abbinano per simbolo del contratto. Costi: Binance come `programma7/METODO.md` (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre); **Bybit 0,055% a mercato e 0,02% a limite** (commissioni base pubbliche dei perpetui), stesso scarto. F5 di confronto: dal suo motore sugli stessi giorni o `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (mai `risultati_ventiquattresima`, voce P44). Solo il periodo di sviluppo.

## Cosa si consegna
`research/programma7/duecentosessantacinquesima.py`, `RISULTATI_DUECENTOSESSANTACINQUESIMA.md`, `risultati_duecentosessantacinquesima/` con le serie (`settimane_<variante>.csv.gz` con la colonna `netto`, o `giorni_<variante>.csv.gz` come la 257), ogni variante nel registro delle varianti; a schermo al massimo 20 righe.

## Conto delle prove
Famiglia «dati di Bybit» (prove 262-267).
