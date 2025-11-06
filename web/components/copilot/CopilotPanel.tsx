'use client';

import { useState } from 'react';
import { useCopilot } from '@/hooks/useCopilot';
import { MessageCircle, ExternalLink, Send, Loader2 } from 'lucide-react';

export default function CopilotPanel() {
  const [question, setQuestion] = useState('');
  const [history, setHistory] = useState<Array<{ q: string; a: string; citations: any[] }>>([]);
  const askMutation = useCopilot();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;

    const currentQuestion = question;
    setQuestion('');

    try {
      const response = await askMutation.mutateAsync({ question: currentQuestion });
      setHistory((prev) => [
        ...prev,
        {
          q: currentQuestion,
          a: response.answer,
          citations: response.citations,
        },
      ]);
    } catch (error) {
      console.error('Copilot query failed:', error);
      setHistory((prev) => [
        ...prev,
        {
          q: currentQuestion,
          a: 'I hit an issue retrieving guidance. Please try again in a moment.',
          citations: [],
        },
      ]);
    }
  };

  const suggestedQuestions = [
    'How does reimbursement work?',
    'What is Confirmation of Payee?',
    'What are common scam warning signs?',
  ];

  const handleSuggestedQuestion = (q: string) => {
    setQuestion(q);
  };

  return (
    <aside className="fixed right-0 top-0 h-screen w-[380px] bg-slate-950 text-slate-100 border-l border-slate-800 shadow-xl flex flex-col">
      <div className="px-6 py-6 border-b border-slate-800 bg-gradient-to-r from-slate-900 via-blue-900 to-slate-900">
        <div className="flex items-center gap-3 mb-2">
          <div className="bg-blue-500/20 text-blue-200 w-10 h-10 rounded-xl flex items-center justify-center">
            <MessageCircle className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-white">Copilot workspace</h2>
            <p className="text-xs text-blue-200/80 uppercase tracking-wide">Real-time policy support</p>
          </div>
        </div>
        <p className="text-xs text-slate-200/80 pl-13">
          Ask about reimbursement, CoP, and emerging scam patterns for scripted demos.
        </p>
      </div>

      <div className="flex-1 overflow-y-auto px-5 py-5 space-y-4 bg-gradient-to-b from-slate-900 to-slate-950">
        {history.length === 0 ? (
          <div className="space-y-4">
            <div className="bg-slate-900/70 border border-slate-700 rounded-2xl p-4">
              <p className="text-sm font-semibold text-slate-100 mb-2">👋 Ready when you are</p>
              <p className="text-xs text-slate-300 leading-relaxed">
                Use the copilot to provide policy context during demos. Answers cite regulatory sources for credibility.
              </p>
            </div>
            <div>
              <p className="text-xs font-semibold text-blue-200 uppercase tracking-wide mb-2">
                Suggested prompts
              </p>
              <div className="space-y-2">
                {suggestedQuestions.map((q) => (
                  <button
                    key={q}
                    onClick={() => handleSuggestedQuestion(q)}
                    className="w-full text-left px-4 py-3 rounded-2xl bg-slate-900/50 border border-slate-700 text-sm font-medium text-slate-100 hover:border-blue-500 hover:bg-slate-800 transition"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          history.map((item, idx) => (
            <div key={idx} className="space-y-3">
              <div className="flex justify-end">
                <div className="bg-blue-600 text-white px-4 py-3 rounded-2xl rounded-tr-md shadow-md max-w-[85%]">
                  <p className="text-sm font-medium">{item.q}</p>
                </div>
              </div>
              <div className="flex justify-start">
                <div className="bg-slate-900/60 border border-slate-700 px-4 py-4 rounded-2xl rounded-tl-md shadow-sm max-w-[85%]">
                  <p className="text-sm text-slate-100 leading-relaxed whitespace-pre-wrap">{item.a}</p>
                  {item.citations.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-slate-700 space-y-2">
                      <p className="text-xs text-slate-400 font-semibold uppercase tracking-wide">Sources</p>
                      {item.citations.map((citation, cidx) => (
                        <a
                          key={cidx}
                          href={citation.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="flex items-center gap-2 text-xs text-blue-300 hover:text-blue-200 hover:underline"
                        >
                          <ExternalLink className="w-3 h-3" />
                          <span>{citation.title}</span>
                        </a>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))
        )}

        {askMutation.isPending && (
          <div className="flex justify-start">
            <div className="bg-slate-900/60 border border-slate-700 px-4 py-3 rounded-2xl rounded-tl-md shadow-sm">
              <div className="flex items-center gap-2 text-slate-300">
                <Loader2 className="w-4 h-4 animate-spin text-blue-400" />
                <span className="text-xs">Generating guidance…</span>
              </div>
            </div>
          </div>
        )}
      </div>

      <form
        onSubmit={handleSubmit}
        className="p-4 border-t border-slate-800 bg-slate-900 flex gap-2"
      >
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about policies, CoP, or scam patterns..."
          className="flex-1 px-4 py-3 bg-slate-900 border border-slate-700 rounded-2xl text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-500/40 disabled:opacity-70"
          disabled={askMutation.isPending}
        />
        <button
          type="submit"
          disabled={askMutation.isPending || !question.trim()}
          className="px-4 py-3 bg-blue-600 text-white rounded-2xl hover:bg-blue-500 disabled:bg-slate-700 flex items-center gap-2 text-sm font-medium transition"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </aside>
  );
}
