import { useRef, useState, type ReactNode } from 'react';
import { BookOpen, Search, Upload, FileText, ExternalLink } from 'lucide-react';
import { useKnowledgeDocuments, useKnowledgeSearch, useKnowledgeUpload } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import api from '../lib/api';

const CITE_RE = /\[Source:\s*([^,\]]+?)\s*,\s*page\s+(\d+)\s*\]/gi;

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
    // Revoke later so the viewer can load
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
    parts.push(
      <CitationChip key={`${keyPrefix}-c-${i++}`} source={m[1]} page={m[2]} />,
    );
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
  const [query, setQuery] = useState('');
  const searchMutation = useKnowledgeSearch();
  const uploadMutation = useKnowledgeUpload();
  const { data: docsData, isLoading: docsLoading } = useKnowledgeDocuments();
  const [result, setResult] = useState<any>(null);
  const [uploadMsg, setUploadMsg] = useState('');
  const [uploadErr, setUploadErr] = useState('');
  const fileRef = useRef<HTMLInputElement>(null);
  const role = useAuthStore((s) => s.user?.role);
  const canUpload = role === 'coordinator' || role === 'ngo';

  const handleSearch = async () => {
    if (!query.trim()) return;
    try {
      const res = await searchMutation.mutateAsync({ query, top_k: 5 });
      setResult(res);
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleUpload = async (file: File | null) => {
    if (!file) return;
    setUploadMsg('');
    setUploadErr('');
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!ext || !['pdf', 'txt', 'md'].includes(ext)) {
      setUploadErr('Only PDF, TXT, or MD files are allowed.');
      return;
    }
    try {
      const res = await uploadMutation.mutateAsync(file);
      setUploadMsg(
        `${res.filename} indexed (${res.chunks_created} chunks). Search again for updated answers.`,
      );
      if (fileRef.current) fileRef.current.value = '';
    } catch (err: any) {
      setUploadErr(err?.message || 'Upload failed.');
    }
  };

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold">Knowledge Base</h1>
        <p className="text-sm text-gray-400 mt-1">
          Upload guidelines, then search — answers use the refreshed RAG index
        </p>
      </div>

      {canUpload && (
        <div className="card">
          <h3 className="font-semibold mb-3 flex items-center gap-2">
            <Upload className="w-4 h-4 text-glacier" /> Upload Document
          </h3>
          <p className="text-sm text-gray-400 mb-3">
            PDF, TXT, or MD (max 10 MB). File is ingested and the search index refreshes immediately.
          </p>
          <div className="flex flex-wrap items-center gap-3">
            <input
              ref={fileRef}
              type="file"
              accept=".pdf,.txt,.md,application/pdf,text/plain,text/markdown"
              className="text-sm text-gray-400 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-glacier/20 file:text-glacier file:cursor-pointer"
              onChange={(e) => handleUpload(e.target.files?.[0] || null)}
              disabled={uploadMutation.isPending}
            />
            {uploadMutation.isPending && (
              <span className="text-sm text-gray-400">Ingesting…</span>
            )}
          </div>
          {uploadMsg && <p className="text-sm text-teal mt-3">{uploadMsg}</p>}
          {uploadErr && <p className="text-sm text-critical mt-3">{uploadErr}</p>}
        </div>
      )}

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <FileText className="w-4 h-4 text-teal" /> Indexed Documents
        </h3>
        {docsLoading ? (
          <p className="text-sm text-gray-500">Loading…</p>
        ) : (docsData?.documents?.length ?? 0) === 0 ? (
          <p className="text-sm text-gray-500">No documents indexed yet. Upload a file to begin.</p>
        ) : (
          <ul className="space-y-2">
            {docsData!.documents.map((d) => (
              <li
                key={d.filename}
                className="flex items-center justify-between text-sm border border-gray-700 rounded-lg px-3 py-2"
              >
                <span className="text-gray-200 truncate">{d.filename}</span>
                <span className="text-xs text-gray-500 shrink-0 ml-3">
                  {d.chunks} chunks · {d.words} words
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-glacier" /> Search Documents
        </h3>
        <div className="flex gap-3">
          <input
            className="input-field flex-1"
            placeholder="Ask about relief guidelines, protocols, distribution..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            spellCheck={false}
          />
          <button
            className="btn-primary"
            onClick={handleSearch}
            disabled={searchMutation.isPending}
          >
            <Search className="w-4 h-4" />
          </button>
        </div>
      </div>

      {result && (
        <div className="card">
          <h3 className="font-semibold mb-3">Answer</h3>
          <FormattedAnswer answer={result.answer || ''} />
          <p className="text-xs text-gray-500 mt-4">
            Blue <span className="text-glacier">p.N</span> chips open that page in the source PDF.
          </p>
        </div>
      )}
    </div>
  );
}
