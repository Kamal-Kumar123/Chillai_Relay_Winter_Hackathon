import { useEffect, useRef, useState, type ReactNode } from 'react';
import {
  BookOpen,
  ExternalLink,
  FileText,
  Loader2,
  MessageSquarePlus,
  Trash2,
  Upload,
  Send,
} from 'lucide-react';
import {
  useKnowledgeCreateSession,
  useKnowledgeDeleteDocument,
  useKnowledgeDeleteSession,
  useKnowledgeDocuments,
  useKnowledgeMessages,
  useKnowledgeSessions,
  useKnowledgeStatus,
  useKnowledgeUpload,
} from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { useQueryClient } from '@tanstack/react-query';
import api from '../lib/api';

const CITE_RE = /\[Source:\s*([^,\]]+?)\s*,\s*page\s+(\d+)\s*\]/gi;

type ChatMsg = {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  citations?: Array<{ source: string; page: number | string; excerpt?: string }>;
  mode?: string;
  streaming?: boolean;
};

function applyInlineMarkdown(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  const re = /(\*\*[^*]+\*\*)/g;
  let last = 0;
  let m: RegExpExecArray | null;
  let key = 0;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) nodes.push(text.slice(last, m.index));
    nodes.push(
      <strong key={`b-${key++}`} className="text-white font-semibold">
        {m[1].slice(2, -2)}
      </strong>,
    );
    last = m.index + m[0].length;
  }
  if (last < text.length) nodes.push(text.slice(last));
  return nodes;
}

async function openDocumentPage(source: string, page: number | string) {
  const pageNum = String(page).replace(/\D/g, '') || '1';
  try {
    const blob = await api.getBlob(`/knowledge/files/${encodeURIComponent(source)}`);
    const url = URL.createObjectURL(blob);
    const isPdf = source.toLowerCase().endsWith('.pdf') || blob.type === 'application/pdf';
    window.open(isPdf ? `${url}#page=${pageNum}` : url, '_blank', 'noopener,noreferrer');
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  } catch (err: any) {
    alert(err?.message || 'Could not open document.');
  }
}

function CitationChip({ source, page }: { source: string; page: number | string }) {
  return (
    <button
      type="button"
      onClick={() => openDocumentPage(source.trim(), page)}
      className="inline-flex items-center gap-1 align-middle mx-1 px-1.5 py-0.5 rounded-md text-[11px] font-medium bg-glacier/15 text-glacier border border-glacier/30 hover:bg-glacier/25 transition-colors"
      title={`Open ${source} — page ${page}`}
    >
      p.{page}
      <ExternalLink className="w-3 h-3 opacity-70" />
    </button>
  );
}

function renderLineWithCites(line: string, keyPrefix: string): ReactNode {
  const parts: ReactNode[] = [];
  let last = 0;
  let m: RegExpExecArray | null;
  let i = 0;
  const re = new RegExp(CITE_RE.source, 'gi');
  while ((m = re.exec(line)) !== null) {
    if (m.index > last) {
      parts.push(...applyInlineMarkdown(line.slice(last, m.index)));
    }
    parts.push(<CitationChip key={`${keyPrefix}-c-${i++}`} source={m[1]} page={m[2]} />);
    last = m.index + m[0].length;
  }
  if (last < line.length) parts.push(...applyInlineMarkdown(line.slice(last)));
  return <>{parts}</>;
}

