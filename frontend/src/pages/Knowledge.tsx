import { useRef, useState } from 'react';
import { BookOpen, Search, Upload, FileText } from 'lucide-react';
import { useKnowledgeDocuments, useKnowledgeSearch, useKnowledgeUpload } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';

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
          <div className="text-sm text-gray-300 whitespace-pre-wrap">{result.answer}</div>

          {result.citations?.length > 0 && (
            <div className="mt-4 border-t border-gray-700 pt-4">
              <h4 className="text-sm font-medium text-gray-400 mb-2">
                Sources ({result.citations.length})
              </h4>
              {result.citations.map((c: any, i: number) => (
                <div key={i} className="bg-navy rounded-lg p-3 mb-2 text-sm">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="badge badge-info">Page {c.page}</span>
                    <span className="text-gray-400">{c.source}</span>
                    <span className="text-xs text-gray-500">Relevance: {c.relevance}</span>
                  </div>
                  <p className="text-gray-400 text-xs">{c.excerpt}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
