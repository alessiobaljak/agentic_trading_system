# Prova 76: verifica delle regole (scritta PRIMA di ogni rendimento, 16 dicembre 2026)

Regole: `REGOLE.md`, `INVENTARIO.md`, `universo.csv` (commit 102068d indicato dalla sessione principale; la storia di git non si può aprire: il controllo delle aree la blocca).
Prima di questo file ho fatto solo controlli sui dati, senza calcolare nessun rendimento di strategia: ogni riga di `universo.csv` ritrovata nel suo file (2.083 su 2.083: colonna presente,
numero di giorni, primo e ultimo giorno uguali a quelli dell'elenco); la riga `SPY_tenuto` si costruisce da `dati/SPY.csv`. Nessuna data di nessuna serie cade fuori dai giorni dello SPY;
nessuna serie ha dati dal 2025. VIX (`p34_yahoo_VIX.csv`, 6.289 giorni dal 3 gennaio 2000) e SPY hanno **gli stessi giorni** dal 2000: la mediana sui giorni del VIX e quella sui giorni dello SPY coincidono.

## Ambiguità e come le ho chiuse (nessuna guarda un rendimento)
1. **Nome di una serie** = `prova|file|colonna` (124 nomi di colonna si ripetono fra file diversi). L'ordine alfabetico di V2 è su questo nome.
2. **Calendario** = i giorni di borsa dello SPY dal 1° febbraio 1993 (primo rendimento) al 31 dicembre 2024. Un giorno senza valore di una serie è «mancante» (non zero): nella finestra
   non entra nelle medie, nelle deviazioni e nei conti dei giorni; un valore 0 è un valore. Nel rendimento del portafoglio un giorno mancante vale 0 oltre i contanti (come scritto).
3. **Finestra** a `t` = i **36 mesi interi di calendario** che finiscono nel mese di `t` (a `t` = 31 dicembre 2018: dal 1° gennaio 2016). Statistiche (media, deviazione standard ddof 1, Sharpe, `sigma`) sui giorni con valore della finestra.
   «Rendimento diverso da zero» si legge su `r_i` già convertito (una serie C0 fuori mercato vale `−c`: non zero).
3bis. **Ammissione e la contraddizione fra «700 giorni» e «circa 613 serie»** (trovata prima di ogni rendimento, scritta qui): la sola regola dei 700 giorni ammette 1.048 serie al 31 dicembre 2018, ma le regole scrivono «ammesse circa 613», «nessuna serie entra con meno di 36 mesi» e,
   nel controllo 4, «una serie che parte dopo `t − 36 mesi` non entra». Chiusura (scelta guardando solo i conteggi, non i rendimenti): una serie è ammessa solo se, **oltre** alle regole 1 e 2, il suo primo valore (solo dati fino a `t`) cade
   **entro la fine del primo mese della finestra** (una serie che parte nel gennaio 2016 ha «36 mesi» al 31 dicembre 2018, come scrivono le regole). Con questa lettura le ammesse sono 586 (31/12/2018), 1.856 (31/12/2019), 2.020 (31/12/2021), 2.023 (2022): vicine alle 613, 1.903, 2.073 e 2.080 delle regole;
   senza di essa 1.048, 1.900, 2.022. La lettura con i soli 700 giorni (senza il vincolo del primo mese) si fa **accanto**, senza giudicare (varianti `*_solo700`).
4. **Soglia dei 700 giorni**: vale per i 36 mesi. Per le finestre accanto di 24 e 60 mesi la scalo in proporzione (700 × mesi / 36 = 467 e 1.167 giorni): senza questo la finestra di 24 mesi non ammetterebbe nessuna serie. Le altre soglie (30 giorni diversi da zero, 10 giorni di calendario) restano.
5. **Conversione**: `r_i(t) = x_i(t) − c(t)` solo nei giorni con valore per C0 e C1; `c` = `contanti_giornalieri(calendario)`.
6. **Regime di V4**: VIX `Close`; mediana espansa dei VIX dal 3 gennaio 2000 a `d` compreso; VIX(`d`) «sopra» se **strettamente maggiore** della mediana (uguale = sotto); SPY(`d`) «sopra» se `Adj Close(d)` è strettamente maggiore della media degli ultimi 200 `Adj Close` fino a `d` compreso.
   Codice del regime = 2×(VIX sopra) + (SPY sopra). Il rendimento del giorno `d` ha il regime letto a `d−1` (giorno di borsa prima). Giorni senza regime (prima del 2000 o prima di 200 giorni di SPY) non contano in nessun regime.
   «Meno di 100 giorni in tutto» = i giorni della finestra che hanno il regime in corso (indipendentemente dalla serie). Se V4 non seleziona nessuna serie: 100% contanti.
7. **V2**: fra le ammesse con Sharpe > 0, le 10 più alte (parità: nome alfabetico); se sono meno di 10 si usano quelle che ci sono.
8. **V3**: covarianza a coppie sui giorni in cui entrambe le serie hanno un valore (medie sui giorni comuni, divisore n−1), poi `0,5·Σ + 0,5·diag(Σ)`. Soluzione col metodo scritto
   (gruppo libero risolto con la somma fissata e i pesi già al tetto che entrano nel termine misto; chi esce si porta a 0 o al tetto 2%, tutti insieme, finché nessuna violazione).
   Se il metodo non converge o la soluzione non è ammissibile (serve almeno 50 serie per arrivare a somma 1) si usano i pesi uguali tagliati al 2% e ridistribuiti, e il fatto si conta e si scrive.
9. **V5**: pesi di V1 per `k = min(0,10/s, 2)`; `s` = deviazione standard annua (ddof 1) dei rendimenti giornalieri della finestra che avrebbe dato il portafoglio con i pesi di V1 di oggi (giorni mancanti = 0).
   La parte sopra somma 1 paga `(DFF del giorno prima + 1,0%)/252` al giorno, tolta dal rendimento oltre i contanti (lettura letterale: non si accredita nulla sui contanti). Se V1 non ha pesi: tutto contanti.
10. **Costo di passaggio**: `0,10% × Σ|w(t) − w(t−1)|` sui pesi nominali decisi (con il fattore `k` per V5; `w(t−1)` nominale, senza deriva); alla prima decisione del periodo giudicato `w(t−1) = 0`; tolto dal rendimento del primo giorno di borsa dopo `t`.
11. **Periodo**: decisioni dal 31 dicembre 2018 al 29 novembre 2024 (72); i rendimenti giudicati vanno dal 2 gennaio 2019 al 31 dicembre 2024. Il 31 dicembre 2024 non è una decisione (nessun giorno dopo).
12. **Conto**: `y = d + c`; l'esame è `esame.esame(y, SPY, contanti=c)` (`d` oltre i contanti dentro l'esame). SPY = `Adj Close` chiusura su chiusura.
13. **Lo sconto ufficiale (N = 6)**: la nota del 16 dicembre cambia solo N. `sr_prove` resta quella scritta nel punto (f): `C.v_simmetrica` degli Sharpe oltre i contanti di tutte le serie dell'universo con almeno 252 giorni nel periodo giudicato.
    Lettura ufficiale: N = 6 con **quella** `sr_prove`. Accanto, senza giudicare: N = 6 con la dispersione delle sole 6 varianti (come la prova 75), N = 2.084 e N = 72 (conto grezzo delle famiglie distinte nella colonna «Famiglia» di `stock/REGISTRO.md` per le prove 1-75: non fatto con `asticella`).
    Tutte le probabilità usano i giorni efficaci dell'esame (`min(giorni efficaci, giorni)`).