function FormattedAnswer({ answer }: { answer: string }) {
  const lines = answer.replace(/\r\n/g, '\n').split('\n');
  const blocks: ReactNode[] = [];
  let listItems: string[] = [];
  let key = 0;

  const flushList = () => {
    if (!listItems.length) return;
    blocks.push(
      <ul key={`ul-${key++}`} className="my-2 space-y-1.5 list-disc pl-5 text-gray-300">
        {listItems.map((item, idx) => (
          <li key={idx} className="leading-relaxed">
            {renderLineWithCites(item, `li-${key}-${idx}`)}
          </li>
        ))}
      </ul>,
    );
    listItems = [];
  };

  for (const raw of lines) {
    const line = raw.trimEnd();
    const trimmed = line.trim();
    if (!trimmed) {
      flushList();
      continue;
    }
    if (/^#{1,3}\s+/.test(trimmed)) {
      flushList();
      const text = trimmed.replace(/^#{1,3}\s+/, '');
      blocks.push(
        <h4 key={`h-${key++}`} className="text-base font-semibold text-white mt-4 mb-2 first:mt-0">
          {renderLineWithCites(text, `h-${key}`)}
        </h4>,
      );
      continue;
    }
    if (/^[-*•]\s+/.test(trimmed)) {
      listItems.push(trimmed.replace(/^[-*•]\s+/, ''));
      continue;
    }
    if (/^\d+\.\s+/.test(trimmed)) {
      listItems.push(trimmed.replace(/^\d+\.\s+/, ''));
      continue;
    }
    flushList();
    blocks.push(
      <p key={`p-${key++}`} className="text-sm text-gray-300 leading-relaxed my-2">
        {renderLineWithCites(trimmed, `p-${key}`)}
      </p>,
    );
  }
  flushList();

  return <div className="knowledge-answer">{blocks}</div>;
}

export default function Knowledge() {
  const qc = useQueryClient();
  const role = useAuthStore((s) => s.user?.role);
  const canUpload = role === 'coordinator' || role === 'ngo';

  const { data: status } = useKnowledgeStatus();
  const { data: sessionsData, isLoading: sessionsLoading } = useKnowledgeSessions();
  const createSession = useKnowledgeCreateSession();
  const deleteSession = useKnowledgeDeleteSession();
  const uploadMutation = useKnowledgeUpload();
  const deleteDoc = useKnowledgeDeleteDocument();
  const { data: docsData, isLoading: docsLoading } = useKnowledgeDocuments();

  const [sessionId, setSessionId] = useState<string | null>(null);
  const { data: messagesData } = useKnowledgeMessages(sessionId);

  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [uploadMsg, setUploadMsg] = useState('');
  const [uploadErr, setUploadErr] = useState('');
  const fileRef = useRef<HTMLInputElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!messagesData?.messages) return;
    setMessages(
      messagesData.messages.map((m) => ({
        id: m.id,
        role: m.role === 'assistant' ? 'assistant' : 'user',
        content: m.content,
        citations: m.citations,
        mode: m.mode,
      })),
    );
  }, [messagesData]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const ensureSession = async (): Promise<string> => {
    if (sessionId) return sessionId;
    const s = await createSession.mutateAsync('New chat');
    setSessionId(s.id);
    return s.id;
  };

  const handleNewChat = async () => {
    const s = await createSession.mutateAsync('New chat');
    setSessionId(s.id);
    setMessages([]);
  };

  const handleSend = async () => {
    const text = input.trim();
    if (!text || sending) return;
    setInput('');
    setSending(true);

    const sid = await ensureSession();
    const userMsg: ChatMsg = { id: `u-${Date.now()}`, role: 'user', content: text };
    const assistantId = `a-${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      userMsg,
      { id: assistantId, role: 'assistant', content: '', streaming: true },
    ]);

    try {
      await api.streamSse(`/knowledge/sessions/${sid}/chat`, { message: text, stream: true }, (ev) => {
        const type = ev.type as string;
        if (type === 'token') {
          const chunk = String(ev.text || '');
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId ? { ...m, content: m.content + chunk } : m,
            ),
          );
        }
        if (type === 'done') {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId
                ? {
                    ...m,
                    streaming: false,
                    mode: String(ev.mode || ''),
                    citations: (ev.citations as ChatMsg['citations']) || m.citations,
                  }
                : m,
            ),
          );
        }
      });
      qc.invalidateQueries({ queryKey: ['knowledge-sessions'] });
      qc.invalidateQueries({ queryKey: ['knowledge-messages', sid] });
    } catch (err: any) {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? {
                ...m,
                streaming: false,
                content: m.content || err?.message || 'Chat failed. Please try again.',
                mode: 'error',
              }
            : m,
        ),
      );
    } finally {
      setSending(false);
    }
  };

  const handleUpload = async (file: File | null) => {
    if (!file) return;
    setUploadMsg('');
    setUploadErr('');
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!ext || !['pdf', 'txt', 'md', 'docx'].includes(ext)) {
      setUploadErr('Only PDF, DOCX, TXT, or MD files are allowed.');
      return;
    }
    try {
      const res = await uploadMutation.mutateAsync(file);
      setUploadMsg(
        `${res.filename} ${res.replaced ? 'replaced' : 'indexed'} (${res.chunks_created} chunks).`,
      );
      if (fileRef.current) fileRef.current.value = '';
      qc.invalidateQueries({ queryKey: ['knowledge-status'] });
    } catch (err: any) {
      setUploadErr(err?.message || 'Upload failed.');
    }
  };

  const fallbackBanner =
    status && !status.llm_ok
      ? 'AI model offline — answers may show source excerpts only.'
      : null;

  return (
    <div className="h-[calc(100vh-5.5rem)] min-h-[520px] flex gap-4 max-w-6xl mx-auto">
      {/* Sessions */}
      <aside className="w-56 shrink-0 flex flex-col gap-3">
        <button
          type="button"
          className="btn-primary w-full justify-center gap-2"
          onClick={handleNewChat}
          disabled={createSession.isPending}
        >
          <MessageSquarePlus className="w-4 h-4" />
          New chat
        </button>
        <div className="card flex-1 overflow-y-auto p-2 space-y-1">
          {sessionsLoading ? (
            <p className="text-xs text-gray-500 p-2">Loading…</p>
          ) : (sessionsData?.sessions?.length ?? 0) === 0 ? (
            <p className="text-xs text-gray-500 p-2">No chats yet</p>
          ) : (
            sessionsData!.sessions.map((s) => (
              <div
                key={s.id}
                className={`group flex items-center gap-1 rounded-lg px-2 py-2 text-sm cursor-pointer ${
                  sessionId === s.id ? 'bg-glacier/15 text-glacier' : 'hover:bg-white/5 text-gray-300'
                }`}
              >
                <button
                  type="button"
                  className="flex-1 text-left truncate"
                  onClick={() => setSessionId(s.id)}
                >
                  {s.title || 'Chat'}
                </button>
                <button
                  type="button"
                  className="opacity-0 group-hover:opacity-100 p-1 text-gray-500 hover:text-critical"
                  title="Delete chat"
                  onClick={async (e) => {
                    e.stopPropagation();
                    await deleteSession.mutateAsync(s.id);
                    if (sessionId === s.id) {
                      setSessionId(null);
                      setMessages([]);
                    }
                  }}
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))
          )}
        </div>
      </aside>

      {/* Main chat */}
      <section className="flex-1 flex flex-col min-w-0">
        <div className="mb-3">
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-glacier" />
            Knowledge Chat
          </h1>
          <p className="text-sm text-gray-400 mt-1">
            Ask in English, Hindi, or Hinglish — answers cite uploaded guidelines.
          </p>
          {status && (
            <p className="text-xs text-gray-500 mt-1">
              {status.provider}/{status.model}
              {status.llm_ok ? ' · online' : ' · offline'}
              {' · '}
              {status.index_chunks} chunks indexed
            </p>
          )}
          {fallbackBanner && (
            <p className="text-xs text-amber-400/90 mt-2 border border-amber-500/30 rounded-lg px-3 py-2">
              {fallbackBanner}
            </p>
          )}
        </div>

        <div className="card flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 ? (
            <div className="h-full flex items-center justify-center text-center px-6">
              <div>
                <p className="text-gray-300 font-medium">Start a conversation</p>
                <p className="text-sm text-gray-500 mt-2">
                  e.g. “Shelter kit me kitne blankets?” or “Who is prioritized in extreme cold?”
                </p>
              </div>
            </div>
          ) : (
            messages.map((m) => (
              <div
                key={m.id}
                className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm ${
                    m.role === 'user'
                      ? 'bg-glacier/20 text-white border border-glacier/30'
                      : 'bg-white/5 text-gray-200 border border-gray-700'
                  }`}
                >
                  {m.role === 'assistant' ? (
                    m.content ? (
                      <FormattedAnswer answer={m.content} />
                    ) : (
                      <span className="inline-flex items-center gap-2 text-gray-400">
                        <Loader2 className="w-4 h-4 animate-spin" /> Thinking…
                      </span>
                    )
                  ) : (
                    <p className="whitespace-pre-wrap">{m.content}</p>
                  )}
                  {m.mode === 'extractive' && (
                    <p className="text-[11px] text-amber-400/80 mt-2">Sources-only mode</p>
                  )}
                </div>
              </div>
            ))
          )}
          <div ref={bottomRef} />
        </div>

        <div className="mt-3 flex gap-2">
          <input
            className="input-field flex-1"
            placeholder="Ask about relief guidelines…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
            disabled={sending}
            spellCheck={false}
          />
          <button className="btn-primary px-4" onClick={handleSend} disabled={sending || !input.trim()}>
            {sending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
          </button>
        </div>
      </section>

      {/* Docs panel */}
      <aside className="w-64 shrink-0 flex flex-col gap-3 overflow-y-auto">
        {canUpload && (
          <div className="card p-3">
            <h3 className="font-semibold mb-2 flex items-center gap-2 text-sm">
              <Upload className="w-4 h-4 text-glacier" /> Upload
            </h3>
            <p className="text-xs text-gray-500 mb-2">PDF, DOCX, TXT, MD · max 10 MB</p>
            <input
              ref={fileRef}
              type="file"
              accept=".pdf,.txt,.md,.docx,application/pdf,text/plain,text/markdown,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              className="text-xs text-gray-400 w-full file:mr-2 file:py-1.5 file:px-2 file:rounded-lg file:border-0 file:bg-glacier/20 file:text-glacier file:cursor-pointer"
              onChange={(e) => handleUpload(e.target.files?.[0] || null)}
              disabled={uploadMutation.isPending}
            />
            {uploadMutation.isPending && <p className="text-xs text-gray-400 mt-2">Ingesting…</p>}
            {uploadMsg && <p className="text-xs text-teal mt-2">{uploadMsg}</p>}
            {uploadErr && <p className="text-xs text-critical mt-2">{uploadErr}</p>}
          </div>
        )}

        <div className="card p-3 flex-1">
          <h3 className="font-semibold mb-2 flex items-center gap-2 text-sm">
            <FileText className="w-4 h-4 text-teal" /> Indexed
          </h3>
          {docsLoading ? (
            <p className="text-xs text-gray-500">Loading…</p>
          ) : (docsData?.documents?.length ?? 0) === 0 ? (
            <p className="text-xs text-gray-500">No documents yet.</p>
          ) : (
            <ul className="space-y-2">
              {docsData!.documents.map((d) => (
                <li
                  key={d.filename}
                  className="text-xs border border-gray-700 rounded-lg px-2 py-2"
                >
                  <div className="text-gray-200 truncate" title={d.filename}>
                    {d.filename}
                  </div>
                  <div className="flex items-center justify-between mt-1 text-gray-500">
                    <span>
                      {d.chunks} chunks · {d.words} words
                    </span>
                    {canUpload && (
                      <button
                        type="button"
                        className="text-critical/80 hover:text-critical"
                        title="Delete"
                        onClick={async () => {
                          if (!confirm(`Delete ${d.filename}?`)) return;
                          await deleteDoc.mutateAsync(d.filename);
                          qc.invalidateQueries({ queryKey: ['knowledge-status'] });
                        }}
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </aside>
    </div>
  );
}
