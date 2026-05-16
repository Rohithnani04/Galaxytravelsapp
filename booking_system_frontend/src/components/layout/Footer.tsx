import { LogoGithub, Favorite } from '@carbon/icons-react';

export const Footer = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="mt-auto border-t" style={{ 
      borderColor: 'var(--cds-border-subtle-01)',
      backgroundColor: 'var(--cds-layer-01)'
    }}>
      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          {/* Copyright */}
          <div style={{ color: 'var(--cds-text-secondary)' }} className="text-sm">
            © {currentYear} Galaxium Travels. All rights reserved.
          </div>

          {/* Made with love */}
          <div className="flex items-center gap-2 text-sm" style={{ color: 'var(--cds-text-secondary)' }}>
            <span>Made with</span>
            <Favorite size={16} style={{ color: 'var(--cds-support-error)' }} />
            <span>for travelers</span>
          </div>

          {/* Links */}
          <div className="flex items-center gap-4">
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: 'var(--cds-text-secondary)' }}
              className="hover:opacity-80 transition-opacity"
            >
              <LogoGithub size={20} />
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};

// Made with Bob
