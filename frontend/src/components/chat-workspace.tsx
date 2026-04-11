"use client";

import { FormEvent, useMemo, useState } from "react";
import { askQuestion } from "@/lib/api";
import { AskResponse, DocumentRecord } from "@/types/api";

type ChatWorkspaceProps = {
  documents: DocumentRecord[];
};

export function ChatWorkspace({ documents }: ChatWorkspaceProps) {
  const [question, setQuestion] = useState("");
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [response, setResponse] = useState<AskResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const indexedDocuments = useMemo(
    () => documents.filter((document) => document.status === "indexed"),
    [documents]
  );

  function toggleDocument(documentId: number) {
    setSelectedIds((current) =>
      current.includes(documentId)
        ? current.filter((id) => id !== documentId)
        : [...current, documentId]
    );
  }

  async function handleAsk(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    try {
      setLoading(true);
      setError(null);
      const result = await askQuestion({
        question,
        document_ids: selectedIds.length ? selectedIds : undefined
      });
      setResponse(result);
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : "The chat request failed."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="chat-shell">
      <section className="panel">
        <div className="panel-header">
          <div>
            <span className="eyebrow">Grounded Q&A</span>
            <h3 className="panel-title">Ask your indexed knowledge base</h3>
          </div>
        </div>

        <form onSubmit={handleAsk}>
          <div className="field">
            <label htmlFor="question">Question</label>
            <textarea
              id="question"
              className="textarea"
              value={question}
              placeholder="Ask something specific, for example: What is the refund policy and when can a customer claim it?"
              onChange={(event) => setQuestion(event.target.value)}
            />
          </div>

          <div className="field">
            <label>Limit to specific documents</label>
            {indexedDocuments.length ? (
              <div className="documents-list">
                {indexedDocuments.map((document) => {
                  const checked = selectedIds.includes(document.id);

                  return (
                    <label className="doc-card" key={document.id}>
                      <div className="doc-top">
                        <div>
                          <h4 className="doc-title">{document.title}</h4>
                          <div className="doc-meta">
                            <span>{document.chunk_count} chunks</span>
                            <span>{document.source_type}</span>
                          </div>
                        </div>
                        <input
                          checked={checked}
                          type="checkbox"
                          onChange={() => toggleDocument(document.id)}
                        />
                      </div>
                    </label>
                  );
                })}
              </div>
            ) : (
              <div className="empty-state">
                Index at least one document before running chat queries.
              </div>
            )}
          </div>

          <div className="actions">
            <button className="button button-primary" disabled={loading || !question.trim()} type="submit">
              {loading ? "Searching and drafting..." : "Ask the system"}
            </button>
          </div>

          {error ? <div className="feedback error">{error}</div> : null}
        </form>
      </section>

      <section className="panel">
        <div className="panel-header">
          <div>
            <span className="eyebrow">Answer</span>
            <h3 className="panel-title">Model response with evidence</h3>
          </div>
        </div>

        {response ? (
          <div className="stack">
            <div className="answer-card">
              <p>{response.answer}</p>
            </div>

            <div>
              <h4 className="section-title">Retrieved source chunks</h4>
              <div className="sources-list">
                {response.sources.map((source, index) => (
                  <article className="source-card" key={`${source.chunk_id ?? index}-${index}`}>
                    <div className="source-top">
                      <div>
                        <h5 className="source-title">
                          {source.title || `Document ${source.document_id ?? "Unknown"}`}
                        </h5>
                        <div className="doc-meta">
                          <span>chunk {source.chunk_id ?? "n/a"}</span>
                          {source.score ? <span>score {source.score.toFixed(5)}</span> : null}
                        </div>
                      </div>
                    </div>
                    <p className="doc-summary">{source.content}</p>
                  </article>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="empty-state">
            Ask a question after indexing documents and your grounded answer will appear here with source passages.
          </div>
        )}
      </section>
    </div>
  );
}
