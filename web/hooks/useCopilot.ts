import { useMutation } from '@tanstack/react-query';
import { askCopilot } from '@/lib/api';
import type { CopilotRequest, CopilotResponse } from '@/lib/types';

export function useCopilot() {
  return useMutation<CopilotResponse, Error, CopilotRequest>({
    mutationFn: askCopilot,
    onError: (error) => {
      console.error('Copilot query failed:', error);
    },
  });
}
