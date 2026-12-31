# Prova 282: ambiguità chiuse prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 05:33 UTC, prima di scaricare le barre al minuto e prima di ogni rendimento.

## Pause
1. «Nessuna barra per almeno 5 minuti di fila»: fra l'orario dell'ultima barra prima del buco e quello della prima barra dopo passano almeno 5 minuti (cioè almeno 4 barre da un minuto
   mancanti). Motivo: la pausa della borsa dura 5 minuti e le barre portano l'orario di inizio del minuto, quindi una pausa di 5 minuti lascia di solito 4 minuti vuoti; pretendere 5 minuti vuoti
   riconoscerebbe solo le pause prolungate. Il controllo si riporta anche con la lettura stretta (5 minuti vuoti), solo come informazione.
2. «Media delle chiusure dei 5 minuti che la precedono»: barre di seduta con orario fra t-5 e t-1, dove t è l'ultima barra prima del buco. «Apertura della barra di 5 minuti prima»: la barra di t-5,
   o l'ultima precedente. Se mancano, la condizione è falsa. Barre fuori seduta mai usate.
3. «Prima pausa del titolo»: la prima pausa riconosciuta (buco e discesa del 5%, non di tutto il mercato). Se cade fuori dalle 09:45-15:30 o non ha il -8%, il titolo non ha eventi quel giorno.
4. Pausa di tutto il mercato: un buco del titolo che si sovrappone a un buco dello SPY (stessa regola dei 5 minuti) non conta.
5. -8%: minimo delle barre dalle 09:30 a quella prima della riapertura, almeno l'8% sotto la chiusura del giorno prima. La chiusura è quella grezza riportata alla scala del giorno
   (grezza di oggi × corretta di ieri / corretta di oggi), così i frazionamenti e gli scorpori non creano finte cadute.
6. Candidati da scaricare: minimo giornaliero corretto almeno l'8% sotto la chiusura corretta precedente (dopo `correggi()`); per le serie senza minimo nel pannello, barre giornaliere di Alpaca.

## Controllo del punto 4
7. 20 sedute estratte dal 2020-2024 con seme 282. Elenco di NYSE, solo «LULD pause», solo titoli dell'universo di quel giorno, prima pausa al ribasso del giorno, riapertura 09:45-15:30,
   minimo prima della riapertura almeno -8% (sulle nostre barre).
