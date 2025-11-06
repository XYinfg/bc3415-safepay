'use client';

import { useState, type ComponentType } from 'react';
import { usePaymentQuote } from '@/hooks/usePaymentQuote';
import { usePaymentExecute } from '@/hooks/usePaymentExecute';
import { logClientEvent } from '@/lib/api';
import WarningCard from '@/components/risk/WarningCard';
import CoolOffTimer from '@/components/risk/CoolOffTimer';
import CallBackModal from '@/components/risk/CallBackModal';
import RiskChip from '@/components/risk/RiskChip';
import type { Beneficiary, QuoteResponse, RiskPayload } from '@/lib/types';
import { CANONICAL_REASON_COPY } from '@/lib/constants';
import { CheckCircle2, Loader2, Send, ArrowRight, Activity, Gauge, Shield, ClipboardList } from 'lucide-react';

type VendorSource = NonNullable<RiskPayload['vendor_sources']>[number];
type PaymentState =
  | 'idle'
  | 'quoting'
  | 'warning_shown'
  | 'cool_off'
  | 'executing'
  | 'complete';

interface PaymentFormProps {
  userId: string;
  beneficiaries: Beneficiary[];
  presetAmount?: number;
  presetMemo?: string;
  presetBeneficiaryId?: string;
}

export default function PaymentForm({
  userId,
  beneficiaries,
  presetAmount,
  presetMemo,
  presetBeneficiaryId,
}: PaymentFormProps) {
  const [state, setState] = useState<PaymentState>('idle');
  const [formData, setFormData] = useState({
    beneficiaryId: presetBeneficiaryId || '',
    amount: presetAmount?.toString() || '',
    memo: presetMemo || '',
  });
  const [quoteResponse, setQuoteResponse] = useState<QuoteResponse | null>(null);
  const [showCallBackModal, setShowCallBackModal] = useState(false);
  const [paymentId, setPaymentId] = useState<string | null>(null);

  const quoteMutation = usePaymentQuote();
  const executeMutation = usePaymentExecute();

  const selectedBeneficiary = beneficiaries.find((b) => b.id === formData.beneficiaryId);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setState('quoting');

    if (!selectedBeneficiary) {
      alert('Please select a recipient');
      setState('idle');
      return;
    }

    try {
      const response = await quoteMutation.mutateAsync({
        user_id: userId,
        beneficiary: {
          id: selectedBeneficiary.id,
          name: selectedBeneficiary.name,
          acct_ref: selectedBeneficiary.acct_ref,
        },
        amount: parseFloat(formData.amount),
        currency: 'SGD',
        memo: formData.memo,
        device: {
          fingerprint: 'web-demo-' + Date.now(),
          ip_address: '127.0.0.1',
          user_agent: navigator.userAgent,
        },
      });

      setQuoteResponse(response);

      if (response.risk?.intervention) {
        await logClientEvent({
          event: 'SHOW_WARNING',
          payment_id: response.quote_id,
          meta: { tier: response.risk.tier, score: response.risk.score },
        });
      }

      if (response.risk && (response.risk.tier === 'HIGH' || response.risk.tier === 'MEDIUM')) {
        setState('warning_shown');
      } else {
        executePayment(response.quote_id);
      }
    } catch (error) {
      console.error('Quote failed:', error);
      alert('Failed to process payment. Please try again.');
      setState('idle');
    }
  };

  const handleCtaClick = async (cta: string) => {
    if (!quoteResponse) return;

    await logClientEvent({
      event: 'CTA_CLICK',
      payment_id: quoteResponse.quote_id,
      meta: { cta },
    });

    switch (cta) {
      case 'COOL_OFF_120S':
        setState('cool_off');
        await logClientEvent({
          event: 'START_COOL_OFF',
          payment_id: quoteResponse.quote_id,
          meta: { duration: 120 },
        });
        break;
      case 'CALL_BACK':
        setShowCallBackModal(true);
        break;
      case 'PROCEED_ANYWAY':
        await logClientEvent({
          event: 'CLICK_PROCEED',
          payment_id: quoteResponse.quote_id,
        });
        executePayment(quoteResponse.quote_id);
        break;
    }
  };

  const executePayment = async (quoteId: string) => {
    setState('executing');

    try {
      const result = await executeMutation.mutateAsync({ quote_id: quoteId });
      setPaymentId(result.payment_id);
      setState('complete');
    } catch (error) {
      console.error('Execution failed:', error);
      alert('Failed to execute payment. Please try again.');
      setState('warning_shown');
    }
  };

  const handleCoolOffComplete = async () => {
    if (quoteResponse) {
      await logClientEvent({
        event: 'COMPLETE_COOL_OFF',
        payment_id: quoteResponse.quote_id,
      });
      executePayment(quoteResponse.quote_id);
    }
  };

  const handleCallBack = async () => {
    if (quoteResponse) {
      await logClientEvent({
        event: 'CLICK_CALL_BACK',
        payment_id: quoteResponse.quote_id,
      });
    }
  };

  const resetFlow = () => {
    setState('idle');
    setQuoteResponse(null);
    setPaymentId(null);
    setFormData({ beneficiaryId: '', amount: '', memo: '' });
  };

  // SUCCESS STATE
  if (state === 'complete') {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-3xl shadow-2xl p-12 text-center border-2 border-green-200">
          <div className="bg-green-100 w-24 h-24 rounded-full flex items-center justify-center mx-auto mb-6">
            <CheckCircle2 className="w-14 h-14 text-green-600" />
          </div>
          <h2 className="text-4xl font-bold text-gray-900 mb-4">Payment Successful!</h2>
          <p className="text-xl text-gray-600 mb-8">
            Your payment has been processed securely
          </p>
          {paymentId && (
            <div className="bg-gray-50 rounded-2xl p-6 mb-8">
              <p className="text-sm font-semibold text-gray-500 mb-2">Transaction ID</p>
              <p className="font-mono text-sm text-gray-700 break-all">{paymentId}</p>
            </div>
          )}
          <button
            onClick={resetFlow}
            className="bg-blue-600 text-white px-8 py-4 rounded-xl text-lg font-semibold hover:bg-blue-700 transition shadow-lg hover:shadow-xl"
          >
            Make Another Payment
          </button>
        </div>
      </div>
    );
  }

  const risk = quoteResponse?.risk;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="grid gap-6 lg:grid-cols-[1.6fr,1.4fr]">
        {/* PAYMENT FORM */}
        <div className="bg-white rounded-3xl shadow-xl p-8 border border-gray-200">
          <div className="mb-8">
            <h2 className="text-3xl font-bold text-gray-900 mb-2">Send Money</h2>
            <p className="text-gray-600 text-lg">
              Step through the payment as your users would. The panel on the right exposes what our copilot sees.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <FieldBlock
              label="Who are you paying?"
              description="SafePay recognises returning payees and treats new ones with extra scrutiny."
            >
              <select
                value={formData.beneficiaryId}
                onChange={(e) => setFormData({ ...formData, beneficiaryId: e.target.value })}
                required
                disabled={state !== 'idle'}
                className="w-full px-5 py-4 text-lg border-2 border-gray-300 rounded-2xl focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-100 disabled:bg-gray-100 disabled:text-gray-500 transition"
              >
                <option value="">Choose a recipient...</option>
                {beneficiaries.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.name}
                  </option>
                ))}
              </select>
            </FieldBlock>

            <FieldBlock
              label="Transfer amount"
              description="Behavioural models compare this to the customer’s historical baseline in real time."
            >
              <div className="relative">
                <span className="absolute left-6 top-1/2 -translate-y-1/2 text-gray-400 text-2xl font-bold pointer-events-none">
                  $
                </span>
                <input
                  type="number"
                  value={formData.amount}
                  onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                  required
                  min="0.01"
                  step="0.01"
                  placeholder="0.00"
                  disabled={state !== 'idle'}
                  className="w-full pl-16 pr-5 py-4 text-2xl font-bold border-2 border-gray-300 rounded-2xl focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-100 disabled:bg-gray-100 disabled:text-gray-500 transition"
                />
              </div>
            </FieldBlock>

            <FieldBlock
              label="Payment note"
              description="We detect scam language to trigger behavioural nudges and audit evidence."
              optional
            >
              <input
                type="text"
                value={formData.memo}
                onChange={(e) => setFormData({ ...formData, memo: e.target.value })}
                placeholder="e.g., Dinner, rent, urgent refund…"
                disabled={state !== 'idle'}
                className="w-full px-5 py-4 text-lg border-2 border-gray-300 rounded-2xl focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-100 disabled:bg-gray-100 disabled:text-gray-500 transition"
              />
            </FieldBlock>

            <button
              type="submit"
              disabled={state !== 'idle'}
              className="w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white py-5 rounded-2xl text-xl font-bold hover:from-blue-700 hover:to-blue-800 disabled:from-gray-400 disabled:to-gray-400 flex items-center justify-center gap-3 shadow-xl hover:shadow-2xl transition-all disabled:cursor-not-allowed"
            >
              {state === 'quoting' ? (
                <>
                  <Loader2 className="w-6 h-6 animate-spin" />
                  Running orchestration...
                </>
              ) : (
                <>
                  Send Payment
                  <ArrowRight className="w-6 h-6" />
                </>
              )}
            </button>
          </form>
        </div>

        <InsightsPanel
          risk={risk}
          selectedBeneficiary={selectedBeneficiary}
          quoteResponse={quoteResponse}
        />
      </div>

      {/* WARNING CARD */}
      {state === 'warning_shown' && quoteResponse?.risk?.intervention && (
        <WarningCard risk={quoteResponse.risk} onCtaClick={handleCtaClick} />
      )}

      {/* COOL OFF TIMER */}
      {state === 'cool_off' && (
        <CoolOffTimer duration={120} onComplete={handleCoolOffComplete} />
      )}

      {/* EXECUTING STATE */}
      {state === 'executing' && (
        <div className="bg-white rounded-3xl shadow-2xl p-12 text-center border border-gray-200">
          <Loader2 className="w-16 h-16 animate-spin text-blue-600 mx-auto mb-6" />
          <h3 className="text-2xl font-bold text-gray-900 mb-3">Processing Payment...</h3>
          <p className="text-lg text-gray-600">
            Please wait while we securely process your transaction
          </p>
        </div>
      )}

      <CallBackModal
        isOpen={showCallBackModal}
        onClose={() => setShowCallBackModal(false)}
        beneficiaryName={selectedBeneficiary?.name || ''}
        beneficiaryPhone={selectedBeneficiary?.phone}
        onCall={handleCallBack}
      />
    </div>
  );
}
function FieldBlock({
  label,
  description,
  optional,
  children,
}: {
  label: string;
  description?: string;
  optional?: boolean;
  children: React.ReactNode;
}) {
  return (
    <div className="space-y-2">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-lg font-bold text-gray-900">
            {label}{' '}
            {optional && <span className="text-gray-400 text-base font-normal">(optional)</span>}
          </p>
          {description && <p className="text-sm text-gray-500 mt-1">{description}</p>}
        </div>
      </div>
      {children}
    </div>
  );
}

