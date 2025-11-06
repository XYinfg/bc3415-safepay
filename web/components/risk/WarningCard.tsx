'use client';

import { AlertTriangle, Phone, Clock, XCircle } from 'lucide-react';
import type { RiskPayload } from '@/lib/types';

interface WarningCardProps {
  risk: RiskPayload;
  onCtaClick: (cta: string) => void;
}

export default function WarningCard({ risk, onCtaClick }: WarningCardProps) {
  if (!risk?.intervention) return null;

  const { message, ctas } = risk.intervention;

  const isHighRisk = risk.tier === 'HIGH';
  const isMediumRisk = risk.tier === 'MEDIUM';

  return (
    <div className="animate-in fade-in slide-in-from-bottom-4 duration-300">
      {/* HUGE WARNING BANNER */}
      <div
        className={`rounded-3xl shadow-2xl border-4 overflow-hidden ${
          isHighRisk
            ? 'bg-red-50 border-red-500'
            : 'bg-orange-50 border-orange-500'
        }`}
      >
        {/* Header with Icon */}
        <div
          className={`p-8 ${
            isHighRisk
              ? 'bg-gradient-to-r from-red-500 to-red-600'
              : 'bg-gradient-to-r from-orange-500 to-orange-600'
          }`}
        >
          <div className="flex items-center gap-4">
            {isHighRisk ? (
              <div className="bg-white rounded-full p-4">
                <XCircle className="w-12 h-12 text-red-600" />
              </div>
            ) : (
              <div className="bg-white rounded-full p-4">
                <AlertTriangle className="w-12 h-12 text-orange-600" />
              </div>
            )}
            <div className="flex-1">
              <div className="text-white text-sm font-bold uppercase tracking-wide mb-2">
                {risk.tier} RISK DETECTED
              </div>
              <h3 className="text-3xl md:text-4xl font-bold text-white">
                {message.title}
              </h3>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="p-8">
          <p className="text-xl md:text-2xl text-gray-900 font-medium leading-relaxed mb-8">
            {message.body}
          </p>

          {/* Action Buttons - BIG and CLEAR */}
          <div className="space-y-4">
            {ctas?.map((cta) => (
              <CtaButton
                key={cta}
                cta={cta}
                tier={risk.tier}
                onClick={() => onCtaClick(cta)}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function CtaButton({
  cta,
  tier,
  onClick,
}: {
  cta: string;
  tier: string;
  onClick: () => void;
}) {
  const config: Record<string, { label: string; description: string; variant: string; icon?: any }> = {
    COOL_OFF_120S: {
      label: 'Wait 2 Minutes',
      description: 'Take time to verify this payment before proceeding',
      variant: 'primary',
      icon: Clock,
    },
    CALL_BACK: {
      label: 'Call to Verify',
      description: 'Contact the recipient to confirm this request',
      variant: 'secondary',
      icon: Phone,
    },
    PROCEED_ANYWAY: {
      label: 'Continue Anyway',
      description: 'I understand the risks and want to proceed',
      variant: 'danger',
    },
  };

  const btn = config[cta as keyof typeof config] || {
    label: cta,
    description: '',
    variant: 'secondary',
  };

  const variantStyles: Record<string, string> = {
    primary:
      'bg-blue-600 text-white hover:bg-blue-700 border-4 border-blue-700 shadow-xl hover:shadow-2xl',
    secondary:
      'bg-white text-gray-900 hover:bg-gray-50 border-4 border-gray-300 hover:border-gray-400 shadow-lg',
    danger:
      'bg-gray-100 text-gray-700 hover:bg-gray-200 border-4 border-gray-300 hover:border-gray-400',
  };

  return (
    <button
      onClick={onClick}
      className={`w-full p-6 rounded-2xl font-bold text-left transition-all ${
        variantStyles[btn.variant as keyof typeof variantStyles]
      }`}
    >
      <div className="flex items-center gap-4">
        {btn.icon && (
          <div className="flex-shrink-0">
            <btn.icon className="w-8 h-8" />
          </div>
        )}
        <div className="flex-1">
          <div className="text-2xl mb-1">{btn.label}</div>
          {btn.description && (
            <div className="text-sm opacity-80 font-normal">{btn.description}</div>
          )}
        </div>
      </div>
    </button>
  );
}
