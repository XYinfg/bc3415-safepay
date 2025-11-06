'use client';

import { useSearchParams } from 'next/navigation';
import { Suspense, useState } from 'react';
import PaymentForm from '@/components/payment/PaymentForm';
import { DEMO_USERS } from '@/lib/constants';
import type { Beneficiary } from '@/lib/types';
import Link from 'next/link';
import { ArrowLeft, Info } from 'lucide-react';

type ScenarioKey = 'normal' | 'medium' | 'high';

interface ScenarioConfig {
  title: string;
  description: string;
  beneficiaryId: string;
  amount: number;
  memo: string;
  riskTier: 'LOW' | 'MEDIUM' | 'HIGH';
}

function PaymentPageContent() {
  const searchParams = useSearchParams();
  const scenarioKey = (searchParams.get('scenario') as ScenarioKey) || 'normal';

  const beneficiaries: Beneficiary[] = [
    {
      id: '751d3dc7-9c17-4f7c-8bf2-91982680e902',
      user_id: DEMO_USERS.ALICE,
      name: 'Bob Lim',
      acct_ref: 'BOB001',
      phone: '+65-9123-4567',
    },
    {
      id: 'a3f10a0c-b99b-4080-b38d-6a52b010bbf5',
      user_id: DEMO_USERS.ALICE,
      name: 'Suspicious Investment Ltd',
      acct_ref: 'SUS999',
      phone: undefined,
    },
    {
      id: '10ee455f-4634-432a-9316-b9ffaae01971',
      user_id: DEMO_USERS.ALICE,
      name: 'John Smith',
      acct_ref: 'JSMITH1',
      phone: '+65-8888-8888',
    },
  ];

  const scenarios: Record<ScenarioKey, ScenarioConfig> = {
    normal: {
      title: 'Normal Payment',
      description: 'Sending money to someone you know and trust',
      beneficiaryId: '751d3dc7-9c17-4f7c-8bf2-91982680e902',
      amount: 100,
      memo: 'Dinner split',
      riskTier: 'LOW',
    },
    medium: {
      title: 'Large Payment',
      description: 'Unusually high amount triggers additional checks',
      beneficiaryId: '751d3dc7-9c17-4f7c-8bf2-91982680e902',
      amount: 5000,
      memo: 'Large payment',
      riskTier: 'MEDIUM',
    },
    high: {
      title: 'Suspicious Payment',
      description: 'Multiple warning signs detected - likely fraud attempt',
      beneficiaryId: '10ee455f-4634-432a-9316-b9ffaae01971',
      amount: 8000,
      memo: 'URGENT payment needed NOW!! Time sensitive opportunity!',
      riskTier: 'HIGH',
    },
  };

  const currentScenario = scenarios[scenarioKey] || scenarios.normal;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-slate-50">
      {/* Simple Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10 shadow-sm">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link
            href="/"
            className="flex items-center gap-2 text-gray-600 hover:text-gray-900 transition"
          >
            <ArrowLeft className="w-5 h-5" />
            <span className="font-medium">Back to Home</span>
          </Link>
          <div>
            <h1 className="text-xl font-bold text-gray-900">SafePay Demo</h1>
          </div>
        </div>
      </header>

      {/* Scenario Info Banner */}
      <div className="bg-gradient-to-r from-blue-100 to-blue-50 border-b border-blue-200">
        <div className="max-w-6xl mx-auto px-6 py-4">
          <div className="flex items-start gap-3">
            <Info className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold text-blue-900 text-lg">{currentScenario.title}</p>
              <p className="text-blue-700 text-sm">{currentScenario.description}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-6xl mx-auto px-6 py-8">
        <PaymentForm
          userId={DEMO_USERS.ALICE}
          beneficiaries={beneficiaries}
          presetAmount={currentScenario.amount}
          presetMemo={currentScenario.memo}
          presetBeneficiaryId={currentScenario.beneficiaryId}
        />
      </div>
    </div>
  );
}

export default function PaymentPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-slate-50 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-gray-600">Loading demo...</p>
          </div>
        </div>
      }
    >
      <PaymentPageContent />
    </Suspense>
  );
}
