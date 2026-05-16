import { TextInput, type TextInputProps } from '@carbon/react';

interface InputProps extends Omit<TextInputProps, 'id' | 'labelText' | 'invalid' | 'invalidText'> {
  label?: string;
  error?: string;
  id?: string;
}

export const Input = ({ label, error, className, id, ...props }: InputProps) => {
  return (
    <TextInput
      id={id || label?.toLowerCase().replace(/\s+/g, '-') || 'input'}
      labelText={label}
      invalid={!!error}
      invalidText={error}
      className={className}
      {...props}
    />
  );
};

// Made with Bob
