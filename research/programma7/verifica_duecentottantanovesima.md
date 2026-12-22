# Verifica della prova 289 (tendenza della moneta contro il Bitcoin e contro il mercato), 22 dicembre 2026

Modalità verifica: nessun rendimento calcolato, nessun motore lanciato, nessuna regola, motore, caricatore o registro toccato. Regole lette:
`DUECENTOTTANTANOVESIMA.md` (committate in a76e015; la sola modifica successiva, l'orario dell'aggiunta, è in bd401fa). Codice letto:
`duecentocinquantasettesima.py`, `duecentosettantacinquesima.py`, `duecentosettantottesima.py`, `src/vault.py`, `asticella.esame` e `mazzo`,
`terza.universo_lunedi`. Controlli sui dati dello sviluppo con uno script temporaneo (solo conteggi di pesi e segni, e il cancello 0 come sì/no).

## Esito: eseguibile, con le scelte qui sotto da accettare prima del calcolo

## Cosa regge senza interpretazioni
* Dati: pannello di sviluppo dal 1 gennaio 2020 al 31 dicembre 2024; Bitcoin ed Ether senza chiusure mancanti.
* Motore e filtro: `d275.contesto`, `d275.pesi_sm`, `d275.periodi_G`, `d257.periodi_F5`, `d278.tendenze278` bastano; il lunedì di F5 e il giorno di G1
  leggono solo righe prima della decisione. Nessuna modifica a motori, caricatori o bot.
* Indice di mercato: l'universo di ogni lunedì usa solo dati precedenti; parte il 20 luglio 2020, 42 giorni prima della prima riga di F5 con pesi
  (31 agosto 2020).
* Monete non calcolabili con la tendenza relativa: le stesse, in numero, di T1_s (G1 728 monete-giorno su 75.370; F5 86 monete-settimana su 10.236).

## Cancello 0 (fatto girare solo come passa o non passa)
RT-B e RT-M, su G1 e su F5: la quota di stati uguali a T1_s **non è sopra 0,90** (sia sulle sole monete calcolabili sia su tutte). Nessuna delle
quattro è «T1_s con un altro nome».

## Punti ambigui, con la scelta proposta

1. **Coppia di Bitcoin e di Ether** (la frase è contorta). Scelta: Bitcoin contro Ether, Ether contro Bitcoin, tutte le altre contro Bitcoin. In RT-M
   anche Bitcoin ed Ether contro l'indice. Perché: è l'unica lettura che non dà un rapporto sempre uguale a 1.
2. **Stato della moneta.** Scelta: segno di `rapporto[i-1] − media(rapporto[i-20..i-1])`; segno 0 o un valore mancante nella finestra = «d'accordo».
   Perché: è la stessa regola di T1.
3. **Indice: quali monete.** Scelta: tutte le monete dell'universo di quel giorno (le 100 del lunedì di quella settimana), Bitcoin ed Ether compresi e
   senza togliere la moneta giudicata. Perché: «l'universo del giorno», senza eccezioni scritte.
4. **Indice: universo che cambia.** Scelta: per ogni giorno la media semplice dei rendimenti chiusura su chiusura (`C[d]/C[d-1] − 1`) delle monete
   dell'universo del giorno d; l'indice è il prodotto concatenato di (1 + media), base 1 il primo giorno con universo. Perché: concatenando i rendimenti
   il cambio di monete non crea salti; la base non cambia il segno. Non si usa `seconda.rendimenti` (apertura su apertura): per il giorno i−1
   leggerebbe l'apertura del giorno di decisione.
5. **Dati mancanti.** Scelta: nell'indice una moneta senza `C[d]` o `C[d-1]` esce dalla media di quel giorno, senza riempire; nel rapporto della
   moneta un buco nella finestra = «d'accordo». Nel periodo ci sono 19 giorni con monete mancanti (al massimo 40 su 100: 26-27 febbraio e 1-3 aprile
   2022). Perché: è quello che fa già T1; nessun dato inventato.
6. **Monete entrate nell'universo da meno di 20 giorni.** Scelta: nessuna eccezione. La media usa la storia propria della moneta, non la sua
   permanenza nell'universo (e per entrare servono 200 giorni di storia).
7. **Primi mesi dell'indice.** Nel 2020 l'universo parte con poche monete (minimo 3). Scelta: l'indice si usa dal suo primo giorno, senza soglia.
   Perché: conta solo per lo stato di F5 prima del 2021; dal 2021 le misure hanno l'universo pieno.
8. **Regola dei 5, banda, F5.** Scelta: come le prove 275 e 278: stato della banda di G1 o F5 puro, il filtro tocca solo i pesi (`pesi_sm`, modo
   «s»); per F5 su tutte le 260 righe; letture con indice negativo = mancante.
