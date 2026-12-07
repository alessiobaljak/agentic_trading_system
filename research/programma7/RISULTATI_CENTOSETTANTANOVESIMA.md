# Risultati della prova 179 (G1 e F5 corrette sulle loro perdite)

## Riepilogo
* Parità riuscita (spese a limite e serie contro i file committati, entro 1e-12) al secondo tentativo; il primo fallì (vedi Anomalie) ed è nel registro.
* Sei serie calcolate. **Esame in vigore** (serie intere 2021-2026): G1 A non promettente (0,78), G1 B non promettente (0,63; 2023 negativo), G1 C non promettente (0,62; 2022 negativo), **F5 A promettente (0,841, t 4,02)**, **F5 B promettente (0,828, t 3,96)**, F5 C non promettente (0,73).
* **Confronto con l'originale sul periodo di prova (2024-oggi): nessuna delle sei passa** (Sharpe sempre sotto l'originale, t della differenza negativo, mai 2 anni su 3). Quindi: «non migliora l'originale».
* Sei varianti provate; il conto delle prove conta le 6 serie.

## La prova come è scritta (citata) e scala di tempo
Regole: `research/programma7/CENTOSETTANTANOVESIMA.md` (commit 951e3f31). «A solo correzione 1 (copertura). B solo correzione 2 (uscita dentro il periodo). C tutte e due.» Scala: G1 giornaliera (decisione 00:00 UTC), F5 settimanale (lunedì). Periodo dei calcoli 4 gennaio 2021 - 29 novembre 2026 (G1 2.156 giorni, F5 308 settimane); periodo di prova dal 1° gennaio 2024 (G1 1.064 giorni, F5 152 settimane).

