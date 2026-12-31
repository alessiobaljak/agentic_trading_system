import type { ReactNode } from 'react';
import type { IdAgente } from '../../lib/agenti';

/** Un segno per agente, a tratto, 24×24. */
const SEGNI: Record<IdAgente, ReactNode> = {
  sessione: <><circle cx="12" cy="12" r="3.2" /><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1" /></>,
  tu: <><circle cx="12" cy="8" r="3.6" /><path d="M4.8 20c.8-4 3.6-6 7.2-6s6.4 2 7.2 6" /></>,
  scout: <><circle cx="10.5" cy="10.5" r="6" /><path d="M15 15l5.5 5.5M10.5 7.5v6M7.5 10.5h6" /></>,
  ricercatore: <><path d="M9.5 3.5h5M10.5 3.5v5.5L5 18.5a1.5 1.5 0 0 0 1.3 2.2h11.4a1.5 1.5 0 0 0 1.3-2.2L13.5 9V3.5" /><path d="M7.8 14.5h8.4" /></>,
  revisore: <><path d="M12 3l7.5 3v5.5c0 4.7-3.2 8-7.5 9.5-4.3-1.5-7.5-4.8-7.5-9.5V6L12 3z" /><path d="M8.5 12l2.5 2.5 4.5-5" /></>,
  regista: <><path d="M5 4v7M5 15v5M12 4v3M12 11v9M19 4v9M19 17v3" /><circle cx="5" cy="13" r="2" /><circle cx="12" cy="9" r="2" /><circle cx="19" cy="15" r="2" /></>,
  ordini: <><rect x="5" y="10.5" width="14" height="10" rx="1.5" /><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3M12 14.5v2.5" /></>,
  installatore: <><path d="M12 3.5v10M8 9.5l4 4 4-4" /><path d="M4.5 15v4a1.5 1.5 0 0 0 1.5 1.5h12a1.5 1.5 0 0 0 1.5-1.5v-4" /></>,
  macchina: <><rect x="7" y="7" width="10" height="10" rx="1.5" /><path d="M10 3.5V7M14 3.5V7M10 17v3.5M14 17v3.5M3.5 10H7M3.5 14H7M17 10h3.5M17 14h3.5" /></>,
  confronto: <><path d="M12 4v16M7.5 20h9M4 7h16M4 7l-1.8 6.5a3 3 0 0 0 5.6 0L6 7M18 7l-1.8 6.5a3 3 0 0 0 5.6 0L20 7" /></>,
  miglioratore: <><path d="M4 18l6-6 3.5 3.5L20 8" /><path d="M14.5 8H20v5.5" /></>,
  allocatore: <><path d="M12 3.5a8.5 8.5 0 1 0 8.5 8.5H12V3.5z" /><path d="M15.5 3.8a8.5 8.5 0 0 1 4.7 4.7h-4.7V3.8z" /></>,
};

export default function Segno({ di, lato = 22 }: { di: IdAgente; lato?: number }) {
  return (
    <svg viewBox="0 0 24 24" width={lato} height={lato} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"
      aria-hidden="true">{SEGNI[di]}</svg>
  );
}
