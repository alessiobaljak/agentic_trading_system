# Programma «in guadagno ogni giorno» (24 dicembre 2026, chiesto dal proprietario)

**La richiesta** (24/12): lavorare almeno 5 ore di fila per trovare «una strategia che sia in profitto ogni giorno anche di poco», considerando
capitale iniziale, leva, stop e presa di profitto, con indicatori o qualsiasi altra strategia; «se devi aprire il vault 2025 e 2026 fallo da solo»;
se dopo 5 ore non c'è niente, rimettere in discussione tutto e riprovare. Inizio: 24/12/2026, 05:45 UTC.

**Cosa si sa prima di cominciare** (159 prove): la quota di giorni in guadagno dipende dal guadagno medio diviso per l'oscillazione. Con Sharpe 1
si vincono circa 53 giorni su 100, con Sharpe 3 circa 57, con Sharpe 10 circa 74. Il 100% lo danno solo gli interessi. Si può però alzare la quota
dei giorni buoni accettando perdite rare e grandi (vendere opzioni, prese di profitto strette con stop larghi): il guadagno medio decide se conviene.

## La definizione di «vincente», scritta prima dei calcoli
Capitale 10.000 $, contratti e quote veri, spese comprese, interessi sui soldi fermi contati ma mostrati a parte. Una versione sola, fissata prima.
1. **Sviluppo** (fino al 31/12/2024): giorni in guadagno almeno 60 su 100 (giorni senza operazioni contati con i soli interessi e riportati a parte),
   mesi in guadagno almeno 75 su 100, ogni anno solare in guadagno, rendimento sopra gli interessi con probabilità almeno 0,80.
2. **Periodo chiuso** (2025-2026), aperto una volta per la versione fissata con le parole del proprietario del 24/12: tutti e due gli anni in guadagno,
   rendimento sopra gli interessi, quota dei giorni in guadagno al massimo 5 punti sotto lo sviluppo.
3. **La perdita peggiore in un giorno** sempre scritta accanto, in giorni medi di guadagno che servono a recuperarla.
4. backtest-auditor PASS prima di chiamarla vincente; il confronto con lo SPY (guadagno e discesa) accanto, perché resta l'obiettivo dell'area.
Se niente passa si dice, senza abbassare la soglia dopo i numeri.

## Le prove
| # | Idea | Dati |
|---|---|---|
| 160 | Vendere opzioni sullo SPY che scadono in giornata, con ali di protezione, stop e presa di profitto | barre al minuto vere delle opzioni, dal 1/2/2024 |
| 161 | Vendere la sera opzioni che scadono il giorno dopo e ricomprarle la mattina | come sopra |
| 162 | La notte fra azioni (13) con un modello che impara e i prezzi delle 15:45, più il giorno fra azioni alle aste | 500 azioni, 2016-2024 |
| 163 | Interessi più una piccola quota di rischio: quanti giorni buoni per ogni punto di guadagno in più | serie già salvate |
| 164 | Presa di profitto e stop in giornata su SPY e QQQ, con segnali semplici: quanto costa alzare i giorni buoni | minuti 2016-2024 |
| 165 | La miscela di tutto ciò che resta in piedi, con pesi decisi solo sul passato | serie delle prove |
| 166 | Un modello che impara dentro la giornata sui fondi più scambiati, con tutti gli indicatori insieme | barre da 5 minuti, 22 fondi, 2016-2024 |
| 167 | La notte fra 1.500 azioni invece di 500, con il capitale vero e le azioni intere | giornalieri e aste, 2016-2024 |
| 168 | Comprare all'asta d'apertura con ordini limite sotto il prezzo di prima | prezzi ufficiali delle aste (mai usati), 500 azioni |
| 169 | Offrire liquidità all'asta di chiusura con ordini limite, uscita la mattina dopo | come sopra |

**24/12, 06:10 UTC, scoperta che tocca il lavoro vecchio**: Alpaca dà i prezzi ufficiali delle aste. La 13 (e 6, 12, 117, 140) usava come apertura il primo scambio della giornata, non l'asta: va ricalcolata (aggiunta alle regole della 162).
| 170 | La notte fra azioni con ordini limite d'asta scelti da un modello (unisce 13 e 169) | aste ufficiali, prezzi 15:40-15:44 |
| 171 | La notte fra azioni decisa alle 15:58: rimbalzo di fine seduta, oggi, e la 13, sommati | minuti 15:50-15:59 e aste ufficiali |
| 172 | La notte fra azioni tutta alle aste, da mettere sul conto (la versione d'asta della 171) | aste ufficiali, 15:40-15:44, barre da 15 minuti |
| 173 | Il giorno fra azioni alle aste, al contrario del salto d'apertura | aste ufficiali, 9:20-9:27 |
