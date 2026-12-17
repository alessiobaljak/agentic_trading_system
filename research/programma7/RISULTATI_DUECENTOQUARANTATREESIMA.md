# Risultati della prova 243: tutte le combinazioni ordinate per guadagno con lo stesso rischio di F5

## Riepilogo
* **Non promettente.** La correzione (500 giri, seme 243, ricerca intera rifatta in ogni giro) dà probabilità di caso **0,776** (serve sotto 0,05). Per tipo: coppie 0,726, terne 0,824, grande 0,166.
* Ammesse (discesa non più profonda di F5 e nessun anno negativo) su 4.409.661 combinazioni: **23.395 coppie** (con 3 quote), **884.363 terne**, e la combinazione grande.
* In cima ci sono combinazioni con **più leva**, non idee nuove: la migliore terna e la migliore coppia sono fatte di F5/G1 a leva 400% (prove 174 B e 158 B) accanto a strategie vicine a F5 (206 B, 223 A) e a due strategie 1:1:1 (149 BNB, DOGE, MATIC, che da sole sono bocciate). Il vantaggio che sembra enorme (composto 4.661% contro 911%) è dentro il rumore delle 4,4 milioni di prove.
* Sulla scelta del 2021-2022 vista sul 2023-2024 nessuna delle tre passa (discesa più profonda di F5).

## La prova come è scritta (citata, non riformulata) e scala di tempo
`research/programma7/DUECENTOQUARANTATREESIMA.md` (commit 778eb2c): «Ammesse solo le combinazioni con la discesa più grande (sulle settimane) non più profonda di quella di F5 da sola sullo stesso periodo e nessun anno negativo. Fra le ammesse, si ordina per rendimento composto annuo (2021-2024)»; grande: «si aggiunge ogni volta la strategia che alza di più il rendimento composto annuo della media a quote uguali restando ammessa; ci si ferma quando nessuna lo alza di almeno 1 punto l'anno, o a 10 strategie»; correzione: «la statistica è la differenza di rendimento medio settimanale fra la combinazione e F5; in ogni giro si rifà tutta la ricerca, compresa la regola delle ammesse e la combinazione grande». Settimanale, 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024. Periodo chiuso non aperto.

