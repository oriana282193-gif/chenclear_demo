import { ComponentPropsWithoutRef, ReactNode } from 'react';

interface SectionProps extends ComponentPropsWithoutRef<'section'> {
  title: string;
  subtitle?: string;
  children: ReactNode;
}

export function Section({ title, subtitle, children, className = '', ...props }: SectionProps) {
  return (
    <section 
      className={`mb-8 animate-slide-up ${className}`}
      {...props}
    >
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-xl font-bold text-white mb-1">{title}</h2>
          {subtitle && <p className="text-sm text-slate-400">{subtitle}</p>}
        </div>
      </div>
      {children}
    </section>
  );
}
