# Prova 77: verifica delle regole (16 dicembre 2026, scritta PRIMA di ogni rendimento; nessun rendimento è stato calcolato)

Letti: `REGOLE.md` (commit 99409d5, dato dal brief; il log di git è bloccato dal controllo dell'area, non verificato da me), `prova_070/prova.py` e `VERIFICA.md`, `dati/p70_sec/LEGGIMI.md`.
Il codice della 70 si riusa senza modificarlo (`tutti_gli_eventi`, `carica`, `validita`, `frazionato`, `calendario`).

## Le letture che ho scelto (chiuse prima dei rendimenti)
1. **Eventi**: gli stessi 2.260 della 70 (stessa regola dei 180 giorni di borsa, stesso giorno D).
2. **Elenco per la strada B**: unione di `titoli_alpaca.csv` e `p64_elenco.csv` (per lo stesso simbolo vale la prima), tolta la borsa OTC e le righe con `WARRANT, RIGHT, UNIT, NOTE, PREFERRED, DEPOSITARY, %` nel nome (confronto in maiuscolo, «contiene»). Restano 13.086 titoli (11.240 attivi, 1.846 usciti). Le righe ARCA e BATS restano (le regole tolgono solo OTC).
3. **Pulizia**: le parole della lista fissa si tolgono ovunque (anche se sono l'unica parola); i numeri restano parole. «Una sola parola» = una sola parola dopo la pulizia; sotto 6 lettere (conta solo le lettere) nessun candidato.
4. **«Candidato unico»**: prima si tolgono i candidati (somiglianza ≥ 0,80) che non passano la finestra di volume, poi vince il candidato con la somiglianza più alta; se due o più sono pari al massimo, scartato. Un candidato al 1,00 e un altro al 0,85 → vince il primo (non è pari merito). Lettura più stretta (unico fra tutti i ≥ 0,80) non provata.
5. **Finestra «uscito»**: data di riferimento = il primo fra `25-NSE`, `15-12B`, `15-12G` della società depositato dall'evento in poi. L'ultima barra con volume > 0 (le righe con volume 0 sono già tolte dal caricatore) deve cadere fra riferimento −5 e +60 giorni di borsa (calendario dello SPY); senza modulo: fra D e D+400. «Attivo»: una barra con volume dopo D+180. Un candidato senza prezzi (3 simboli) cade.
6. **Stato**: quello dell'elenco Alpaca di oggi (`active` / `inactive`).
7. **Controllo della strada B (accordo ≥ 90%)**: si misura sugli eventi dove A e B danno un simbolo (prima dei controlli sui prezzi); accanto scrivo la quota fra gli eventi dove tutti e due i simboli passano anche i controlli a-e. Decide la prima.
8. **Strada A**: identica alla 70 (prefisso del documento, rifiuto dei prefissi dei fornitori con 5 o più società). Con la regola «solo A vale» la copertura della sola A torna a 931 = 41,2%, uguale alla 70 (controllo di coerenza).
9. **Copertura**: «simbolo valido» = resta dopo la regola A/B e tutti i controlli a-e e il frazionamento (come la 70, punto 5); denominatore = tutti gli eventi trovati. Si dà anche A da sola, B da sola, A=B.
10. **Prezzi mancanti dei candidati per nome** (192 simboli): scaricati da Alpaca (raw e all, 2015-2024, tagliati dal vault) con lo stesso metodo della 70; nessuna richiesta alla SEC. 3 simboli senza barre.
11. **Se «non misurabile»**: nessun conto; le 6 varianti si registrano come «NON MISURABILE» in `risultati/varianti.csv`. Il conto con peso `min(tetto, L/n)` non è stato scritto (non serve finché non è misurabile). Nota già valida per la 70: con il salto oltre `L/tetto` il peso resta uguale al tetto; per la 77 le regole dicono «oltre L/… non c'è limite di numero», cioè senza salto: il peso scenderebbe davvero. Lettura da confermare se la prova riparte.
12. **Esame** (se mai misurabile): N = 21 e confronti come scritti; non eseguito.

## Fatti misurati prima di ogni rendimento
Vedi `risultati/copertura.md`: copertura finale 43,5%, accordo A/B 79,2% (94,8% fra i validi): tutte e due sotto soglia.