function InsightsPanel({
  risk,
  selectedBeneficiary,
  quoteResponse,
}: {
  risk?: RiskPayload | null;
  selectedBeneficiary?: Beneficiary;
  quoteResponse: QuoteResponse | null;
}) {
  if (!risk) {
    return (
      <div className="bg-slate-950 text-slate-50 rounded-3xl shadow-xl p-8 border border-slate-800 space-y-6">
        <header className="space-y-3">
          <h3 className="text-2xl font-semibold text-white">Decision telemetry</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            Run a scenario to see the composite score, vendor inputs, behavioural features, and policy trigger that
            drive every on-screen warning. This mirrors the evidence package you hand to operations or regulators.
          </p>
        </header>
        <ul className="space-y-3 text-sm text-slate-300">
          <li className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
            Step 1 — Submit a payment. We ingest your models, CoP result, and behavioural context in &lt;150 ms.
          </li>
          <li className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
            Step 2 — Review the scoring rationale: which vendors fired, how far the amount is from baseline, device and
            memo signals, and the policy version invoked.
          </li>
          <li className="bg-slate-900/70 border border-slate-800 rounded-xl p-4">
            Step 3 — Trigger CTAs to watch audit events stream back for reimbursement evidence (PSR/SRF ready).
          </li>
        </ul>
      </div>
    );
  }

  const scorePercent = Math.round(risk.score * 100);
  const canonicalReasons = risk.canonical_reasons || [];
  const vendorSources = risk.vendor_sources || [];
  const featureHighlights = extractFeatureHighlights(risk.features || {});

  return (
    <div className="bg-slate-950 text-slate-50 rounded-3xl shadow-xl p-8 border border-slate-800 space-y-6">
      <header className="space-y-3">
        <p className="text-xs uppercase tracking-[0.25em] text-blue-300 font-semibold">
          Decision transparency
        </p>
        <div className="flex items-end justify-between gap-4">
          <div>
            <h3 className="text-3xl font-semibold text-white">
              {risk.tier === 'LOW' ? 'Payment looks safe' : `${risk.tier} risk detected`}
            </h3>
            <p className="text-sm text-slate-300 mt-1">
              Score {scorePercent}/100 • Policy {risk.policy_version ?? 'n/a'} •  latency{' '}
              {Math.round(risk.latency_ms)} ms
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm uppercase tracking-widest text-slate-400 font-semibold">
              Composite score
            </p>
            <div className="flex items-baseline gap-1">
              <span className="text-4xl font-extrabold text-white">{scorePercent}</span>
              <span className="text-sm text-slate-400">/100</span>
            </div>
          </div>
        </div>
        {selectedBeneficiary && (
          <p className="text-xs text-slate-400">
            Beneficiary: <span className="text-slate-100 font-semibold">{selectedBeneficiary.name}</span>{' '}
            ({selectedBeneficiary.acct_ref || 'acct ref unavailable'})
          </p>
        )}
        <p className="text-sm text-slate-200 leading-relaxed">{risk.explanation}</p>
        <div className="flex flex-wrap gap-2">
          {canonicalReasons.map((reason) => (
            <RiskChip
              key={reason}
              tier={risk.tier}
              text={CANONICAL_REASON_COPY[reason] ?? reason.replace(/_/g, ' ')}
            />
          ))}
          {risk.cop_result && (
            <RiskChip tier={risk.tier} text={`CoP: ${formatCopResult(risk.cop_result)}`} />
          )}
        </div>
      </header>

      <section className="space-y-4">
        <SectionHeader
          icon={Gauge}
          title="Vendor intelligence replay"
          subtitle="Six third-party scores fused into a single decision. No rip-and-replace of your existing models."
        />
        <VendorTable sources={vendorSources} />
      </section>

      <section className="space-y-4">
        <SectionHeader
          icon={Activity}
          title="Behavioural & context features"
          subtitle="Derived from customer history, channel telemetry, and free-text analysis."
        />
        <ul className="space-y-3">
          {featureHighlights.map((item) => (
            <li key={item.label} className="bg-slate-900/70 border border-slate-800 rounded-xl p-3">
              <p className="text-sm font-semibold text-slate-100">{item.label}</p>
              <p className="text-xs text-slate-300 mt-1">{item.description}</p>
            </li>
          ))}
        </ul>
      </section>

      <section className="space-y-4">
        <SectionHeader
          icon={Shield}
          title="Policy controls & auditability"
          subtitle="Policy-as-code drives CTAs. Each visual element ties back to a logged event."
        />
        <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 text-xs text-slate-300 space-y-2">
          <p>
            <strong className="text-slate-100">Policy version:</strong> {risk.policy_version ?? 'n/a'}
          </p>
          {risk.intervention ? (
            <p>
              CTAs triggered: <span className="text-slate-100">{risk.intervention.ctas.join(', ')}</span>.
              Every click is written to <code className="font-mono">audit_log</code> for regulatory traceability.
            </p>
          ) : (
            <p>
              No intervention required. The decision is still logged for explainability and reimbursement evidence.
            </p>
          )}
        </div>
      </section>

      {quoteResponse && (
        <section className="space-y-4">
        <SectionHeader
          icon={ClipboardList}
          title="Audit events"
          subtitle="Every warning and CTA click is persisted for reimbursement and compliance investigations."
        />
          <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 text-xs text-slate-300 space-y-1">
            <p>
              <strong className="text-slate-100">Quote ID:</strong> {quoteResponse.quote_id}
            </p>
            <p>
              Event types pushed: <code className="font-mono">SHOW_WARNING</code>,{' '}
              <code className="font-mono">CTA_CLICK</code>, <code className="font-mono">COMPLETE_COOL_OFF</code>.
              Use them to evidence customer journey and reimbursement decisions.
            </p>
          </div>
        </section>
      )}

    </div>
  );
}

