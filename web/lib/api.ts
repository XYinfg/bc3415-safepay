import axios from 'axios';
import type {
  QuoteRequest,
  QuoteResponse,
  ExecuteResponse,
  CopilotRequest,
  CopilotResponse,
  ClientEventRequest,
  Beneficiary,
} from './types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const API_VERSION = process.env.NEXT_PUBLIC_API_VERSION || 'v1';

export const apiClient = axios.create({
  baseURL: `${API_URL}/api/${API_VERSION}`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Generate idempotency key
function generateIdempotencyKey(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

// Payment Quote
export async function quotePayment(data: QuoteRequest): Promise<QuoteResponse> {
  const response = await apiClient.post('/payments/quote', data);
  return response.data;
}

// Payment Execute
export async function executePayment(quoteId: string): Promise<ExecuteResponse> {
  const response = await apiClient.post(
    '/payments/execute',
    { quote_id: quoteId },
    {
      headers: {
        'Idempotency-Key': generateIdempotencyKey(),
      },
    }
  );
  return response.data;
}

// Copilot Ask
export async function askCopilot(request: CopilotRequest): Promise<CopilotResponse> {
  const response = await apiClient.post('/copilot/ask', request);
  return response.data;
}

// Client Events
export async function logClientEvent(data: ClientEventRequest): Promise<void> {
  try {
    await apiClient.post('/events/client', data);
  } catch (error) {
    // Non-blocking, log but don't throw
    console.warn('Failed to log event:', error);
  }
}

// Fetch beneficiaries (mock for now - would come from backend)
export async function getBeneficiaries(userId: string): Promise<Beneficiary[]> {
  // In production, this would be an API call
  // For now, return mock data based on seeded database
  return [
    {
      id: '751d3dc7-9c17-4f7c-8bf2-91982680e902',
      user_id: userId,
      name: 'Bob Lim',
      acct_ref: 'BOB001',
      phone: '+65-9123-4567',
    },
    {
      id: 'new-payee-id',
      user_id: userId,
      name: 'Investment Opportunity Ltd',
      acct_ref: 'SUS999',
      phone: '+1-555-SCAM',
    },
  ];
}
