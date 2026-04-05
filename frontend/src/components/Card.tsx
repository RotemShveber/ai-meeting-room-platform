import { motion } from 'framer-motion';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  padding?: 'none' | 'sm' | 'md' | 'lg';
  onClick?: () => void;
  hover?: boolean;
}

export const Card: React.FC<CardProps> = ({
  children,
  className = '',
  padding = 'md',
  onClick,
  hover = false,
}) => {
  const paddingClasses = {
    none: '',
    sm: 'p-3',
    md: 'p-4',
    lg: 'p-6',
  };

  const hoverClasses = hover ? 'hover:shadow-ios-lg cursor-pointer' : '';
  const clickable = onClick ? 'cursor-pointer active:scale-[0.98]' : '';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      onClick={onClick}
      className={`
        bg-white rounded-ios-lg shadow-ios
        ${paddingClasses[padding]}
        ${hoverClasses}
        ${clickable}
        ${className}
        transition-all duration-200
      `}
    >
      {children}
    </motion.div>
  );
};