14. **Batte lo SPY**: probabilità ≥ 0,80 **oppure** (Sharpe oltre i contanti sopra lo SPY **e** discesa massima oltre i contanti di almeno 8 punti meno profonda). **Batte V6**: `prob_non_fortuna(..., soglia_annua = Sharpe di V6 oltre i contanti)` ≥ 0,80.
    Passa = nessun motivo fra: oltre i contanti non positivo, un anno 2019-2024 non positivo, t robusto < 3, probabilità N=6 < 0,80, non batte lo SPY, non batte V6.
15. **Letture accanto** (nessuna decide): finestre 24 e 60 mesi (soglia dei giorni scalata come al punto 4); costo 0% e 0,20%; universo ridotto = le serie delle prove con meno di 100 serie (376, SPY compreso: lo controllo con il conto); V1b (due livelli, gruppi = colonna `prova` di `universo.csv`);
    lettura estesa = stesse regole, prima decisione 31 dicembre 2002 (primo rendimento 2 gennaio 2003), fino al 31 dicembre 2024, in una tabella a parte con anni 2003-2024 (nessun esame).
16. **Numero di serie in portafoglio** = serie con peso > 0, media sulle decisioni; **rotazione** = media di `Σ|Δw|` sulle decisioni dopo la prima. Per anno: Sharpe e discesa oltre i contanti, composto sul conto e oltre i contanti.
17. **Da dove viene il guadagno**: somma dei rendimenti giornalieri `w_i·r_i` (prima del costo di passaggio) raggruppata per prova, per anno, per ogni variante.
18. **Dove si scrive**: il registro delle varianti è `risultati/varianti.csv` (come chiede il brief; le regole dicono solo «varianti.csv»).
19. **Rischio non verificabile da me**: una serie «da apertura ad apertura» datata `d` può contenere la mezza giornata dopo la chiusura di `d`: nella finestra di 756 giorni vale al massimo un giorno su 756. Non lo correggo: lo scrivo fra le anomalie.
