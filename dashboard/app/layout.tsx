import type { Metadata, Viewport } from 'next';
import localFont from 'next/font/local';
import './globals.css';

/** Saira (Omnibus-Type, licenza aperta in fonts/LICENZA-SAIRA.txt): un carattere solo, stretto per i nomi e largo per i numeri. Sta nel repository: niente rete. */
const saira = localFont({ src: './fonts/saira.woff2', weight: '100 900', variable: '--saira', declarations: [{ prop: 'font-stretch', value: '50% 125%' }] });

export const metadata: Metadata = {
  title: 'Plancia',
  description: 'Come stanno andando le strategie, crypto e azioni: paper, conti demo, conto vero (spento). Niente soldi veri.',
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: '#071824',
};

/** Scuro di serie (30 dicembre 2026); il chiaro solo se scelto su questo dispositivo. Prima del primo disegno, così non lampeggia. */
const TEMA = `try{if(localStorage.getItem('tema2')==='chiaro')delete document.documentElement.dataset.theme}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="it" data-theme="dark" className={saira.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: TEMA }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
