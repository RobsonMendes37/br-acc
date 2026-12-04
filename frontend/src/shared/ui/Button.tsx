import type { ButtonHTMLAttributes, ReactNode } from "react";

type Variant = "primary" | "secondary" | "outline" | "ghost" | "danger";
type Size = "sm" | "md" | "mobile";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  children: ReactNode;
}

const VARIANT_CLS: Record<Variant, string> = {
  primary:
    "bg-sky-600 hover:bg-sky-700 text-white border border-sky-700 shadow-2xs",
  secondary:
    "bg-slate-900 hover:bg-slate-800 text-white border border-slate-900 dark:bg-sky-500 dark:text-slate-950 dark:border-sky-400",
  outline:
    "bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-800 dark:text-slate-100 border border-slate-300 dark:border-slate-700 shadow-2xs",
  ghost:
    "bg-transparent hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 border border-transparent",
  danger:
    "bg-red-600 hover:bg-red-700 text-white border border-red-700 shadow-2xs",
};

const SIZE_CLS: Record<Size, string> = {
  sm: "h-8 px-2.5 text-xs rounded-md",
  md: "h-9 px-3.5 text-xs rounded-md",
  mobile: "min-h-12 px-4 text-sm rounded-lg",
};

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  type = "button",
  children,
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center gap-1.5 font-semibold transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap ${VARIANT_CLS[variant]} ${SIZE_CLS[size]} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
