import { AlertCircle } from 'lucide-react';

interface RiskChipProps {
  text: string;
  tier: 'HIGH' | 'MEDIUM' | 'LOW';
}

export default function RiskChip({ text, tier }: RiskChipProps) {
  const colors = {
    HIGH: 'bg-rose-50 text-rose-700 border-rose-200/70',
    MEDIUM: 'bg-amber-50 text-amber-700 border-amber-200/70',
    LOW: 'bg-slate-100 text-slate-700 border-slate-200/70',
  };

  const iconColors = {
    HIGH: 'text-rose-500',
    MEDIUM: 'text-amber-500',
    LOW: 'text-slate-500',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-semibold uppercase tracking-wide border ${colors[tier]}`}
    >
      <AlertCircle className={`w-3 h-3 ${iconColors[tier]}`} />
      <span className="tracking-tight">{text}</span>
    </span>
  );
}
