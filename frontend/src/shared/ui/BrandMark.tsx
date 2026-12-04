import { useId } from "react";

export interface BrandMarkProps {
  size?: number;
  className?: string;
}

/**
 * Emblema vetorial geométrico do BR-ACC representando malha de grafo
 * e núcleo analítico de verificação em qualquer escala (20px–48px).
 */
export function BrandMark({ size = 36, className = "" }: BrandMarkProps) {
  const uid = useId().replace(/:/g, "");
  const bgId = `bracc-bg-${uid}`;
  const coreId = `bracc-core-${uid}`;

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
      className={`shrink-0 ${className}`}
    >
      <defs>
        <linearGradient id={bgId} x1="4" y1="2" x2="36" y2="38" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0f172a" />
          <stop offset="100%" stopColor="#1e293b" />
        </linearGradient>
        <linearGradient id={coreId} x1="15" y1="15" x2="25" y2="25" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#38bdf8" />
          <stop offset="100%" stopColor="#0284c7" />
        </linearGradient>
      </defs>

      <rect width="40" height="40" rx="10" fill={`url(#${bgId})`} />
      <rect
        x="0.75"
        y="0.75"
        width="38.5"
        height="38.5"
        rx="9.25"
        stroke="#ffffff"
        strokeOpacity="0.12"
        strokeWidth="1.5"
      />

      {/* Contorno hexagonal estrutural */}
      <polygon
        points="20,7.5 30.8,13.75 30.8,26.25 20,32.5 9.2,26.25 9.2,13.75"
        stroke="#e2e8f0"
        strokeOpacity="0.88"
        strokeWidth="1.65"
        strokeLinejoin="round"
      />

      {/* Arestas convergentes para o núcleo */}
      <g stroke="#94a3b8" strokeOpacity="0.75" strokeWidth="1.4" strokeLinecap="round">
        <line x1="20" y1="7.5" x2="20" y2="20" />
        <line x1="9.2" y1="26.25" x2="20" y2="20" />
        <line x1="30.8" y1="26.25" x2="20" y2="20" />
      </g>

      {/* Nós periféricos e núcleo analítico */}
      <circle cx="20" cy="7.5" r="2.2" fill="#f8fafc" />
      <circle cx="9.2" cy="26.25" r="2.2" fill="#f8fafc" />
      <circle cx="30.8" cy="26.25" r="2.2" fill="#f8fafc" />
      <circle cx="20" cy="20" r="4" fill={`url(#${coreId})`} stroke="#0f172a" strokeWidth="1.2" />
    </svg>
  );
}