8. «Al ribasso» (l'elenco non dà il verso): l'ultima chiusura prima della pausa è sotto l'apertura di 5 minuti prima.
9. Coincidono: stesso titolo, stesso giorno, ultima barra prima del buco entro 3 minuti dall'orario di pausa dell'elenco. Quote calcolate su tutti i 20 giorni insieme. «Almeno 80%» in tutti e due i versi.

## Universo
10. Prima si toglie chi ha chiusura del giorno prima sotto 5 $, poi si prendono le 1.500 con la mediana del controvalore più alta nelle 20 sedute precedenti (giorni senza barre = zero).
    La stessa serie sotto due nomi (stesso prezzo e controvalore quel giorno) conta una volta.
11. «Azioni ordinarie americane»: la serie deve avere una società (`attacca_serie()`), non di un settore di fondi (6221, 6722, 6726), non estera (ultimo bilancio annuale 20-F o 40-F, o ricevuta nel nome),
    e il nome non deve dire fondo, warrant, diritto, unità, privilegiata o obbligazione (regole sui nomi di `prova_280/nomi.py`, rivedute a mano per non togliere società come Schwab, Fidelity o Equity Residential).
    L'elenco degli esclusi è `fondi_esclusi.csv`, scritto prima dei rendimenti. Senza società la serie resta fuori (quasi tutti fondi quotati).

## Entrata, uscita, spese (dove sta ogni costo di `stock/README.md`)
12. Entrata: apertura della prima barra esistente dopo quella di riapertura, con +0,20%. Se non c'è una barra prima delle 16:00 l'operazione non si fa.
13. Uscita A e B: prezzo ufficiale dell'asta di chiusura (Alpaca, aste); se manca, la chiusura grezza giornaliera, contata e scritta. Uscita C: apertura della prima barra da 60 minuti dopo l'entrata
    (mai oltre le 15:55), con -0,20%; se non ci sono più barre, l'ultima chiusura.
14. Commissione 0. Tassa SEC 20,60 $ per milione venduto (tutti gli anni). Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $. Asta: 0,0043 $ per azione sul lato venduto in asta
    (README, riga «chi usa le aste»). Registro degli scambi: non aggiunto (si tiene il valore FINRA vecchio). Dividendi: nessuna posizione di notte; lo SPY di B e di confronto è quello totale di Yahoo.
    Scarto SPY in B: 0,02% una volta all'acquisto. Debito: solo in giornata, niente interesse (regole). Corti: nessuno. Adesioni a operazioni volontarie: nessuna.
15. Contanti: A e C incassano ogni giorno il buono del Tesoro a 3 mesi (`contanti.py`) su tutto il conto (di notte è tutto in contanti), più il guadagno delle operazioni. B è SPY al 100% più le operazioni.
16. Quota: 25% del conto di inizio giornata per posizione, al massimo 4 aperte insieme; ordine di arrivo per minuto di entrata, a pari minuto il più scambiato. In A e B i posti non si liberano
    durante il giorno. Rendimenti con quote frazionarie; a parte si contano le posizioni che con quote intere non si aprirebbero.
17. Margine di B: in giornata il minimo richiesto è 30% sullo SPY più 25% sui titoli; si controlla al minimo di ogni barra e si scrive se scatta.

## Lettura
18. Giorni: dal primo giorno con universo (dopo 20 sedute del 2016) al 31/12/2024, gli stessi per strategia e SPY. Discesa peggiore sulle chiusure giornaliere.
19. «Due probabilità»: `probabilita_di_battere_lo_spy` dell'esame, e la probabilità con lo sconto per 3 versioni della serie differenza (strategia meno SPY). Si riportano anche con i giorni efficaci mai sopra i veri.
20. Segnale rimescolato: si spostano le operazioni aperte da A; per ogni operazione si estraggono (seme 282) 130 titoli diversi dell'universo di quel giorno senza pausa riconosciuta, e il giro numero k
    usa il k-esimo che ha una barra entro 10 minuti dal minuto di entrata. Stesse spese e stessa uscita in asta.
21. «Società uscite dalla borsa»: serie di prezzi che finisce prima del 20/12/2024.

## Regola nuova del proprietario (coda di `REGOLE.md`), letta il 31 dicembre 2026 alle 07:58 UTC
A quell'ora nessun rendimento era stato calcolato (era in corso solo lo scarico delle barre al minuto). Punto 4 della lettura: **nessun anno in perdita** oltre gli interessi sui contanti, contato sia sommando i
rendimenti giornalieri (`giudizio.py`, anni ammessi zero) sia col guadagno composto: basta un anno in perdita in uno dei due modi e l'esame intero è «no».

## Aggiunta del 31 dicembre 2026, 05:39 UTC: il controllo sui 20 giorni è vuoto (nessun rendimento calcolato, nessun evento ancora contato)
22. Sui 20 giorni estratti (seme 282) non c'è nessun caso in nessuno dei due versi: 0 pause riconosciute e 0 pause dell'elenco che soddisfano le condizioni (5 titoli dell'universo hanno una pausa in
    elenco in quei giorni, nessuna con il -8% prima di una riapertura fra 09:45 e 15:30). Il controllo come è scritto quindi non si può calcolare: non è né passato né fallito.
    Chiusura scelta, scritta prima di vedere qualunque quota: al posto del campione si usa tutta la popolazione che il campione doveva stimare, cioè **tutte le sedute 2020-2024**, stessa definizione dei
    punti 7-9 e stessa soglia 80% nei due versi. Non c'è nessuna scelta di seme né di quanti giorni aggiungere. Se una delle due quote è sotto l'80%, niente rendimenti. È un cambio rispetto al testo delle
    regole e va scritto in cima al rapporto.