function VendorTable({ sources }: { sources: VendorSource[] }) {
  if (!sources.length) {
    return (
      <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 text-xs text-slate-300">
        Vendor scores are simulated in this demo. Connect your production feeds (Falcon, Actimize, CoP, etc.) to power the fusion layer.
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {sources.map((source) => (
        <div
          key={source.vendor}
          className="flex flex-col gap-2 bg-slate-900/70 border border-slate-800 rounded-xl p-4"
        >
          <div className="flex items-center justify-between">
            <p className="text-sm font-semibold text-slate-100">{source.vendor}</p>
            <p className="text-xs text-slate-400">
              Score {(source.score * 100).toFixed(0)}/100 • {source.latency_ms} ms
            </p>
          </div>
          <p className="text-xs text-slate-300">
            Reasons:{' '}
            {source.reasons.length > 0
              ? source.reasons.map((r) => formatVendorReason(r)).join(', ')
              : 'No risk flags returned'}
          </p>
        </div>
      ))}
    </div>
  );
}

function SectionHeader({
  icon: Icon,
  title,
  subtitle,
}: {
  icon: ComponentType<{ className?: string }>;
  title: string;
  subtitle: string;
}) {
  return (
    <div className="flex items-start gap-3">
      <div className="bg-blue-500/10 text-blue-200 rounded-xl w-10 h-10 flex items-center justify-center">
        <Icon className="w-5 h-5" />
      </div>
      <div>
        <p className="text-sm font-semibold text-slate-100">{title}</p>
        <p className="text-xs text-slate-400">{subtitle}</p>
      </div>
    </div>
  );
}

function formatVendorReason(reason: string) {
  if (CANONICAL_REASON_COPY[reason as keyof typeof CANONICAL_REASON_COPY]) {
    return CANONICAL_REASON_COPY[reason as keyof typeof CANONICAL_REASON_COPY];
  }
  return reason.replace(/::/g, ' → ').replace(/_/g, ' ').toLowerCase().replace(/^\w/, (c) => c.toUpperCase());
}

function extractFeatureHighlights(features: Record<string, any>) {
  const highlights: Array<{ label: string; description: string }> = [];

  if (typeof features.amount_multiplier === 'number') {
    const z = typeof features.amount_z_score === 'number' ? features.amount_z_score : null;
    highlights.push({
      label: 'Amount vs personal baseline',
      description: `This transfer is ${features.amount_multiplier.toFixed(1)}× the customer’s usual amount${z !== null ? ` (z-score ${z.toFixed(2)})` : ''}.`,
    });
  }

  if (typeof features.beneficiary_payment_count === 'number') {
    const count = features.beneficiary_payment_count;
    highlights.push({
      label: 'Relationship age',
      description:
        count > 0
          ? `We’ve executed ${count} prior payment${count === 1 ? '' : 's'} to this beneficiary over ${features.beneficiary_age_days ?? 0} days.`
          : 'No executed payments found for this payee – treated as first-time/unknown.',
    });
  }

  if (features.is_known_beneficiary === false) {
    highlights.push({
      label: 'Escalation as new beneficiary',
      description: 'Missing historical trust signals triggers vendor boosts and postures alerts more aggressively.',
    });
  }

  if (features.off_hours) {
    highlights.push({
      label: 'Off-hours activity',
      description: 'Transaction initiated outside the customer’s normal hours – contributes to anomaly scoring.',
    });
  }

  if (features.device_seen_before === false) {
    highlights.push({
      label: 'New device fingerprint',
      description: 'Executed payments rarely originate from this device, increasing behavioural risk.',
    });
  }

  if (Array.isArray(features.scam_keywords) && features.scam_keywords.length > 0) {
    highlights.push({
      label: 'Potential scam language',
      description: `Memo contains keywords (${features.scam_keywords.join(', ')}) associated with reimbursement disputes.`,
    });
  }

  if (!highlights.length) {
    highlights.push({
      label: 'No behavioural anomalies detected',
      description: 'This payment aligns with the customer’s recent history and channel usage.',
    });
  }

  return highlights;
}

function formatCopResult(result: string) {
  switch (result) {
    case 'MATCH':
      return 'Match';
    case 'CLOSE_MATCH':
      return 'Close match';
    case 'NO_MATCH':
      return 'No match';
    default:
      return result;
  }
}
