# Prova 179: punti con più letture e scelta presa (scritto il 24/12/2026, prima di ogni calcolo)

1. Storia e universo: barre di `dati/p167/` per tutti i 1.500 (anche i primi 500), universo del mese di g da `dc.universo_mensile(1500)`; aste da `dati/aste1500` e `dati/aste500`.
2. «Almeno 60 sedute di storia» e «almeno 5 $»: contate e lette alla seduta prima di g; serve la barra e la chiusura non aggiustata di quella seduta (se manca, titolo fuori).
3. V: scarto tipico (divisore n−1) dei residui della regressione con intercetta, sulle coppie titolo/SPY presenti nelle 21 sedute, almeno 18. M: massimo del rendimento semplice del titolo (non meno SPY), almeno 18.
4. U: venerdì e lunedì di calendario nelle 252 sedute, almeno 40 ciascuno. Finché U non c'è, la sua versione non ha posizioni (zero); il periodo è lo stesso per tutte.
5. Scelta dei titoli tutta con dati della sera prima: un titolo scelto che nel giorno g non ha né asta né barra conta zero, non viene sostituito, e si riporta il numero. Parità di punteggio: ordine alfabetico.
6. Divieto di vendita allo scoperto: rendimento chiusura su chiusura (barre aggiustate) della seduta prima ≤ −7%. Si riporta quanti posti passano al successivo.
7. Spese di base per posizione: tassa SEC 0,00206% una volta, più 3%/360 (un solo giorno) sul venduto. Le letture con 0,01/0,02/0,05% si aggiungono due volte (entrata e uscita).
8. Pesi: 0,5/N per posizione, sempre; se i titoli disponibili sono meno di 2N+20 quel giorno non si fa niente.
9. P: rendimento di SPY (chiusura su chiusura, barre aggiustate) più la serie netta del giorno; nessun interesse sui contanti dentro P (il capitale è nello SPY). Nell'esame, invece, x = contanti + serie, come scritto.
10. «Rende più dello SPY»: rendimento composto annuo; «discesa non superiore»: con tolleranza 1e-9. «Nel 2018-2024 e anche sull'intero sviluppo»: tutte le condizioni (rendimento, discesa, guadagno netto e t della parte aggiunta) devono valere in tutti e due i periodi (la lettura più severa).
11. Parte aggiunta: la serie netta senza contanti, con gli zeri; t robusto come in `esame` (20 ritardi). «Anno positivo»: il composto dell'anno sopra zero (si riporta anche la somma); 6 su 8 fra 2017 e 2024.
12. Aste lontane dalla barra: posizione segnalata se il giorno (chiusura/apertura) o la notte prima (apertura/chiusura di ieri) delle aste dista oltre 5 punti da quello delle barre; nel conto «peggiore» si usa per il giorno il peggiore per noi fra aste e barre. La lettura deve passare sia con le aste sia con il peggiore (scelta più severa).
13. Giorni finti: 19 coppie ordinate di giorni diversi, segno del lunedì sul primo e del venerdì sul secondo. Posto della coppia lunedì-venerdì misurato sia sul rendimento annuo sia sullo Sharpe della parte aggiunta, sull'intero sviluppo e sul 2018-2024: deve essere fra le prime 2 in tutte e quattro.
14. Rimescolamento: ogni giorno 2N titoli a caso fra quelli ammessi (i venduti solo fra quelli non colpiti dal divieto); la lettura intera (punti 10-12) su ogni giro, 500 giri, seme 179.
15. 100% per lato: la serie netta raddoppiata. 20 peggiori: i 20 lunedì-o-venerdì con lo SPY (chiusura su chiusura) peggiore, presi insieme. Parte al rialzo e al ribasso: comprati e venduti separati, ciascuno al 50%, netti.
16. Con 10.000 $ (N = 25, fissata): 200 $ a posizione; ammessi solo i titoli con chiusura non aggiustata di ieri × 1,01 ≤ 200 $; azioni intere = parte intera di 200/(chiusura×1,01), comprate al prezzo d'apertura vero.
17. Senza prestito facile: tolti dai soli venduti i titoli di `prova_176.insieme.vietati()` (elenco del 24/12/2026; guarda avanti).
18. Correlazioni: con la 176 la serie «elenco completo» di `serie_completo_sviluppo.csv` (dal 2018); con la 153 la parte aggiunta (V1 meno SPY). Sui giorni comuni, serie giornaliere.
19. Sconto: 18 Sharpe (6 portafogli × insieme, solo lunedì, solo venerdì), oltre i contanti, a costi di base.