## Implementazione (file, commit)
`research/programma7/centosettantanovesima.py` (non committato da me; HEAD durante la corsa 065efec4, regole 951e3f31). Riusa `centosettantaquattresima.contesto`, la preparazione di G1 di `capitale_finale.g1_serie`, `cinquantaseiesima` (formule dei costi a limite, riscritte in tabella per moneta e giorno: uguali all'originale a 1e-17), `misure_g1/perdite_g1_f5.scomponi` e `perdite_famiglie.tabella`. Nessun motore modificato. Serie e tabelle in `research/programma7/risultati_centosettantanovesima/` (`risultati.json`, `esame.json`, `parita.json`, `periodi_*`, `uscite_*`, `s_*`, `PER_IL_PROPRIETARIO.md`). Seme 179.

## Varianti provate
Sei (G1 A, B, C; F5 A, B, C) più parità e due riferimenti (originali). Registro: `research/trials/centosettantanovesima.csv` (11 righe, compreso il primo tentativo di parità fallito).

## Risultati
Periodo di prova (Sharpe su 52 settimane; spese = punti all'anno; capitale finale da 1.000):

| serie | Sharpe | annuo | discesa | capitale | spese | 2024 / 2025 / 2026 parz. |
|---|---|---|---|---|---|---|
| G1 originale | 2,39 | +76,3% | -16,5% | 5.218,56 | 6,9 | +93 / +103 / +33 |
| G1 A | 2,11 | +68,4% | -17,1% | 4.560,95 | 6,8 | +99 / +76 / +30 |
| G1 B | 2,32 | +70,9% | -18,1% | 4.767,74 | 8,2 | +101 / +102 / +17 |
| G1 C | 2,04 | +63,4% | -15,6% | 4.180,01 | 8,0 | +107 / +75 / +15 |
| F5 originale | 2,08 | +70,5% | -20,1% | 4.731,30 | 3,5 | +89 / +62 / +54 |
| F5 A | 1,87 | +61,0% | -19,0% | 4.004,73 | 3,4 | +86 / +45 / +48 |
| F5 B | 1,99 | +60,8% | -21,1% | 3.991,03 | 3,7 | +112 / +43 / +31 |
| F5 C | 1,68 | +51,7% | -21,1% | 3.368,15 | 3,6 | +105 / +29 / +27 |

Periodo intero (informazione): G1 orig 1,99, 20.405,32 (discesa -28,8%); A 1,97, 20.689,98 (-20,3%); B 1,76, 14.671,32 (-25,6%); C 1,74, 15.268,87 (-20,1%). F5 orig 2,07, 27.304,64 (-26,7%); A 2,07, 25.613,36 (-19,0%); B 2,05, 23.821,84 (-23,8%); C 1,89, 21.181,54 (-21,1%).

Confronto (criteri a-e, periodo di prova): t della differenza G1 A -0,60, B -0,83, C -0,89; F5 A -0,81, B -0,90, C -1,06. Criterio b (discesa non peggiore) vero solo per G1 C e F5 A; d (annuo non oltre 3 punti sotto) falso in tutte (differenze da -5 a -19 punti); e: al massimo 1 anno su 3 (2024). Nessuna passa.

Esame in vigore (intero): probabilità e t robusto: G1 A 0,78 / 3,64; B 0,63 / 3,39; C 0,62 / 3,28; F5 A 0,841 / 4,02; B 0,828 / 3,96; C 0,73 / 3,47. Regola fino al 27 novembre e 13 ritardi: in `esame.json` (non ufficiali).

Perdite, periodo di prova (periodi in perdita, somma in punti): G1 orig 474 su 1.064, 439; A 493, 404; B 491, 423; C 497, 400. F5 orig 56 su 152, 150; A 61, 144; B 59, 147; C 65, 148. Famiglie (punti di perdita, prova) G1 orig: B rimbalzo 274, D calo 120, A moneta sola 38; con A: B 169 ma D 194 (la perdita si sposta dal rimbalzo al calo); con B: A 28, B 266, D 122. F5 orig: B 79, D 59, A 11; con A: B 54, D 79; con B: A 0 (le uscite tolgono la famiglia A, 11 contro 0, e ne compaiono 4 della famiglia C). Le somme delle perdite scendono poco (G1 -9% con C) ma si perde anche più guadagno.
Uscite (G1 B, prova): 1.486 uscite, 637 hanno risparmiato, 849 hanno rinunciato a un ritorno (la moneta tornava sotto il prezzo di uscita), 128 chiudevano sotto l'apertura; guadagno lordo -5,0 punti, costo 3,0, **netto -8,0 punti**. F5 B (prova): 279 uscite, 103 risparmiato, 176 rinunciato; netto -18,2 punti. Intero: G1 -28,8, F5 -10,5.
Valore di s: G1 medio 0,884 (31% del tempo a 0,8; praticamente mai a 1,25), prova 0,870 (39% a 0,8); F5 medio 0,882 (34% a 0,8), prova 0,867 (43%). Il rapporto stimato è quasi sempre sotto 1: il lato comprato si muove meno del venduto, quindi la copertura alza il peso comprato: guadagna nei rimbalzi, perde nei cali (famiglia D).
C = A + B? Differenza di netto dall'originale (punti, prova): G1 A -14,7, B -9,8, C -23,6 (sovrapposizione +0,8); F5 A -17,0, B -18,9, C -35,1 (+0,8). Intero: G1 A -1,4, B -33,6, C -31,5; F5 A -7,9, B -15,7, C -25,3.

Controllo contro il caso (200 casi, seme 179, sharpe del periodo di prova): G1 A reale 2,11, casuali 25-50-75-95 percentile 2,04-2,12-2,25-2,38 (sotto il 75°: la copertura non dice niente più della leva media); F5 A 1,87 contro 1,83-1,93-2,01-2,11 (sotto il 75°). Uscite a caso (stesse per numero, periodo e ora): G1 B 2,32 contro 2,25-2,32-2,39-2,48 (49% dei casuali sotto); F5 B 1,99 contro 2,01-2,08-2,19-2,33 (reale al 17° percentile). L'uscita sul venduto non dice nulla più di un'uscita qualsiasi.

## Variante migliore e sensibilità
Nel confronto con l'originale nessuna variante è migliore dell'originale. La meno peggio per Sharpe è G1 B (2,32 contro 2,39), per discesa G1 C (-15,6% contro -16,5%, ma Sharpe 2,04). Le varianti vicine (A, B, C della stessa strategia) danno sempre meno dell'originale: stesso esito su tutte e sei, quindi non dipende dalla variante scelta. Sull'esame in vigore solo F5 A e F5 B superano, ma stanno nella famiglia di F5 (correlazione quasi 1).

## Anomalie e possibili errori di motore o dati
* Primo tentativo di parità fallito su F5 (differenza 2,2e-3 nella prima settimana, 4 gennaio 2021): l'originale parte dalla prima riga del pannello e porta le posizioni dalla settimana prima; il mio codice partiva da zero. Corretto nel mio codice (stato di partenza preso dalle righe prima), poi parità riuscita (G1 5e-16, F5 1e-16; spese a limite contro l'originale 5e-18). Il motore non è stato toccato. Il fallimento è nella riga 0 del registro.
* G1: la serie di riferimento è il file `giorni_G1_G1.csv.gz` (non la 158; il motivo è già in `capitale_finale`). Le righe del file sono 2.155 giorni di rendimento da 2.156 capitali.
* Ordini senza candele a 1 ora (spese al costo a mercato, come l'originale): G1 616 su 120.244, F5 83 su 19.553.
* L'uscita a prezzo esatto +15% / +40% (stop senza slittamento oltre lo scarto fisso) è ottimista in rialzi veloci; non cambia l'esito (già negativo).
* Neutre G1N/F5N (controllo descrittivo): non fatto (vedi Domande aperte).
* Il codice non è committato.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte. Le uscite sul venduto nei rialzi non battono il caso e la copertura sposta solo le perdite dal rimbalzo al calo: la strada «correggere le perdite» sembra già chiusa su queste due leve (come le prove 152 e 156). Se mai, una copertura con `s` simmetrico (limiti ≥ 0,8) non cambia la lettura: il rapporto sta quasi sempre sul limite basso.

## Domande aperte (letture delle regole che ho dovuto scegliere)
1. «Giorni validi» (almeno 60): giorno in cui entrambi i panieri hanno almeno una moneta con rendimento noto; cov e var sui soli giorni validi, con la moneta senza dato a 0 dentro quel giorno. Nessun periodo è mai sceso sotto 60 (quota 0%).
2. Pesi finali: moltiplicati per 2/(1+s) (comprato) e 2s/(1+s) (venduto) sui pesi di partenza (le somme dei due lati sono 1 e 1 in tutti i periodi con posizioni, verificato).
3. Funding della moneta uscita: ore dalla 0 alla dell'uscita comprese ((ora+1)/24 per G1, (ora+1)/168 per F5), come il codice dello stop del conto vero.
4. Scatto: massimo dell'ora strettamente sopra 1,15 (1,40) volte l'apertura dell'ora 0; prezzo = massimo fra soglia e apertura dell'ora. Monete senza candele a 1 ora: nessuna uscita.
5. Costo dell'uscita: |peso| per il prezzo di uscita per (0,05% + scarto della moneta); la moneta uscita ha deriva zero e rientra con le spese su tutto il peso.
6. Controllo contro il caso, uscite: «soglia uguale» non è applicabile a una moneta a caso; ho usato stessa ora di uscita, moneta a caso fra quelle in portafoglio (comprate o vendute), prezzo all'apertura di quell'ora. Controllo della copertura: 200 permutazioni di `s` fra tutti i periodi; confronto sullo Sharpe del periodo di prova (non detto nelle regole).
7. Le neutre (prove 88 e 86) non le ho confrontate: i file esistenti hanno fine e costi diversi e non è chiaro quale sia la serie giusta. Dimmi quale file usare se serve.
8. Esame in vigore con il nome della serie «179 G1 A» ecc. Il numero di «famiglie» nel mazzo comprende già le sei serie.

## Testo proposto per la riga 179
| 179 | **G1 e F5 corrette sulle loro perdite** (A copertura fra i panieri, B uscita dentro il periodo della moneta venduta oltre +15% al giorno o +40% a settimana, C tutte e due) | 6 | non migliora l'originale | Esame in vigore: F5 A 0,841 e F5 B 0,828 promettenti, le altre quattro no; confronto sul 2024-novembre 2026: nessuna delle sei passa (Sharpe più basso, t della differenza negativo, annuo da -5 a -19 punti); da 1.000: G1 5.218 originale contro 4.561 (A), 4.768 (B), 4.180 (C); F5 4.731 contro 4.005, 3.991, 3.368; le uscite sul venduto valgono meno di uscite a caso, la copertura sposta le perdite dal rimbalzo al calo |
