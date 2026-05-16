import type { ReactNode } from 'react';
import { Modal as CarbonModal } from '@carbon/react';

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: ReactNode;
  size?: 'xs' | 'sm' | 'md' | 'lg';
}

export const Modal = ({ isOpen, onClose, title, children, size = 'md' }: ModalProps) => {
  return (
    <CarbonModal
      open={isOpen}
      onRequestClose={onClose}
      modalHeading={title}
      size={size}
      passiveModal
    >
      {children}
    </CarbonModal>
  );
};

// Made with Bob
