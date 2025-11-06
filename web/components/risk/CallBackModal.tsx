'use client';

import { Phone, X, AlertTriangle } from 'lucide-react';

interface CallBackModalProps {
  isOpen: boolean;
  onClose: () => void;
  beneficiaryName: string;
  beneficiaryPhone?: string;
  onCall: () => void;
}

export default function CallBackModal({
  isOpen,
  onClose,
  beneficiaryName,
  beneficiaryPhone,
  onCall,
}: CallBackModalProps) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-60 backdrop-blur-sm flex items-center justify-center z-50 p-4 animate-in fade-in duration-200">
      <div className="bg-white rounded-3xl max-w-lg w-full shadow-2xl animate-in zoom-in-95 duration-200">
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-6 right-6 text-gray-400 hover:text-gray-600 transition"
        >
          <X className="w-6 h-6" />
        </button>

        {/* Header */}
        <div className="bg-blue-600 text-white p-8 rounded-t-3xl">
          <div className="flex items-center gap-4 mb-3">
            <div className="bg-white rounded-full p-3">
              <Phone className="w-8 h-8 text-blue-600" />
            </div>
            <h2 className="text-3xl font-bold">Verify by Phone</h2>
          </div>
        </div>

        {/* Content */}
        <div className="p-8">
          <p className="text-xl text-gray-700 mb-6 leading-relaxed">
            Before sending money to <strong>{beneficiaryName}</strong>, call them to verify
            this payment request.
          </p>

          {beneficiaryPhone && (
            <div className="bg-blue-50 rounded-2xl p-6 mb-6 border-2 border-blue-200">
              <p className="text-sm font-semibold text-gray-600 mb-2">PHONE NUMBER</p>
              <p className="text-4xl font-bold text-blue-700">{beneficiaryPhone}</p>
            </div>
          )}

          {/* Warning Box */}
          <div className="bg-yellow-50 rounded-2xl p-5 border-2 border-yellow-300 mb-6">
            <div className="flex items-start gap-3">
              <AlertTriangle className="w-6 h-6 text-yellow-600 flex-shrink-0 mt-1" />
              <div>
                <p className="font-bold text-yellow-900 mb-2">Important Security Notice</p>
                <p className="text-yellow-800 leading-relaxed">
                  Only use phone numbers you've saved yourself. Scammers often provide fake
                  contact information.
                </p>
              </div>
            </div>
          </div>

          {/* Buttons */}
          <div className="space-y-3">
            <button
              onClick={() => {
                onCall();
                onClose();
              }}
              className="w-full bg-blue-600 text-white py-4 px-6 rounded-2xl text-lg font-bold hover:bg-blue-700 transition shadow-lg hover:shadow-xl flex items-center justify-center gap-3"
            >
              <Phone className="w-6 h-6" />
              I'll Call to Verify
            </button>

            <button
              onClick={onClose}
              className="w-full bg-gray-100 text-gray-700 py-4 px-6 rounded-2xl text-lg font-bold hover:bg-gray-200 transition"
            >
              Cancel
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
