# Apertura del periodo chiuso per tutte le prove (decisione del proprietario del 17 dicembre 2026)

Il proprietario: «aprilo per tutte una alla volta e poi aggiorna la tabella». Prima di aprire si fissa QUI, per ogni prova, la sola
versione che si calcola sul 2025-2026: quella della tabella di `ELENCO_PROVE.md` (Sharpe più alto sul 2016-2024, scelta prima di vedere
il periodo chiuso). Stesso codice della prova, nessun ritocco. Periodo: dal 2 gennaio 2025 all'11 dicembre 2026. Ogni prova: prima
`vault.segna_apertura(n, ...)`, poi il calcolo, poi `prova_NNN/CHIUSO_2025_2026.md` e `prova_NNN/risultati/chiuso_2025_2026.csv`
(una riga: Sharpe oltre i contanti, annuo sul conto, discesa, giorni in guadagno, 2025, 2026). Le prove 40, 60 e 61 sono già aperte.

| Prova | Versione fissata (file · colonna) |
|---|---|
| 3 | rendimenti_variante_3 · netto |
| 004->039 | p4_misurato_variante3 · rendimento |
| 5 | rendimenti_variante_3 · netto |
| 006->039 | p6_misurato_W252 · mis |
| 7 | serie_v3_scritti · rendimento_netto |
| 8 | rendimenti_3_ufficiale · netto |
| 10 | serie_yahoo_2 · netto |
| 11 | serie_variante_2 · rendimento_netto |
| 12 | serie_2 · meta |
| 13 | serie_1 · netto |
| 14 | serie_variante_2 · netto |
| 15 | rendimenti_variante_2 · netto |
| 16 | serie_1 · netto |
| 17 | serie_v3_peso1_senza_leva · 0 |
| 018->039 | serie_nette · 2 tendenza K252 S21 |
| 19 | serie_nette · VWAP |
| 20 | serie_nette · CAL |
| 021->039 | serie_nette · ASIMM |
| 22 | serie_nette · RIACQUISTI |
| 23 | serie_nette · RIACQUISTI_PULITI |
| 26 | serie_nette · VENERDI |
| 27 | serie_nette · SC_13D |
| 28 | serie_nette · G miscele classi |
| 29 | serie_nette · b media dei segni |
| 031->039 | serie_nette · 1 rimbalzo K3 |
| 32 | serie_nette · A acquisti |
| 33 | serie_nette · B residuo |
| 34 | serie_nette · B premio |
| 35 | serie_nette · A IBS |
| 36 | serie_nette · V2_maggioranza_9_su_17 |
| 37 | serie_nette · 1_di_serie |
| 38 | serie_nette · 5_oversold_bounce |
| 40 | serie_nette · X2_TLT |
| 41 | serie_nette · V5_ordine_apertura_w36 |
| 42 | serie_nette · V1_media_M50 |
| 43 | serie_nette · V5_SOXL_SOXS_mensile |
| 45 | serie_nette · mensile |
| 49 | rendimenti_giornalieri · 7 |
| 50 | serie_nette · B3_VIX9D_sopra_VIX_fuori |
| 51 | serie_nette · 12_C_H10_spy |
| 53 | rendimenti_giornalieri · 8 |
| 54 | rendimenti_giornalieri · 1 |
| 55 | rendimenti_giornalieri · 1 |
| 56 | rendimenti_giornalieri · 4 |
| 57 | rendimenti_giornalieri · 4 |
| 58 | rendimenti_giornalieri · V1_SVXY_calma |
| 59 | rendimenti_giornalieri · 2 |
| 60 | rendimenti_giornalieri · V2 |
| 61 | rendimenti_giornalieri · V2_126_lunghe_e_cort |
| 62 | rendimenti_giornalieri · V2 |
| 63 | serie_4 · netto |
| 64 | rendimenti_giornalieri · V3 |
| 65 | rendimenti_giornalieri · V4_tendenza_fattori_ |
| 66 | rendimenti_giornalieri · V4 |
| 67 | rendimenti_giornalieri · V2 |
| 68 | rendimenti_giornalieri_netti · V4 |
| 69 | rendimenti_giornalieri_conto · V1 |
| 71 | rendimenti_giornalieri_conto · V2 |
| 73 | rendimenti_giornalieri · V4_quattro_fondi_gam |
| 74 | rendimenti_giornalieri_conto · V5 |
| 75 | rendimenti_giornalieri_conto · V2 |
| 76 | rendimenti_giornalieri_conto · V2 (dal 2019) |
| 77 | nessuna serie giornaliera salvata (non misurabile: simboli trovati solo per il 43,5% degli accordi, nessun rendimento calcolato) |
| 78 | rendimenti_giornalieri · V4 |
| 79 | nessuna serie giornaliera salvata (prova non eseguita: manca il dato dei simboli; ci sono solo le regole) |
| 80 | rendimenti_giornalieri · V2_solo_lunghi |
| 81 | rendimenti_giornalieri · V5 |
| 82 | rendimenti_giornalieri_conto · V4 |
| 83 | rendimenti_giornalieri_conto · V3 |
| 84 | serie_giornaliere_passate_all_esame · V5 |
| 85 | rendimenti_giornalieri_conto · V1 |
| SPY (borsa tenuta) | SPY · SPY_tenuto |

