'use client';

import { useEffect, useState } from 'react';
import { Clock } from 'lucide-react';

interface CoolOffTimerProps {
  duration: number; // seconds
  onComplete: () => void;
}

export default function CoolOffTimer({ duration, onComplete }: CoolOffTimerProps) {
  const [remaining, setRemaining] = useState(duration);

  useEffect(() => {
    if (remaining <= 0) {
      onComplete();
      return;
    }

    const timer = setInterval(() => {
      setRemaining((r) => r - 1);
    }, 1000);

    return () => clearInterval(timer);
  }, [remaining, onComplete]);

  const progress = ((duration - remaining) / duration) * 100;
  const minutes = Math.floor(remaining / 60);
  const seconds = remaining % 60;

  return (
    <div className="animate-in fade-in slide-in-from-bottom-4 duration-300">
      <div className="bg-white rounded-3xl shadow-2xl border-2 border-blue-200 p-12">
        {/* Icon and Title */}
        <div className="text-center mb-8">
          <div className="bg-blue-100 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
            <Clock className="w-10 h-10 text-blue-600" />
          </div>
          <h3 className="text-3xl font-bold text-gray-900 mb-3">Cooling Off Period</h3>
          <p className="text-xl text-gray-600">
            Take 2 minutes to verify this payment
          </p>
        </div>

        {/* Huge Countdown */}
        <div className="text-center mb-8">
          <div className="text-8xl font-bold text-blue-600 mb-2">
            {String(minutes).padStart(2, '0')}:{String(seconds).padStart(2, '0')}
          </div>
          <p className="text-lg text-gray-500 font-medium">
            Time remaining
          </p>
        </div>

        {/* Progress Bar */}
        <div className="mb-8">
          <div className="w-full bg-gray-200 rounded-full h-4 overflow-hidden">
            <div
              className="bg-blue-600 h-4 transition-all duration-1000 ease-linear"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>

        {/* Info Box */}
        <div className="bg-blue-50 rounded-2xl p-6 border-2 border-blue-200">
          <p className="text-lg text-gray-800 leading-relaxed text-center">
            <strong>Why wait?</strong> This gives you time to double-check the payment details
            and helps protect you from fraud.
          </p>
        </div>
      </div>
    </div>
  );
}
