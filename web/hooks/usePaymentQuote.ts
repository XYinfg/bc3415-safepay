import { useMutation } from '@tanstack/react-query';
import { quotePayment } from '@/lib/api';
import type { QuoteRequest, QuoteResponse } from '@/lib/types';

export function usePaymentQuote() {
  return useMutation<QuoteResponse, Error, QuoteRequest>({
    mutationFn: quotePayment,
    onError: (error) => {
      console.error('Quote mutation failed:', error);
    },
  });
}
