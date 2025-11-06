import { useMutation } from '@tanstack/react-query';
import { executePayment } from '@/lib/api';
import type { ExecuteResponse } from '@/lib/types';

export function usePaymentExecute() {
  return useMutation<ExecuteResponse, Error, { quote_id: string }>({
    mutationFn: (data) => executePayment(data.quote_id),
    onError: (error) => {
      console.error('Execute mutation failed:', error);
    },
  });
}
