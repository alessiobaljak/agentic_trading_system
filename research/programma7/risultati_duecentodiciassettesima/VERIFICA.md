# Verifica della prova 217 (13 dicembre 2026)

Regole committate (c799051). Nessuna ambiguita che cambi i numeri in modo decisivo: il conteggio dei casi (185 con il perpetuo) e' molto sopra il minimo di 50 con ogni lettura. Le letture scelte:

1. Titoli: «Network Upgrade» o «Hard Fork» senza maiuscole, esclusi Stock/Margin/Futures/Trading Services/System (testo letterale). Entrano anche i titoli «Notice Regarding ...»; i doppi si tolgono con la regola dei 7 giorni.
2. Sigle: tutte le parentesi del titolo; perpetuo = `annunci.perpetuo` (SIGLAUSDT, 1000, 1000000, 1M); BTC esclusa (non c'e' coppia). Perpetuo «attivo» = esiste la candela a 1 ora a o prima dell'ora dell'annuncio.
3. 7 giorni: contati dall'ultimo evento ENTRATO della stessa moneta (non da annunci saltati). Ne salta 1.
4. Entrata: ora intera successiva (parte intera dell'ora dell'annuncio + 1). Vale anche per 2 annunci caduti esattamente a ora piena. Uscita: apertura 72 ore dopo. Se oltre il 31/12/2024 23:00 (nessun caso previsto): chiusura della candela delle 23:00.
5. Candele mancanti all'entrata o all'uscita (moneta o BTC): evento tolto e contato.
6. Massimo 5 aperti: in ordine di ora dell'annuncio; un evento con 5 aperti all'entrata si salta (conta il cancello 0 prima del tetto).
7. Rendimento «a evento» = per unita' di valore di una gamba (come +1,2% della stima); costi = 2 giri x (moneta + BTC) a mercato con scarto; funding vero sommato dai regolamenti dell'archivio in [entrata, uscita), moneta lunga paga, BTC corto incassa. «Solo la moneta» = lungo moneta, un giro, senza BTC.
8. Intervallo e p: ricampionamento di 10.000 volte per annuncio (gli eventi dello stesso annuncio restano insieme; la regola non dice se per annuncio o per evento), seme 217; p a una coda (media <= 0). Mediana e quota vinti sugli eventi.
9. Controllo (la regola lo descrive poco): per ogni evento, 5 ore di partenza a caso fra -720 e +720 ore dall'ora di entrata, **senza escludere** quelle che toccano la finestra vera (lettura letterale), solo ore con le quattro candele nello sviluppo; valore = media delle 5; differenza evento meno controllo, ricampionata per annuncio.
10. Meta' campione = prima/seconda meta per ora dell'annuncio; senza i 3 migliori per rendimento.