## Implementazione (file, commit)
`research/programma7/duecentoquarantatreesima.py`; importa da `duecentoquarantesima.py` (240, non modificato) `carica`, `riga`, `conferma`, `blocchi`. Non committato. Biblioteca: le stesse 296 strategie della 240 (nel frattempo `serie_nuove()` ha preso anche «241 B»: l'ho esclusa per tenere la stessa biblioteca, come detto). Il giro di correzione, per essere veloce, ordina le combinazioni per la differenza di media (ricentrata) e prende la prima ammessa nel campione ricampionato: è il massimo esatto, non un'approssimazione. Il totale è 1.712 secondi, quasi tutti per l'esame in vigore (21 chiamate); i 500 giri 1,5 minuti.

## Varianti provate (numero totale, elenco, percorso del registro)
7 righe in `research/trials/duecentoquarantatreesima.csv`: coppie ammesse, terne ammesse, grande, correzione, scelta 2021-22 per coppia, terna, grande.

## Risultati
Riferimenti 2021-2024: F5 composto annuo 78,3% (911% in 4 anni), discesa -26,9%, Sharpe 2,03; F5 e G11 metà e metà annuo 79,9% (947%), discesa -26,4%, Sharpe 2,16.

| tipo | combinazione | annuo | composto 4 anni | discesa | Sharpe | corr. con F5 |
| coppia 1 | 149 BNBUSDT_1d_A + 158 B (30/70) | 162,7% | 4.661% | -25,6% | 2,23 | 0,59 |
| coppia 2 | 174 B + 206 B (70/30) | 149,8% | 3.792% | -25,7% | 2,19 | 0,83 |
| terna 1 | 149 BNBUSDT_1d_A + 158 B + 174 B | 167,3% | 5.002% | -25,5% | 2,37 | 0,62 |
| grande | F5 + 223 A + 149 BNB 1d A + 174 B + 158 B + 149 DOGE 1d A + 149 MATIC 1d B (7, si ferma: nessuna alza di 1 punto) | 171,3% | 5.317% | -24,3% | 2,12 | 0,42 |

Classifiche di 50 in `classifica_coppie.csv`, `classifica_terne.csv`; passi della grande in `combinazione_grande_passi.csv`. Rispetto a F5: più guadagno e discesa un po' meno profonda; Sharpe più alto di F5 (2,03) per la coppia 1 e la terna (2,23 e 2,37), di poco sopra F5 e G11 (2,16); la grande 2,12 è sotto F5 e G11.

**Correzione**: differenza di media settimanale osservata (coppie 0,88 punti percentuali a settimana, terne 0,89, grande 0,96) contro il massimo dei 500 giri (mediano 1,3-1,4 pp): p 0,776. Nemmeno la grande da sola (0,166) passerebbe.

**Scelta sul 2021-2022 vista sul 2023-2024** (F5 2023-24: composto 143%, discesa -26,9%; F5 e G11: 104%, -26,4%):
* coppia 149 MATIC 1d B + 174 A: composto 148%, discesa -41,2%: batte F5 sul rendimento, non sulla discesa. No.
* terna 110 SS + 149 MATIC 1d B + 174 B: composto 101%, discesa -33,5%. No.
* grande F5 + 223 A + 158 B + 174 B + 149 MATIC 1d B: composto 207%, discesa -36,7%. No (la discesa è più profonda).
Nessuna passa contro F5 né contro F5 e G11.

**Regola delle compagne** (prime 10 coppie, 10 terne, grande): **nessuna** la passa (Sharpe sopra F5 di almeno 0,10 e meglio di F5 + 20% Bitcoin, discesa non più profonda: lo Sharpe di F5 + 20% Bitcoin, 2,19, non è battuto da quasi nessuna). Esame in vigore (solo da mostrare): 18 su 21 «PROMETTENTE»; non PROMETTENTE: coppie 5 e 6 (0,79 e 0,80 di probabilità, sotto lo 0,80) e la grande (t robusto 2,90).
**Conferma 2025-2026 (debole)**, solo per le combinazioni di sole prove prima della 184: 11 delle 21; il composto del 2025-2026 supera F5 (85%) in 9 di 11 (per esempio coppia 1: +308% con discesa -28,5%, terna 1: +231%, discesa -29,4%), ma **nessuna** ha la discesa non più profonda di F5 (-23,0%): `conf_meglio_di_F5` è falso per tutte. Il 2025-2026 conta poco (già visto da quelle prove).

**Si può fare davvero?** Le leve alte (158 B = G1 ×2 a 400%, 174 B = F5 ×2 a 400%, 206 B, 223 A) sono prove sul passato con lo stop del conto vero: non girano nel paper (il paper è al 300%, e il limite del conto vero è 300%: sono sopra i limiti decisi il 7 dicembre). 149 BNB/DOGE/MATIC 1d sono prove 1:1:1 (0 su 60 passano l'esame, come strategie sole non sono accese). 110 SS sono opzioni vendute stimate (approssimazione). Nella grande solo F5 è in paper; le altre sei no. **Nessuna delle combinazioni si fa con le strategie accese oggi.** I dati in avanti non li ho controllati strategia per strategia.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per annuo: la grande (171,3%), poi la terna 1 (167,3%), poi la coppia 1 (162,7%). Le prime 10 coppie e terne sono quasi la stessa idea (149 BNB 1d A con una variante di F5/G1 a leva 400%): scendere nelle classifiche toglie poco (coppia 10: 137,6%), segno che non c'è un punto stretto ma una regione di leva alta.

## Anomalie e possibili errori di motore o dati
* L'ammissione è fatta sulla discesa **di F5 a 200%/300% sulle settimane**: una strategia con più leva, che ha più discesa a parità di idee, non entra; quelle che entrano hanno una discesa simile solo perché la parte non-F5 la riduce. Non è un errore.
* «149 BNBUSDT_1d_A» ha 208 righe: nessun valore mancante (le mancanti riguardano APT e MATIC, non in cima). Nessun errore di motore o dati trovato.
* Nel ricampionamento «nessun anno negativo» è valutato sugli anni delle posizioni (le prime 52 settimane = 2021, e così via), perché le settimane ricampionate non hanno più il loro anno.

## Varianti non previste che proporrei (non eseguite)
* Riclassificare le stesse combinazioni dopo aver tolto le prove a leva più alta del 300% (158 B, 174 B, 206 B...), per vedere cosa resta a parità di leva (la richiesta del proprietario sulle strategie «come F5»).
* Una correzione ristretta alla famiglia «F5 con una compagna» (poche centinaia di combinazioni): prova nuova con regole scritte prima.

## Domande aperte
* Statistica del Reality Check: «differenza di rendimento medio settimanale» osservata come il **massimo** su tutte le ammesse (non la media della migliore per composto), ricentrata sulla media della combinazione; la migliore per composto annuo e quella per differenza di media coincidono quasi sempre, ma non sono dichiarate uguali. Entrambe sono molto lontane da 0,05.
* «Nessun anno negativo» nei giri: valutato sulle posizioni del campione ricampionato (vedi sopra). Altre letture (l'anno della settimana pescata) non cambiano il verdetto, ma non le ho calcolate.
* Il 2025-2026 della conferma: F5 e G11 50/50 come confronto, come nella 240.
* Se si vuole un confronto che tolga la leva, bisogna scrivere le regole di una prova nuova (sopra).