9. **«Copiato nel file della prova».** Scelta: importare le funzioni di 257, 275 e 278 senza modificarle, come ha fatto la 278. Perché: stesso codice,
   meno rischio di errori di copia; il controllo della base lo verifica.
10. **Controlli di partenza.** Scelta: senza filtro, `base_G1` e `base_F5` della 257 entro 0,1% e stop negli stessi giorni; T1_s ricalcolata deve
    ridare `risultati_duecentosettantacinquesima/giorni_T1_s.csv.gz` e `risultati_duecentosettantottesima/giorni_F5_T1_s.csv.gz` entro 0,1%. Se uno
    non regge ci si ferma. T1_s e le basi sono controlli e riferimenti, non varianti.
11. **Cancello 0: quali giorni-moneta.** Scelta: monete con peso diverso da zero nella strategia senza filtro (G1 per giorno, F5 per lunedì),
    2021-2024, solo dove sia T1 sia RT sono calcolabili; si confrontano i segni prima della regola dei 5. Il cancello non ferma nulla: le quattro
    varianti si calcolano comunque. Perché: le regole dicono solo «si scrive».
12. **Rendimenti con Bitcoin sopra o sotto la media dei 50 giorni.** Scelta: sopra = `C_Bitcoin[i-1] > media(C_Bitcoin[i-50..i-1])`, giorno per giorno
    anche per F5; per base, T1_s e RT si scrivono numero di giorni, rendimento medio al giorno e somma, sul 2021-2024 e sul 2022-2024, dalla corsa
    continua. Perché: comporre giorni non consecutivi non ha un significato chiaro. È solo descrittivo.
13. **Punto 4 (discesa): quale periodo.** Il titolo dice «cinque punti sul 2022-2024», ma «come la 275/278» misura la discesa sul 2021-2024. Scelta:
    come 275 e 278 (discesa oraria 2021-2024, margine 3 punti; punti 1-3 sul 2022-2024; esame e «nessun anno negativo» sul 2021-2024).
14. **Esame.** Scelta: una sola chiamata `asticella.esame` con le 4 serie settimanali nelle «nuove» e tutte e 4 come candidate, un esito ciascuna
    (nomi `289 G1 RT-B` ecc.). Le serie di 275 e 278 sono già nel mazzo. Perché: «nessuna scelta» e «tutte le varianti nel conto». Dopo il calcolo la
    sessione principale deve aggiungere le 4 serie in `asticella.py`.
15. **Lettura del «70% del vantaggio».** Le due frasi («regge almeno il 70%» = moneta; «perde più del 70%» = clima) lasciano scoperto il tratto
    fra 30% e 70%. Scelta: tre fasce: quota ≥ 0,70 = della moneta; quota < 0,30 = clima di mercato; in mezzo = misto, non si decide. Il vantaggio è
    `ln(capitale variante / capitale base)` sul 2022-2024, stessa strategia; quota = vantaggio di RT diviso vantaggio di T1_s. Se il vantaggio di T1_s
    non è positivo non si legge niente. Quattro letture separate, nessun verdetto unico. Perché: è la lettura letterale delle due frasi; il logaritmo
    evita che il composto al 300% gonfi il rapporto.
16. **Misure del rapporto.** Scelta: rendimento l'anno = capitale finale elevato a (365/giorni) meno 1, sul 2022-2024 e sul 2021-2024; spese = punti
    l'anno di `metriche`; «settimane migliori tolte» = tolte le 5 settimane del 2022-2024 con la differenza più alta contro la base, si riscrivono media e
    t (settimane efficaci) della differenza, anche contro T1_s; giorni sotto −4,5% = rendimento del giorno < −0,045; monete per lato = media dei pesi
    non nulli per giorno (G1) o settimana (F5) sul 2021-2024; peso massimo per moneta = massimo e media del massimo di |peso| × 1,5 (quota del conto);
    anni positivi su 2021-2024.
17. **Registro.** Scelta: `research/trials/duecentottantanovesima.csv`, varianti `G1_RT-B`, `G1_RT-M`, `F5_RT-B`, `F5_RT-M` (4), più righe di
    controllo e di riferimento che non contano; seme 0.

## Tempi stimati
Calcolo: 6-10 minuti (contesto pochi secondi; 8 corse del motore circa 2 minuti; il resto è l'esame, che nella 278 ha preso alcuni minuti), da lanciare in
secondo piano. Con la scrittura del programma, circa 10-15 minuti in tutto.

## Nota
Per controllare i dati ho lanciato `python3 -m research.programma6.buchi_archivio`: riguarda i giorni dal 1 settembre 2026 (fuori da questa prova),
interroga l'interfaccia pubblica di Binance e riscrive l'orario in `buchi_archivio.json`. Ho ripristinato il file (cambiava solo l'orario; nessun
giorno riempito).