## Note del 17 dicembre (gruppo 16-29 finito)
* Il tipo delle serie in `prova_076/universo.csv` va ricontrollato per tutte prima di aggiornare la tabella: per le 20 e 28 (strategie lunghe
  sulla borsa, non in pari) «già oltre i contanti» è sbagliato; vale la lettura con i contanti tolti ogni giorno (2025-2026: 20 Sharpe 0,83,
  28 Sharpe 0,62). Stesso errore delle 63, 64, 66, 67.
* La 021->039 fa Sharpe 2,62 nel 2025-2026 contro 0,33 nel 2016-2024: da far controllare al revisore prima di qualunque promozione.
* I prezzi riscaricati oggi da Alpaca hanno un'altra base di aggiustamento: sul 2016-2024 le serie rifatte hanno correlazione 0,984-0,9996
  con quelle salvate.
* Gruppo 1, 2, 46, 47, 76-85 finito: la 81 è aperta ma non calcolata (FRED non risponde), come 53 e 56; la 84 nel 2025-2026 ha 13 notti:
  «non misurabile»; la 85 si ferma al 30 novembre 2026 (va bene così); 46 e 47 hanno solo il 2025 (il dato finisce a dicembre 2025);
  la 76 si rifà dopo la correzione dei tipi.
* Controllo dei tipi fatto (17 dicembre, `ELENCO_PROVE.md`, nota «Controllo dei tipi»): 20 e 28 rifatte come C0 (anche nel csv del periodo chiuso, la E resta accanto),
  54 e 57 come E (solo in giornata) anche sul 2016-2024; aggiunte le righe chiuse di 40, 60 (V2, calcolata ora con lo stesso codice) e 61 (gamba della V2).
  Promosse con la regola del 17 dicembre: 13, 20, 50.

## Prove dalla 86 alla 96 (fissate il 17 dicembre, sera, PRIMA di aprire)
Regola del 17 dicembre (`stock/STATO.md`): il periodo chiuso si apre una volta per ogni prova, sulla versione migliore del 2016-2024 fissata
prima; si promuove se lo Sharpe oltre i contanti batte quello dello SPY in tutti e due i periodi e il rendimento è positivo in tutti e due.
Lo sconto per il numero di versioni resta nell'esame (decisione del 17/12), ma non entra nella regola di promozione: per questo la 88 si apre
(prima, per errore, era scritto che restava chiusa).
* 88: V3 (IEF negli ultimi 3 giorni del mese), tipo E.
* 89: V2 (QQQ, area di rumore), tipo E.
* 91: V1 (colleghi del settore, verso «con», soglia 5%, SIC a 3 cifre, uscita prima dei conti del collega), tipo E.
* 96: V4 (soglia di volatilità senza modello), tipo C0.
* Non si aprono le prove sotto lo SPY anche nel 2016-2024 (86, 87, 90, 92, 93, 94, 95): non potrebbero essere promosse.

