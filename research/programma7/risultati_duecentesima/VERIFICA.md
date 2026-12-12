# Prova 200 (CH): verifica delle regole, 12 dicembre 2026

Esito: **mi sono fermato prima del calcolo**. Nessun calcolo, nessuna variante registrata in `research/trials/`.

## Cosa ho visto (solo titoli fino al 31 dicembre 2024, `research/data/annunci`, lettura con script)
* Annunci di chiusura di perpetui USDT (esclusi BUSD e COIN-M, esclusi i rinvii): circa 22 contratti riconosciuti dal simbolo nel titolo
  (RAY, SRM, CVC 2022; FOOTBALL, BLUEBIRD, ANT, DGB, CTK, STPT, SNT, MBL, RAD, CVX, IDEX, SLP, GLMR, MDT, AUDIO, XEM, ORBS, LOOM, MAVIA, OMG, BOND 2024)
  piu circa 12 del 2022 con titolo senza il suffisso USDT (1000BTTC, YFII, LUNA, ANC, AKRO, DODO, TLM, ICP, SC, BTS, BLZ, FTT): al massimo circa 34 casi, prima di ogni scarto.
* La data di chiusura sta nel titolo solo per 6 contratti (XEM, ORBS, LOOM, MAVIA, OMG, BOND, fine 2024), e senza l'ora. Per gli altri serve il testo dell'articolo.
* Candele a 1 ora nell'archivio locale (`vault.ore_sviluppo`): per 13 dei 22 contratti riconosciuti non c'e nessuna candela (FOOTBALL, BLUEBIRD, STPT, SNT, MBL, RAD, CVX,
  IDEX, SLP, GLMR, MDT, LOOM, MAVIA, BOND). Per diversi altri (RAY, CVC, ANT, DGB, CTK, XEM, ORBS, OMG) la serie arriva fino all'ultima ora del 2024: il contratto o e rimasto
  vivo o il simbolo e stato riusato, quindi le candele locali non mostrano la chiusura.

## Perche mi fermo
1. **Non ho potuto scaricare nulla.** Il tentativo di interrogare `data.binance.vision` e le pagine pubbliche degli annunci e stato bloccato dal sistema dei permessi
   (rifiuto automatico). Senza il testo degli articoli (data e ora di chiusura) e senza le candele dei contratti chiusi, il cancello 0 non si puo contare.
2. **Il cancello 0 e quasi certamente sotto 25**: al massimo circa 34 annunci prima degli scarti (rinvii, simboli riusati, candele mancanti, meno di 6 ore, date non leggibili);
   la regola dice «meno di 25: inconcludente, solo in avanti». La stima della regola stessa era 20-35.

## Ambiguita che cambiano i numeri (proposte)
1. **Ora di chiusura quando il titolo ha solo il giorno** (6 casi): la regola dice «data e ora lette dal titolo o dal testo». Proposta: usare il testo dell'articolo; se non
   dice l'ora, rimane il giorno alle 09:00 UTC? Non e scritto: va deciso (cambia l'uscita A e B di ore).
2. **Rinvii** (OMG rinviato il 14 e il 20 dicembre 2024): quale data vale? Proposta: la prima annunciata, o scartare il contratto. Va scritto.
3. **Annunci con piu contratti nello stesso titolo** (3-5 monete): ognuno e un evento, con la stessa ora di entrata? Proposta: si, un evento per contratto (la regola lo dice), ma sono correlati: il bootstrap per settimana dell'annuncio li tiene insieme.
4. **Contratti la cui serie locale non finisce** (ANT, DGB, CTK, RAY, CVC...): la chiusura vera c'e stata? Proposta: serve la data dell'articolo e il file di `data.binance.vision` per ogni contratto; senza, l'evento resta fuori e si conta.
5. **Titoli senza suffisso USDT** (2022, «USDT-Margined Contracts» con le sole sigle): come riconoscere i simboli? Proposta: sigla + USDT, con controllo che esista il file.
6. **Intervallo del confronto «60 giorni prima»**: serve la candela del contratto 60 giorni prima dell'annuncio; molti contratti del 2022 non l'hanno. Va detto che si usa il sottoinsieme disponibile.

## Cosa serve per procedere
* Il permesso di scaricare da `data.binance.vision` (file giornalieri e orari, con checksum) e dalle pagine pubbliche degli articoli di chiusura: il sistema ha bloccato la richiesta.
  Se l'utente lo concede, il cancello 0 si conta in pochi minuti; se risulta sotto 25 la prova si chiude come «inconcludente, solo in avanti».
