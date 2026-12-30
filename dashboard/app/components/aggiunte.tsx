'use client';

import { useStatoCrypto } from '../lib/strategie';
import type { Area, Pagina, PropsPagina } from './aree';
import Agenti from './agenti/Agenti';
import QuadroAzioni from './quadro/QuadroAzioni';
import { useAzioni } from './stock/dati';

/**
 * Quello che le due aree hanno in comune e che si aggiunge da fuori (30 dicembre 2026): la pagina «Agenti», uguale per crypto e azioni, e il quadro in cima
 * alle Strategie delle azioni (quello delle crypto sta nella loro pagina). I file in `stock/` restano della sessione delle azioni.
 */
function AgentiCrypto() {
  return <Agenti area="crypto" battito={useStatoCrypto().battito} />;
}

function AgentiAzioni() {
  const { dati } = useAzioni();
  return <Agenti area="azioni" battito={dati?.battito ?? null} />;
}

const pagina = (Contenuto: Pagina['Contenuto']): Pagina => ({
  id: 'agenti', nome: 'Agenti', Contenuto,
  icona: (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="3" /><circle cx="12" cy="3.5" r="1.6" /><circle cx="19.5" cy="16" r="1.6" /><circle cx="4.5" cy="16" r="1.6" /><path d="M12 5.5v3M14.7 13.5l3.2 1.7M9.3 13.5l-3.2 1.7" />
    </svg>
  ),
});

/** La pagina «Agenti» dopo i Dettagli, e sopra le Strategie quello che si passa in `sopra`. */
function conAgenti(area: Area, Contenuto: Pagina['Contenuto'], Sopra?: () => JSX.Element): Area {
  const pagine = area.pagine.map((p) => {
    if (p.id !== 'strategie' || !Sopra) return p;
    const Sotto = p.Contenuto;
    return { ...p, Contenuto: (props: PropsPagina) => <><Sopra /><Sotto {...props} /></> };
  });
  const dopo = pagine.findIndex((p) => p.id === 'dettagli') + 1;
  return { ...area, pagine: [...pagine.slice(0, dopo), pagina(Contenuto), ...pagine.slice(dopo)] };
}

export const conAggiunteCrypto = (area: Area) => conAgenti(area, AgentiCrypto);
export const conAggiunteAzioni = (area: Area) => conAgenti(area, AgentiAzioni, QuadroAzioni);
