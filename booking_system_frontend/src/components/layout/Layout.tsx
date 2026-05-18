import type { ReactNode } from 'react';
import { Header } from './Header';
import { Footer } from './Footer';
import { Toaster } from 'react-hot-toast';

interface LayoutProps {
  children: ReactNode;
}

export const Layout = ({ children }: LayoutProps) => {
  return (
    <div className="min-h-screen flex flex-col" style={{ backgroundColor: 'var(--cds-background)' }}>
      {/* Toast notifications */}
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: 'var(--cds-layer-02)',
            color: 'var(--cds-text-primary)',
            border: '1px solid var(--cds-border-subtle-01)',
          },
          success: {
            iconTheme: {
              primary: 'var(--cds-support-success)',
              secondary: 'var(--cds-text-primary)',
            },
          },
          error: {
            iconTheme: {
              primary: 'var(--cds-support-error)',
              secondary: 'var(--cds-text-primary)',
            },
          },
        }}
      />
      
      {/* Header */}
      <Header />
      
      {/* Main content */}
      <main className="flex-1 pt-24 pb-8">
        <div className="container mx-auto px-4">
          {children}
        </div>
      </main>
      
      {/* Footer */}
      <Footer />
    </div>
  );
};

// Made with Bob
