# Il periodo chiuso delle azioni (scritto l'11 dicembre 2026)

Allinea le azioni alle regole comuni (`REGOLE_COMUNI.md`, punto 4.3) senza cambiare le decisioni già prese dal proprietario per le azioni
(24 ottobre: «sì alle proposte del metodo», periodo chiuso da gennaio 2025 a settembre 2026; 11 dicembre: «ogni nuova idea deve vedere solo
i propri dati chiusi»). Esempio seguito: `research/VAULT.md` e `research/src/vault.py` delle crypto. Il codice è `stock/vault.py`, il
test `stock/tests/test_vault.py`.

## I periodi
* **Periodo di sviluppo**: gennaio 2016 → **31 dicembre 2024** compreso (la stessa data delle crypto, e quella già in vigore qui dal
  24 ottobre). Qui si scrivono, si calcolano e si giudicano le prove.
* **Periodo chiuso**: **2 gennaio 2025 → 30 settembre 2026**. Nessuna prova lo vede finché non ha passato l'esame sul periodo di sviluppo.
* **Giorni in avanti**: dal 1° ottobre 2026. Non si aprono: sono la misura a tavolino (misura 75, `prove/M075_giorni_nuovi.md`) e il demo.

## Le regole (dalle prove scritte dopo l'11 dicembre 2026)
1. Calcolo, varianti ed esame (`METODO.md`, sezione 1) solo sul periodo di sviluppo. Le tabelle si tagliano con `vault.taglia`; prima di
   salvare una serie, `vault.controlla_serie` (si ferma se c'è un giorno dal 2025 in poi). Anche correlazioni e miscele con le strategie in
   corso si calcolano solo sui giorni fino al 2024.
2. Le regole di ogni prova scrivono **prima del calcolo** cosa deve succedere nel periodo chiuso. Se non lo scrivono vale la regola delle
   azioni dell'11 dicembre: lo Sharpe oltre i contanti, con i costi, più alto di quello dello SPY sugli stessi giorni.
3. **L'apertura**: chi passa l'esame sul periodo di sviluppo apre il periodo chiuso **una volta, per sé** (anche se altre idee lo hanno già
   aperto: decisione dell'11 dicembre), con lo stesso codice già salvato. La sessione principale la scrive prima con
   `vault.segna_apertura("P0NN", motivo)` in `stock/vault/aperture.json`; il programma chiama `vault.deve_essere_aperto("P0NN")` prima di
   leggere i dati chiusi. I risultati vanno in file con `chiuso` nel nome.
4. Passa → revisore separato sul programma → proposta al proprietario per il demo. Non passa → bocciata; un ritocco è una prova nuova, e per
   quell'idea il periodo chiuso già visto non vale più: si giudica solo in avanti.
5. I risultati del periodo chiuso di una prova non si usano per scrivere le regole di altre (strategy-scout e strategy-researcher non
   leggono i file `*chiuso*` né `aperture.json` per le idee).
6. Un'idea con dati solo dal 2025 non ha periodo di sviluppo: si giudica solo in avanti, a tavolino, con le regole scritte prima.

## Detto onestamente
Dal 25 ottobre al 6 dicembre il periodo chiuso è già stato aperto più volte, una volta per famiglia (almeno le prove 2, 14, 15 e 66b:
`REGISTRO.md`); la miscela e la prima candela sul demo lo conoscono. Il periodo chiuso non cancella quello che sappiamo: impedisce che le
prove nuove siano tarate su quegli anni. La prova più pulita resta il demo, sui giorni che nessuno ha ancora visto.
