# Prova 163: interessi più una piccola quota di rischio (regole scritte prima del calcolo, 24/12/2026)

**Domanda**: quanti giorni in guadagno si possono avere, e quanto costa ogni punto in più di rendimento? **Perché funziona**: gli interessi sono un guadagno quasi certo ogni
giorno; sopra si aggiunge poco rischio, da fonti diverse che non si muovono insieme.
## Parte A: la base
Fondi quotati che rendono interessi, prezzi Yahoo aggiustati (dividendi compresi), dalla nascita al 31/12/2024: BIL, SHV, SGOV, USFR, TFLO, MINT, ICSH, GSY, JPST, PULS, VNLA, FLOT, JAAA, ICLO,
BKLN, SRLN, e fondi «neutrali» quotati: MNA, ARB, QAI, BTAL, DBMF. Per ognuno: rendimento annuo, giorni sopra zero, settimane, mesi, giorno peggiore, discesa peggiore, anni negativi.
**Base scelta** (regola fissata prima): fra quelli con almeno 3 anni di sviluppo, giorni sopra zero almeno 80 su 100 e discesa peggiore entro −2%, quello che rende di più; per gli anni prima della sua
nascita si usa BIL.
## Parte B: la quota di rischio
Fonti, tutte con numeri confermati dal revisore e in paper o in demo, versioni di sempre a leva 1, rendimento meno i contanti: 13, 20, 50, 88, 96, 116 (serie salvate dalle prove). La 56 è fuori (bocciata);
la 153 usa lo stesso segnale della 88. Pesi: a inizio mese, ognuna in proporzione inversa alla sua oscillazione delle 252 sedute prima (minimo 126; una fonte senza storia aspetta), poi tutto moltiplicato
perché l'oscillazione della somma nelle 252 sedute prima valga il traguardo: 0,25% 0,5% 1% 2% 4% 8% 12% l'anno. Peso lordo massimo di ogni fonte 1, somma massima 2 (limite di prestito).
Totale = base + somma dei pesi × fonti; interessi del prestito sulla parte oltre il conto: contanti + 1,5 punti. Seconda lettura senza la 13 (non si può eseguire con 10.000 $: vedi capitale).
Periodo: 3/1/2017-31/12/2024 (nel 2016 mancano le 252 sedute). **Versione fissata V0**: traguardo 2%. **V1**: il traguardo più alto che nello sviluppo ha ancora almeno 60 giorni buoni su 100 e 75 mesi buoni su 100.
**Periodo chiuso**: le serie 2025-2026 di queste fonti sono già state viste (non pulito); si riporta e lo si dice. La base scelta si legge una volta sul 2025-2026.
