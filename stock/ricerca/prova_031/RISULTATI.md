# Prova 31: risultati (13 dicembre 2026) — FERMATA PRIMA DEI RENDIMENTI

### Riepilogo
La prova è **ferma** al controllo dei dati: nessuna delle 117 varianti è stata calcolata e `varianti.csv` non esiste. Motivo: i fatti delle azioni in
circolazione di EDGAR contengono errori di scala (valori mille o un milione di volte troppo grandi) che mettono in cima alla classifica per
valore di borsa società che valgono pochi miliardi. Non li correggo né li aggiro (regola dell'esecutore: errore probabile nei dati = mi fermo).
Non è un caso di «universo palesemente rotto» delle regole (mesi sotto 400: 2 su 108), quindi la decisione spetta a chi possiede le regole.

### La prova come è scritta e scala di tempo
`REGOLE.md` e `griglia.py` (117 varianti = 111 + 6), giorni di borsa, entrata alla chiusura, tenute 1, 5, 21 giorni. Letture chiuse in `VERIFICA.md`.

### Implementazione (file)
`universo.py` (valore di borsa mensile con i conti delle esclusioni), `test_universo.py` (7 test, tutti passano, fra cui quello che prova che un
frazionamento futuro non cambia il valore di borsa e il controllo su AAPL reale), `costruisci_universo.py`, `controllo_dati.py`. Risultati in `risultati/`
(`controllo_dati.md`, `conti_universo.csv`, `universo.npz`, `limite_bacino.csv`, `medie_universo_rsp.csv`, `valori_impossibili.csv`). Codice non ancora committato.

### Varianti provate
0 su 117. Registro `varianti.csv`: non creato.

### Risultati
Nessuna misura di variante. Controllo dei dati (completo in `risultati/controllo_dati.md`):
* Mesi con meno di 500 in classifica: 2 su 108 (2016-01: 0; 2016-02: 40), perché i fatti depositati prima del 4 gennaio 2016 non hanno il fattore di
  frazionamento. Da marzo 2016: 500 ogni mese.
* Senza CIK: 172 simboli su 1.472; quota degli scambi in dollari del bacino 7,5% nel 2016, 5,7% nel 2019, 2,8% nel 2020, sotto 1% dal 2022 (le regole dicevano circa 6,9%).
* Limite del bacino: delle 500 per valore, in media il 31% (24%-49%) non sono fra le 500 per scambi del vecchio universo.
* Media a pesi uguali contro RSP (rendimento composto): nuovo 2020 18,4% (vecchio 29,7%, RSP 12,6%); 2021 nuovo 26,2% (vecchio 14,2%, RSP 29,4%).
  Correlazione giornaliera con RSP: nuovo 0,97-1,00 ogni anno; vecchio 0,79 nel 2021. Il nuovo universo segue RSP molto meglio, quindi il dato
  di fondo è sano **nei rendimenti**; il problema sta solo nella classifica per valore.
* Prime 20 alle tre date: 2016-02 plausibile ma con soli 40 titoli; 2024-01 plausibile (mancano GOOGL e META, senza il fatto delle azioni); **2020-01: primo
  posto TXNM con 4.039 miliardi di dollari (impossibile)**.

### Variante migliore e sua sensibilità
Non applicabile.

### Anomalie e possibili errori di motore o dati
1. **Errori di scala nei fatti EDGAR (bloccante).** Esempio: TXNM (CIK 1108426) ha 79.653.624 azioni nei depositi fino a maggio 2019 e 79.653.624.000 da agosto 2019
   (valore mille volte più grande, stessa data di riferimento ripetuta). Nel valore di borsa a primo giorno del mese, 12 simboli hanno valori sopra 3.500 miliardi
   (non reali): GRMN (16 mesi), TXNM (7), PKG (6), AA, AJG, HL, HXL (5 ciascuno), YUM (4), CCL, EEFT, WWD (3), EIX (2): 64 mesi-simbolo, tutti dentro la classifica delle 500.
   Salti mese su mese oltre 15 volte: 51 casi su 30 simboli, 29 dentro la classifica. Errori di scala più piccoli (per esempio ×10) non si vedono con questo controllo.
   Effetto: società piccole entrano al posto di quelle vere del 500° posto e, con valore enorme, finiscono fra le prime 100 (costi bassi). Non so se cambia l'esito.
2. **Errore di scrittura nelle regole (già chiuso in `VERIFICA.md` punto 17)**: il fattore S scritto a(f)/a(d) è all'incontrario; serve a(d)/a(f) (AAPL 2020: 138 miliardi invece di 2.200 con il verso scritto). Trovato dal test prima di ogni rendimento.
3. Titoli con più classi senza fatto (GOOGL, META, altri 240 circa al mese): fuori per costruzione.

### Varianti non previste che proporrei (non eseguite)
Un controllo di plausibilità sui fatti (per esempio scartare un fatto se il valore di borsa risulta oltre 3.500 miliardi, o se le azioni cambiano di oltre 10 volte
rispetto al deposito precedente e poi tornano normali), scritto **prima** del calcolo. Non l'ho applicato: è un cambio delle regole, spetta a voi.

### Domande aperte
* Si accetta un filtro di plausibilità sulle azioni in circolazione (quale soglia), oppure si usa un'altra regola (per esempio mediana dei tre ultimi fatti)? Va scritto in `REGOLE.md` e ricommittato prima di riprendere.
* Si conferma il verso corretto del fattore S = a(d)/a(f)?
* Si accetta che i primi due mesi (2016-01 e 2016-02) restino senza universo (nessun fattore di frazionamento prima del 4 gennaio 2016)?
