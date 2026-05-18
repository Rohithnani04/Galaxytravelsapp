import type { ReactNode } from 'react';
import { Tile, ClickableTile } from '@carbon/react';

interface CardProps {
  children: ReactNode;
  className?: string;
  onClick?: () => void;
}

export const Card = ({ children, className, onClick }: CardProps) => {
  if (onClick) {
    return (
      <ClickableTile className={className} onClick={onClick}>
        {children}
      </ClickableTile>
    );
  }
  
  return (
    <Tile className={className}>
      {children}
    </Tile>
  );
};

// Made with Bob
