"""
Copilot endpoint router (Stub implementation for MVP)
Handles /copilot/ask

NOTE: This is a simplified stub. Full RAG implementation with
embeddings, retrieval, and LLM synthesis is TODO for production.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()


class CopilotAskRequest(BaseModel):
    """Request to ask copilot a question"""
    question: str
    region: Optional[str] = "GLOBAL"


class Citation(BaseModel):
    """Source citation"""
    title: str
    url: str


class CopilotAskResponse(BaseModel):
    """Response from copilot"""
    answer: str
    citations: List[Citation]


# Stub knowledge base for MVP demo
STUB_ANSWERS = {
    "reimbursement": {
        "answer": "Under the UK PSR reimbursement rules (effective 7 Oct 2024), most victims of Authorised Push Payment (APP) scams are reimbursed within 5 business days. Banks must reimburse up to £85,000 unless the customer was grossly negligent. The scheme covers payments made to another person where you were tricked into authorising the payment.",
        "citations": [
            {"title": "PSR Reimbursement Requirements", "url": "https://www.psr.org.uk/our-work/app-scams/"},
            {"title": "Victim Reimbursement Protections", "url": "https://www.which.co.uk/consumer-rights/advice/what-to-do-if-youve-been-scammed"}
        ]
    },
    "cop": {
        "answer": "Confirmation of Payee (CoP) is a name-checking service that helps prevent misdirected and fraudulent payments. When you set up a new payee, CoP checks whether the account name you've entered matches the name registered to that account number and sort code. You'll get a response of 'Match', 'Close Match', or 'No Match'. A 'No Match' result is a strong indicator of potential fraud.",
        "citations": [
            {"title": "Pay.UK Confirmation of Payee", "url": "https://www.pay.uk/what-we-do/confirmation-of-payee"},
            {"title": "CoP Explained - Which?", "url": "https://www.which.co.uk/money/banking/bank-accounts/confirmation-of-payee-explained-avYM11n97n6t"}
        ]
    },
    "scam": {
        "answer": "Common scam warning signs include: urgent requests for payment, requests to pay a 'fee' to claim a prize or refund, investment opportunities promising unrealistic returns, someone claiming to be from HMRC/police demanding immediate payment, requests to move money to a 'safe account', and pressure to act quickly without time to think. Always verify independently using official contact details, never click links in unexpected messages, and don't be afraid to refuse or delay.",
        "citations": [
            {"title": "Take Five to Stop Fraud", "url": "https://takefive-stopfraud.org.uk/"},
            {"title": "Action Fraud Scam Types", "url": "https://www.actionfraud.police.uk/a-z-of-fraud"}
        ]
    }
}


@router.post("/ask", response_model=CopilotAskResponse)
async def ask_copilot(request: CopilotAskRequest):
    """
    Ask copilot a question about policies, reimbursement, scams

    NOTE: This is a stub implementation for MVP.
    Production version would use:
    - Document corpus ingestion
    - Hybrid search (BM25 + vector embeddings)
    - LLM-based answer synthesis
    - Proper citation extraction
    """

    question_lower = request.question.lower()

    # Simple keyword matching for demo
    if any(word in question_lower for word in ["reimburs", "refund", "money back", "scam victim"]):
        return CopilotAskResponse(**STUB_ANSWERS["reimbursement"])

    elif any(word in question_lower for word in ["cop", "confirmation", "payee", "name match"]):
        return CopilotAskResponse(**STUB_ANSWERS["cop"])

    elif any(word in question_lower for word in ["scam", "fraud", "warning sign", "suspicious"]):
        return CopilotAskResponse(**STUB_ANSWERS["scam"])

    else:
        # Default response
        return CopilotAskResponse(
            answer="I can help answer questions about fraud prevention, Confirmation of Payee (CoP), and reimbursement policies. Please rephrase your question or ask about one of these topics.",
            citations=[
                {"title": "SafePay Help Center", "url": "https://safepay.example.com/help"}
            ]
        )
