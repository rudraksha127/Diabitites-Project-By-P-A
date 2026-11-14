import type { Metadata } from 'next';
import './globals.css';
import { ToastProvider } from '@/components/ui/Toast';
import { NavProvider } from '@/components/layout/NavContext';

export const metadata: Metadata = {
  title: 'DiaRisk AI (MIND-DM) — Medication-Aware Longitudinal Diabetes Management',
  description:
    'Continuously monitor, analyze, and predict diabetes risk using medication and long-term continuous patient data. Non-Device CDS (US FDA 520(o) / CDSCO MDR 2017).',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-[#F8FAFC] text-slate-800 font-sans antialiased min-h-screen flex selection:bg-blue-100 selection:text-blue-900">
        <ToastProvider>
          <NavProvider>{children}</NavProvider>
        </ToastProvider>
      </body>
    </html>
  );
}
