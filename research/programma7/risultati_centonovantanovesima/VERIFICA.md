# Verifica e cancello 0 della prova 199 (12 dicembre 2026)

Regole: `CENTONOVANTANOVESIMA.md` (commit 69d453c). Codice del conteggio: `centonovantanovesima.py` (solo conteggi, nessun rendimento). Nessuna variante eseguita, nessuna riga in `research/trials/`.

## Cancello 0 (sviluppo, annunci fino al 31 dicembre 2024)
* Annunci di allontanamento nello sviluppo: monitoraggio (E1) 35, rimozione a pronti (E2) 94 = 129.
* Senza il perpetuo su Binance: 93 (E1 19, E2 74; nessun caso su Bitcoin, Ether o esclusi); con perpetuo da meno di 30 giorni: 4; volume zero il giorno prima: 8.
* **Casi usabili: 24** (E1 11, E2 13; 2023: 2, 2024: 22; 16 monete diverse). Minimo scritto: 60. **Sotto il minimo: la prova è «inconcludente», niente calcolo.**
* Il primo monitoraggio disponibile è del 4 ottobre 2023; le rimozioni cominciano il 3 febbraio 2021. Il 2022 non ha casi con il perpetuo.
* Nessuna coppia della stessa moneta a meno di 14 giorni; nessuna operazione oltre il 31 dicembre 2024; la correzione della nascita (`quarantatreesima.nascita_vera`) non toglie casi.
* Nota: i 150 casi delle prove 21 e 43 arrivano fino al 2026; la gran parte (E1: 88 in tutto, solo 35 annunci fino al 2024) è nel 2025-2026, cioè nel periodo chiuso.

## Ambiguità lette (nessuna cambia il numero dei casi)
1. «dal 2022 (primo annuncio disponibile)»: il primo annuncio disponibile è del 2021 (E2), non del 2022. Con partenza dal 1° gennaio 2022 o dal 2021 i casi usabili sono gli stessi (24): nessun cambio.
2. Soglia di p: «0,01 diviso il numero di prove a eventi (lo scrive la sessione principale)»: il numero non c'è. Non serve finché non si calcola.
3. Costi: il motore della 21 usa scarto 0,1% (`ventunesima.COSTO_MONETA`), le regole scrivono 0,02%: si userebbe `seconda.costi_moneta`; funding in ore proporzionali. Non serve ora.
4. Il minimo di 60 si legge come casi usabili dopo l'ammissione (30 giorni di perpetuo, volume, un perpetuo per annuncio).

## Proposta (non eseguita)
Rimandare al paper in avanti, oppure riscrivere il conto dal 2025 solo dopo che la sessione principale decide se aprire il periodo chiuso (non adesso: la regola dice che si apre solo per prove che hanno passato l'esame).