## Prove dalla 97 alla 110 (fissate il 19 dicembre, PRIMA di aprire)
Stessa regola del 17 dicembre. Le prove 97-107 e la 110 non si aprono: la loro versione migliore sta sotto lo SPY nel 2016-2024 (o non ha
una serie: 97 e 100 bocciate dai costi, 107 ferma per i dati), quindi non potrebbero essere promosse. Si aprono:
* 108: V6 (SPY se lo SPY sta sopra la media a 200 giorni, contanti sotto, senza leva), Sharpe oltre i contanti 0,77 contro 0,73 dello SPY
  nel 2016-2024, tipo C0 (contanti dentro, tolti ogni giorno). Nota: è la versione senza leva, cioè la tendenza classica.
* 109: V3 (raggruppamenti venduti allo scoperto, tenuti 126 giorni, coperti con lo SPY), Sharpe oltre i contanti 0,89 contro 0,75 dello SPY
  nel calcolo della prova, tipo sul conto con i contanti dentro. Prima del paper, se promossa, va dal revisore delle prove (discesa -61%,
  tre corti con perdite di 2,5-3,2 volte la posizione da verificare, titoli ritirati mancanti).
* 113 (fissata il 19 dicembre, pomeriggio, PRIMA di aprire): V6 «tre luci» (quota di SPY = segnali spenti su 3: MOVE sopra l'80° percentile,
  volatilità a 21 giorni dello SPY sopra l'80° percentile, SPY sotto la media a 200 giorni; ordine all'apertura di t+2), Sharpe oltre i contanti
  0,92 contro 0,73 dello SPY nel 2016-2024, tipo C0 (contanti dentro sulla parte non investita, tolti ogni giorno).
