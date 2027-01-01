'use client';

import type { AreaDomande } from '../lib/domande';
import { useStatoCrypto } from '../lib/strategie';
import type { Area, Pagina, PropsPagina } from './aree';
import Agenti from './agenti/Agenti';
import DettagliAzioni from './dettagli/DettagliAzioni';
import Domande, { ContoDomande, Passato } from './domande/Domande';
import { useAzioni } from './stock/dati';
import StrategieAzioni from './strategie/StrategieAzioni';

/**
 * Quello che le due aree hanno in comune e che si aggiunge da fuori (30 dicembre 2026): la pagina «Agenti», uguale per crypto e azioni, e le pagine Strategie e
 * Dettagli delle azioni con la stessa cornice delle crypto (strategie/StrategieAzioni.tsx, dettagli/DettagliAzioni.tsx). Leggono i dati e i pannelli dei conti
 * da `stock/`, che resta della sessione delle azioni: `stock/Strategie.tsx` e `stock/Dettagli.tsx` non si vedono più.
 */
function AgentiCrypto() {
  return <Agenti area="crypto" battito={useStatoCrypto().battito} />;
}

function AgentiAzioni() {
  const { dati } = useAzioni();
  return <Agenti area="azioni" battito={dati?.battito ?? null} />;
}

export const pagina = (Contenuto: Pagina['Contenuto']): Pagina => ({
  id: 'agenti', nome: 'Agenti', Contenuto,
  icona: (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="3" /><circle cx="12" cy="3.5" r="1.6" /><circle cx="19.5" cy="16" r="1.6" /><circle cx="4.5" cy="16" r="1.6" /><path d="M12 5.5v3M14.7 13.5l3.2 1.7M9.3 13.5l-3.2 1.7" />
    </svg>
  ),
});

export const domande = (area: AreaDomande): Pagina => ({
  id: 'domande', nome: 'Domande', Contenuto: () => <Domande area={area} />, Conto: () => <ContoDomande area={area} />,
  icona: (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M4 5h16v11H9l-5 4V5z" /><path d="M10 9a2 2 0 1 1 2.6 1.9c-.4.2-.6.5-.6 1M12 13.7v.01" />
    </svg>
  ),
});

/** Le pagine «Agenti» e «Domande per te» dopo i Dettagli, e al posto delle pagine con lo stesso nome quelle in `nuove`. */
function conAgenti(area: Area, Contenuto: Pagina['Contenuto'], nuove: Record<string, Pagina['Contenuto']> = {}): Area {
  const quale = area.id === 'azioni' ? 'azioni' : 'crypto';
  const conPassato = (p: Pagina): Pagina => ({ ...p, Contenuto: (props: PropsPagina) => <><Passato area={quale} /><p.Contenuto {...props} /></> });
  const pagine = area.pagine.map((p) => (nuove[p.id] ? { ...p, Contenuto: nuove[p.id] } : p.id === 'archivio' ? conPassato(p) : p));
  const dopo = pagine.findIndex((p) => p.id === 'dettagli') + 1;
  return { ...area, Conto: () => <ContoDomande area={quale} />, pagine: [...pagine.slice(0, dopo), pagina(Contenuto), domande(quale), ...pagine.slice(dopo)] };
}

export const conAggiunteCrypto = (area: Area) => conAgenti(area, AgentiCrypto);
export const conAggiunteAzioni = (area: Area) => conAgenti(area, AgentiAzioni, {
  strategie: () => <StrategieAzioni />,
  dettagli: ({ resto, vai }: PropsPagina) => <DettagliAzioni pagina={resto[0]} onPagina={(p) => vai([p])} />,
});
