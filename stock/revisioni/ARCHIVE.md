# Archivio delle revisioni delle azioni (righe tolte da AUDIT_LOG.md)

Riepilogo: il 12 dicembre la prova 13 (FAIL come netto: costo d'asta circa zero, asta presa dalle barre) e la prova 17 (PASS tecnico del «no»; esame contro lo SPY corretto lo stesso giorno). Entrambe chiuse. Il 13 dicembre il servizio v2 (REQUEST CHANGES, chiuso dal ricontrollo dello stesso giorno).

| Data | Oggetto | Commit | Verdetto | Rapporto | Stato |
|---|---|---|---|---|---|
| 2026-12-12 | Prova 13, variante 1 | non verificabile (storia «stock» bloccata) | FAIL come netto | `2026-12-12-prova013.md` | chiuso |
| 2026-12-12 | Prova 17, variante 3 | partenza 3ff3e06, copia 0ae306c | PASS tecnico del «no»; Alto per l'area sull'esame contro lo SPY | `2026-12-12-prova017.md` | chiuso (esame corretto il 12 dicembre) |
| 2026-12-13 | Servizio v2: ordini «cls» SPY sul demo, regola VIX | 9afc3e3 (HEAD; diff non verificabile, storia bloccata) | REQUEST CHANGES: Bloccante 1 interruttore FERMA, Alto 2 dimensione e ribilancio; Medi 3-6; 17 passed | `2026-12-13-servizio-v2.md` | chiuso dal ricontrollo |
| 2026-12-13 | Servizio v2, ricontrollo delle correzioni | 4742de1 (HEAD, albero pulito; diff non verificabile) | APPROVE: Bloccante 1, Alto 2, Medio 3 chiusi; 22 passed; Medio 5 e Bassi 12-15 al backlog | `2026-12-13-servizio-v2.md` (sezione Ricontrollo) | chiuso |