* 116 (fissata il 20 dicembre, PRIMA di aprire): V5 «quota dosata» (SPY al 125% se non G20 e D50, al 50% se G20, al 100% altrimenti; prestito
  3% sulla parte oltre il 100%; ordine all'apertura di t+2), Sharpe oltre i contanti 0,79 contro 0,75 dello SPY sugli stessi giorni nel
  2016-2024, tipo C0 (sul conto, contanti tolti ogni giorno).
* 121 (fissata il 21 dicembre, PRIMA di guardare il 2025-2026 delle varianti nuove): con l'obiettivo del proprietario del 21/12 (rendimento più alto dello SPY), la versione è quella col rendimento più alto fra le celle che passano il criterio del proprietario e reggono il controllo contro il caso (≥ 0,80): **34 con SSO al posto dello SPY (V5)**, 31,0% l'anno e −32% nel 2016-2024 (SPY 14,4% e −34%), contro il caso 1,00. Il segnale della 34 ha già il periodo chiuso aperto: il 2025-2026 di questa versione non è una prova pulita (solo il cambio di strumento è nuovo).
* 125 (fissata nelle regole prima del calcolo, `prova_125/REGOLE.md`): la variante con l'annuo più alto fra quelle che passano il criterio del proprietario nel 2016-2024; è risultata la V2 (SPY, pavimento 80% del primo giorno dell'anno, moltiplicatore 6, leva al massimo 2), tipo C0. Esito: 3,0% l'anno contro 10,8% dello SPY.
* 123 (fissata nelle regole prima del calcolo, `prova_123/REGOLE.md`): la variante con l'annuo più alto fra quelle che passano il criterio del proprietario nel 2016-2024; è risultata la V6 (UPRO 55% con la tendenza dello SPY, il resto in contanti). Esito: 5,7% l'anno contro 11,1% dello SPY.
* 142 (scritto il 22 dicembre, PRIMA dell'apertura): aperta per decisione del proprietario del 22/12 («Apri periodo chiuso 142») **come eccezione**, perché la V3 non passa il suo criterio nel 2016-2024 (discesa −48,5% contro −33,7% dello SPY). Solo V3 (SPY 50% + base 50%), fissata in `prova_142/REGOLE.md`; le altre varianti restano chiuse. Stesso codice, conto continuo dal 2012 tagliato al 2/1/2025-11/12/2026, come le fette dello sviluppo. **Regge** solo se sono vere tutte e tre: (1) rendimento annuo del conto sopra lo SPY; (2) Sharpe oltre i contanti sopra lo SPY e almeno 0,73 (metà di 1,47, regola di `VAULT.md`); (3) discesa non oltre −72,7% (1,5 volte lo sviluppo, regola di `VAULT.md`). Accanto, senza peso sull'esito: il criterio sulla discesa del proprietario, i due anni, i fondi tenuti, il controllo a blocchi rimescolati. Se regge: paper a tavolino, non demo. Se non regge: chiusa, nessun ritocco e nessun'altra variante aperta.
  Esito della 142 (22 dicembre): **non regge**, condizioni 1 e 2 mancate. 10,1% l'anno contro 11,1% dello SPY, Sharpe 0,34 contro 0,46, discesa −34,6% contro −18,8% (`prova_142/CHIUSO_2025_2026.md`). Chiusa.

* 153 (scritto il 23 dicembre, PRIMA dell'apertura): V1 passa il criterio del proprietario e la lettura scritta nelle regole, revisore PASS (`revisioni/2026-12-23-prova-153.md`). Si apre una volta, solo V1, stesso codice, conto continuo tagliato al 2/1/2025-11/12/2026 (dicembre 2026 escluso: mese non finito). **Non è una conferma pulita**: il segnale nel 2025-2026 è già stato visto con la 88 (IEF +5,0% l'anno sul conto), quindi un esito buono non aggiunge prove, uno cattivo ferma la promozione. **Regge** solo se il conto rende più dello SPY, con discesa non peggiore, e la parte aggiunta è positiva. Accanto la versione pratica P (IEF 95%, interessi dal regolamento), consigliata dal revisore: se la V1 regge, nel paper va la P, perché sta sotto il limite di leva 2 di Alpaca. La conferma vera è solo in avanti, dal 28 dicembre 2026.
  Esito della 153 (23 dicembre): **regge di un soffio**. V1 11,6% l'anno contro 11,1%, discesa −17,5% contro −18,8%, parte aggiunta +0,39 punti l'anno; P 11,3%, +0,19. 2025 +20,3% contro +17,7%, 2026 +2,8% contro +4,2% (`prova_153/risultati/chiuso_2025_2026.json`). Va nel paper la P; per il demo decide il proprietario, dopo qualche mese di paper.

## Prove 160 e 161 (24 dicembre 2026, opzioni sullo SPY): aperte dalla sessione con le parole del proprietario del 24/12
Versioni fissate prima di aprire (scarto 0,01 $): **160** V0 `IC|10:30|k1.0|stop2.0|presa0.5` (sviluppo −12,0 $ al giorno), V1 `CS|9:45|k1.3|stopNone|presaNone` (+4,4 $, t 1,19, 86% giorni
buoni). **161** V0 `IC|k1.0|ali10|esce10:00` (−13,6 $), V1 `PS|k0|ali5|esce15:50` (+27,4 $, t 1,17, 70%). Lettura: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`: tutti e due gli
anni in guadagno, sopra gli interessi, giorni buoni al massimo 5 punti sotto lo sviluppo. Nello sviluppo nessuna delle quattro passa la lettura (mesi buoni sotto 75%): l'apertura serve a sapere
se la famiglia merita altro lavoro, non a promuovere.

## Prova 172 (24 dicembre 2026, la notte fra azioni alle aste): aperta dalla sessione con le parole del proprietario del 24/12
Versione fissata prima di aprire: segnale **A** (posto di «oggi» più posto della notte a 252 sedute), 25 titoli per lato, niente vendite allo scoperto sotto −7%, decisione alle 15:45, aste ufficiali. Sviluppo (28/11/2016-31/12/2024): 19,5% l'anno oltre gli interessi a leva 1, Sharpe 2,48, t 7,0, giorni buoni 57,6%,
mesi 69,4%, discesa −6,7%, ogni anno in guadagno (2019 +0,4%). Lettura scritta nelle regole: in guadagno in tutti e due gli anni, t almeno 1,5, giorni buoni almeno 52,6%; a leva 2 più dello SPY degli stessi giorni con discesa non superiore. **Non del tutto pulito**: la 13 (metà del segnale) è già stata vista nel 2025-2026
(23,5% l'anno); «oggi» mai.

## Prova 175 (24 dicembre 2026, segnale semplice più alberi): aperta dalla sessione con le parole del proprietario del 24/12
Versione fissata prima: **A+T5**, 25 per lato. Sviluppo 2018-2024: 22,7% l'anno oltre gli interessi, Sharpe 2,63, t 6,9, giorni buoni 57,9%, mesi 72,6%, discesa −6,9%, ogni anno in guadagno (minimo 2019 +4,3%). Lettura: come la 172 (tutti e due gli anni in guadagno, t almeno 1,5, giorni buoni almeno 52,9%). **Non pulito per intero**: il segnale A
è già stato letto oggi con la 172 (metà del punteggio) e ha dato 0,47 di Sharpe; il modello no.

## Prova 176 (24 dicembre 2026, il modello T5 su titoli mai guardati, dal 501 al 1.500): aperta dalla sessione con le parole del proprietario del 24/12
Versione fissata prima: **T5 della 175, senza riaddestrarlo**, 25 per lato. Sviluppo 2018-2024 letto prima di aprire: 18,6% l'anno oltre gli interessi, Sharpe 2,31, t 6,1, 7 anni su 7 in guadagno (minimo 2019 +3,7%): la parte di sviluppo del controllo è passata (t almeno 3, almeno 6 anni su 7). **Lettura nel 2025-2026**: in guadagno in tutti e
due gli anni con t almeno 1. Pulito: questi titoli non sono mai stati guardati nel 2025-2026 da nessuna prova con questi segnali.

## Prova 176, versione V2 (24 dicembre 2026, 08:46 UTC): lettura scritta prima di calcolarla sul 2025-2026
V2 era dichiarata nelle regole della 176 prima di ogni calcolo («T5 riaddestrato sui 1.500 insieme e applicato a tutti i 1.500, 25 per lato»). Sullo sviluppo (2018-2023, il 2024 ancora in calcolo) fa 38,3% l'anno oltre gli interessi, Sharpe 3,80, 62,5% di giorni e 88,9% di mesi in guadagno, tutti gli anni sopra il 14%.
**Lettura**: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`: sviluppo con almeno 60% di giorni e 75% di mesi in guadagno e ogni anno positivo; 2025-2026 tutti e due gli anni in guadagno, sopra gli interessi, giorni buoni al massimo 5 punti sotto lo sviluppo; poi il revisore. **Non pulito del tutto**: sul 2025-2026 si sono già letti
i due gruppi di titoli con il modello allenato solo sui grandi (tutti e due in guadagno); questa miscela e questo addestramento no. Nessuna altra versione si leggerà.
**Aggiunta alla lettura della V2 prima di calcolarla sul 2025-2026 (24/12, 09:03 UTC)**: su richiesta del revisore (rapporto della 176) i dati d'ingresso dei 500 grandi sono stati rifatti con il fattore giusto e tutti i modelli riaddestrati; il numero principale è quello **con i soli corti che oggi si possono fare** (elenco Alpaca del 24/12). Sviluppo 2018-2024 rifatto:
32,8% l'anno oltre gli interessi, Sharpe 3,32, t 8,8, **60,3% di giorni e 78,6% di mesi in guadagno**, tutti gli anni fra +10,0% e +90,0%, discesa −8,4%: la parte di sviluppo della definizione di «vincente» è superata (di poco sui giorni). Per il 2025-2026 servono: due anni in guadagno, giorni buoni almeno 55,3%.
