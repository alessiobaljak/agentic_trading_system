'use client';

import type { ReactNode } from 'react';
import { Info } from './Info';

/**
 * Il pannello bianco con il titolo e i riquadri grigi dei numeri: i due mattoni delle pagine di dettaglio, uguali per crypto e azioni (24
 * dicembre 2026, il proprietario: «crypto e azioni abbiano lo stesso design style e look and feel»). Prima stavano dentro Dettagli.tsx.
 */
export function Pannello({ titolo, colore, info, destra, etichetta, children }: {
  titolo: ReactNode;
  /** il segno del colore davanti al titolo (per una strategia o un conto) */
  colore?: string;
  info?: ReactNode;
  destra?: ReactNode;
  /** l'etichetta a destra, per esempio `<span className="cr-etichetta demo">…</span>` */
  etichetta?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section className="cr-pannello">
      <div className="cr-pannello-testa">
        {colore && <span className="cr-chiave" style={{ background: colore }} aria-hidden="true" />}
        <h2>{titolo}</h2>
        {info && <Info etichetta={`che cos'è: ${typeof titolo === 'string' ? titolo : 'questo pannello'}`}>{info}</Info>}
        {destra && <span className="cr-pannello-destra">{destra}</span>}
        {etichetta}
      </div>
      {children}
    </section>
  );
}

/** Un numero con il suo nome sopra; `sotto` è una riga piccola di contorno («partenza 10.000 $»). */
export function Riquadro({ nome, valore, cls, info, sotto }: {
  nome: string; valore: ReactNode; cls?: string; info?: ReactNode; sotto?: ReactNode;
}) {
  return (
    <div className="cr-riquadro">
      <span>{nome}{info && <Info etichetta={`che cos'è: ${nome}`}>{info}</Info>}</span>
      <b className={cls}>{valore}</b>
      {sotto && <small className="cr-riquadro-sotto">{sotto}</small>}
    </div>
  );
}
