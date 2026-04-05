import { forwardRef } from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: React.ReactNode;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, icon, className = '', ...props }, ref) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-ios-gray-700 mb-1.5">
            {label}
          </label>
        )}
        <div className="relative">
          {icon && (
            <div className="absolute left-3 top-1/2 -translate-y-1/2 text-ios-gray-400">
              {icon}
            </div>
          )}
          <input
            ref={ref}
            className={`
              ios-input
              ${icon ? 'pl-10' : ''}
              ${error ? 'border-ios-red focus:ring-ios-red' : ''}
              ${className}
            `}
            {...props}
          />
        </div>
        {error && (
          <p className="mt-1.5 text-sm text-ios-red">{error}</p>
        )}
      </div>
    );
  }
);

Input.displayName = 'Input';
