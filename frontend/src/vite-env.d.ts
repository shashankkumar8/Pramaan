/// <reference types="vite/client" />

declare module 'lucide-react' {
  import type { ForwardRefExoticComponent, RefAttributes, SVGProps } from 'react';

  export interface LucideProps extends SVGProps<SVGSVGElement> {
    size?: string | number;
    absoluteStrokeWidth?: boolean;
  }

  export type LucideIcon = ForwardRefExoticComponent<
    Omit<LucideProps, 'ref'> & RefAttributes<SVGSVGElement>
  >;

  export const Activity: LucideIcon;
  export const AlertTriangle: LucideIcon;
  export const ArrowDownRight: LucideIcon;
  export const ArrowLeft: LucideIcon;
  export const ArrowRight: LucideIcon;
  export const ArrowUpRight: LucideIcon;
  export const BarChart3: LucideIcon;
  export const Briefcase: LucideIcon;
  export const CheckCircle2: LucideIcon;
  export const ChevronDown: LucideIcon;
  export const ChevronUp: LucideIcon;
  export const Compass: LucideIcon;
  export const Cpu: LucideIcon;
  export const Download: LucideIcon;
  export const ExternalLink: LucideIcon;
  export const FileCheck2: LucideIcon;
  export const FileSearch: LucideIcon;
  export const GitCompare: LucideIcon;
  export const Layers: LucideIcon;
  export const LineChart: LucideIcon;
  export const Lock: LucideIcon;
  export const Play: LucideIcon;
  export const Plus: LucideIcon;
  export const RotateCcw: LucideIcon;
  export const Scale: LucideIcon;
  export const Search: LucideIcon;
  export const Shield: LucideIcon;
  export const ShieldAlert: LucideIcon;
  export const ShieldCheck: LucideIcon;
  export const Square: LucideIcon;
  export const Table2: LucideIcon;
  export const Trash2: LucideIcon;
  export const TrendingDown: LucideIcon;
  export const UserCheck: LucideIcon;
  export const Volume2: LucideIcon;
  export const Zap: LucideIcon;
}

declare module 'lucide-react' {
  export const AudioLines: LucideIcon;
  export const BadgeCheck: LucideIcon;
  export const BookOpen: LucideIcon;
  export const Boxes: LucideIcon;
  export const CircleDot: LucideIcon;
  export const Fingerprint: LucideIcon;
  export const GitBranch: LucideIcon;
  export const Landmark: LucideIcon;
  export const LockKeyhole: LucideIcon;
  export const Sparkles: LucideIcon;
  export const Workflow: LucideIcon;
}
