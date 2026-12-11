'use client';

import type { Area } from '../aree';

/**
 * L'area Azioni riparte da zero (11 dicembre 2026, il proprietario: «quel canale deve ripartire da zero proprio»): il lavoro della
 * sessione vecchia è stato tolto. La sessione nuova delle azioni riempie questa scheda seguendo REGOLE_COMUNI.md e
 * dashboard/GUIDA_SCHEDA_AZIONI.md.
 */
function Ripartenza() {
  return (
    <div style={{ padding: '24px 16px', maxWidth: 640 }}>
      <h2 style={{ margin: '0 0 8px', fontSize: 22 }}>Azioni: si riparte da zero</h2>
      <p style={{ margin: 0, lineHeight: 1.5 }}>
        Dall&apos;11 dicembre 2026 l&apos;area delle azioni riparte pulita, con le regole comuni a tutte le aree. Qui compariranno le
        strategie della sessione nuova.
      </p>
    </div>
  );
}

export const AREA_AZIONI: Area = {
  id: 'azioni',
  nome: 'Azioni',
  pagine: [{ id: 'strategie', nome: 'Strategie', Contenuto: () => <Ripartenza /> }],
};
