'use client';

import Link from 'next/link';
import {
  ArrowRight,
  CheckCircle2,
  Shield,
  Zap,
  Users,
  TrendingUp,
} from 'lucide-react';

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-slate-50">
      {/* Simple Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10 shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-blue-600 w-12 h-12 rounded-xl flex items-center justify-center shadow-md">
              <Shield className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">SafePay Demo</h1>
              <p className="text-sm text-gray-500">Real-Time Fraud Prevention</p>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section - Clear and Simple */}
      <section className="max-w-5xl mx-auto px-6 py-16 text-center">
        <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-semibold mb-6">
          <CheckCircle2 className="w-4 h-4" />
          Interactive Demo
        </div>
        <h2 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
          Stop Payment Fraud<br />in Real-Time
        </h2>
        <p className="text-xl text-gray-600 mb-10 max-w-3xl mx-auto leading-relaxed">
          Experience how SafePay analyzes payments in milliseconds and protects users with smart interventions.
        </p>
        <Link
          href="/payment"
          className="inline-flex items-center gap-3 bg-blue-600 text-white px-8 py-4 rounded-xl text-lg font-semibold hover:bg-blue-700 transition shadow-lg hover:shadow-xl transform hover:scale-105"
        >
          Try the Demo Now
          <ArrowRight className="w-5 h-5" />
        </Link>
      </section>

      {/* Key Features - Visual and Clear */}
      <section className="max-w-7xl mx-auto px-6 py-16">
        <h3 className="text-3xl font-bold text-gray-900 text-center mb-12">
          How It Works
        </h3>
        <div className="grid md:grid-cols-3 gap-8">
          <div className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition border border-gray-100">
            <div className="bg-blue-100 w-16 h-16 rounded-2xl flex items-center justify-center mb-6">
              <Zap className="w-8 h-8 text-blue-600" />
            </div>
            <h4 className="text-2xl font-bold text-gray-900 mb-4">Instant Analysis</h4>
            <p className="text-gray-600 text-lg leading-relaxed">
              Every payment is checked against 6 fraud detection vendors in under 100ms
            </p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition border border-gray-100">
            <div className="bg-green-100 w-16 h-16 rounded-2xl flex items-center justify-center mb-6">
              <Shield className="w-8 h-8 text-green-600" />
            </div>
            <h4 className="text-2xl font-bold text-gray-900 mb-4">Smart Warnings</h4>
            <p className="text-gray-600 text-lg leading-relaxed">
              Users get clear, helpful warnings when suspicious activity is detected
            </p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition border border-gray-100">
            <div className="bg-purple-100 w-16 h-16 rounded-2xl flex items-center justify-center mb-6">
              <Users className="w-8 h-8 text-purple-600" />
            </div>
            <h4 className="text-2xl font-bold text-gray-900 mb-4">User Friendly</h4>
            <p className="text-gray-600 text-lg leading-relaxed">
              Safety features that help without getting in the way of legitimate payments
            </p>
          </div>
        </div>
      </section>

      {/* Demo Scenarios - Big and Clear */}
      <section className="bg-white py-16">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-12">
            <h3 className="text-3xl font-bold text-gray-900 mb-4">
              Try Different Scenarios
            </h3>
            <p className="text-xl text-gray-600">
              See how SafePay handles low, medium, and high risk payments
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {/* LOW RISK */}
            <Link href="/payment?scenario=normal" className="group">
              <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-2xl p-8 border-2 border-green-200 hover:border-green-400 transition hover:shadow-xl h-full">
                <div className="flex items-center justify-between mb-6">
                  <span className="bg-green-600 text-white px-4 py-2 rounded-full text-sm font-bold">
                    LOW RISK
                  </span>
                  <TrendingUp className="w-8 h-8 text-green-600" />
                </div>
                <h4 className="text-2xl font-bold text-gray-900 mb-3">Normal Payment</h4>
                <p className="text-gray-700 text-lg mb-6">
                  Sending $100 to a trusted contact you've paid before
                </p>
                <div className="flex items-center text-green-700 font-semibold group-hover:gap-2 transition-all">
                  Try this scenario
                  <ArrowRight className="w-5 h-5 ml-2 group-hover:ml-3 transition-all" />
                </div>
              </div>
            </Link>

            {/* MEDIUM RISK */}
            <Link href="/payment?scenario=medium" className="group">
              <div className="bg-gradient-to-br from-orange-50 to-amber-50 rounded-2xl p-8 border-2 border-orange-200 hover:border-orange-400 transition hover:shadow-xl h-full">
                <div className="flex items-center justify-between mb-6">
                  <span className="bg-orange-600 text-white px-4 py-2 rounded-full text-sm font-bold">
                    MEDIUM RISK
                  </span>
                  <TrendingUp className="w-8 h-8 text-orange-600" />
                </div>
                <h4 className="text-2xl font-bold text-gray-900 mb-3">Large Payment</h4>
                <p className="text-gray-700 text-lg mb-6">
                  Sending $5,000 - much more than usual for you
                </p>
                <div className="flex items-center text-orange-700 font-semibold group-hover:gap-2 transition-all">
                  Try this scenario
                  <ArrowRight className="w-5 h-5 ml-2 group-hover:ml-3 transition-all" />
                </div>
              </div>
            </Link>

            {/* HIGH RISK */}
            <Link href="/payment?scenario=high" className="group">
              <div className="bg-gradient-to-br from-red-50 to-rose-50 rounded-2xl p-8 border-2 border-red-200 hover:border-red-400 transition hover:shadow-xl h-full">
                <div className="flex items-center justify-between mb-6">
                  <span className="bg-red-600 text-white px-4 py-2 rounded-full text-sm font-bold">
                    HIGH RISK
                  </span>
                  <Shield className="w-8 h-8 text-red-600" />
                </div>
                <h4 className="text-2xl font-bold text-gray-900 mb-3">Suspicious Payment</h4>
                <p className="text-gray-700 text-lg mb-6">
                  New recipient with urgent language - likely a scam
                </p>
                <div className="flex items-center text-red-700 font-semibold group-hover:gap-2 transition-all">
                  Try this scenario
                  <ArrowRight className="w-5 h-5 ml-2 group-hover:ml-3 transition-all" />
                </div>
              </div>
            </Link>
          </div>
        </div>
      </section>

      {/* Simple Footer */}
      <footer className="bg-gray-50 border-t border-gray-200 py-8">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-gray-600">
            SafePay Demo • Built to showcase real-time fraud prevention
          </p>
        </div>
      </footer>
    </div>
  );
}
