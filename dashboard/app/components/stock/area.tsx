'use client';

import type { ReactNode } from 'react';
import type { Area, PropsPagina } from '../aree';
import DettagliAzioni from '../dettagli/DettagliAzioni';
import StrategieAzioni from '../strategie/StrategieAzioni';
import Archivio, { SEZIONI, type Sezione } from './Archivio';
import StatoAzioni from './Stato';

/**
 * L'area Azioni (sessione «trading stock», ripartita da zero l'11 dicembre 2026), speculare all'area Crypto (crypto/area.tsx; il proprietario,
 * 24 dicembre 2026: «stock deve essere speculare a crypto»): Strategie, poi Dettagli (una strategia alla volta, #azioni/dettagli/<demo1, demo20, 153…>)
 * e l'Archivio di tutte le prove (#azioni/archivio/<prove, promosse, tolte>). In cima a ogni pagina il servizio vivo e gli allarmi dei demo.
 */
function PaginaDettagli({ resto, vai }: PropsPagina) {
  return <DettagliAzioni pagina={resto[0]} onPagina={(p) => vai([p])} />;
}

function PaginaArchivio({ resto, vai }: PropsPagina) {
  const sezione = (SEZIONI.find((s) => s.id === resto[0])?.id ?? 'prove') as Sezione;
  return <Archivio sezione={sezione} onSezione={(s) => vai([s], { sostituisci: true })} />;
}

const icona = (d: ReactNode) => (
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round"
    strokeLinejoin="round" aria-hidden="true">{d}</svg>
);

export const AREA_AZIONI: Area = {
  id: 'azioni',
  nome: 'Azioni',
  Testata: StatoAzioni,
  pagine: [
    { id: 'strategie', nome: 'Strategie', icona: icona(<path d="M3 17l5-6 4 3 5-7 4 4" />), Contenuto: () => <StrategieAzioni /> },
    { id: 'dettagli', nome: 'Dettagli', icona: icona(<><path d="M4 20V10M10 20V4M16 20v-7M22 20H2" /></>), Contenuto: PaginaDettagli },
    { id: 'archivio', nome: 'Archivio', icona: icona(<><path d="M3 4h18v4H3zM5 8v12h14V8M10 12h4" /></>), Contenuto: PaginaArchivio },
  ],
};
