import { Button as CarbonButton } from '@carbon/react';

interface ButtonProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
  onClick?: () => void;
  disabled?: boolean;
  type?: 'button' | 'submit' | 'reset';
  className?: string;
}

export const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  disabled,
  type = 'button',
  onClick,
  className,
}: ButtonProps) => {
  const carbonKind = variant === 'danger' ? 'danger' : variant;
  
  return (
    <CarbonButton
      kind={carbonKind}
      size={size}
      disabled={disabled || isLoading}
      type={type}
      onClick={onClick}
      className={className}
    >
      {isLoading ? 'Loading...' : children}
    </CarbonButton>
  );
};

// Made with Bob
