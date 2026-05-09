import { DocumentRecord } from "@/types/api";

function statusClass(status: string) {
  if (status === "failed") return "pill failed";
  if (status === "processing") return "pill processing";
  return "pill";
}

function normalizeText(value: string) {
  return value.replace(/\s+/g, " ").trim();
}

function summarizeFailure(rawValue: string) {
  const value = normalizeText(rawValue);

  if (/insufficient_quota/i.test(value)) {
    return "Indexing paused because the connected OpenAI account has insufficient quota. Update billing or quota, then retry.";
  }

  if (/429/i.test(value)) {
    return "Indexing hit a provider rate limit. Wait a moment, then retry when quota is available again.";
  }

  if (/401 client error|unauthorized/i.test(value)) {
    return "This source could not be indexed because it requires authorization before the backend can fetch it.";
  }

  return value;
}

function getSummary(document: DocumentRecord) {
  const fallback = document.summary?.trim() || document.source_path;

  if (!fallback) {
    return null;
  }

  return document.status === "failed"
    ? summarizeFailure(fallback)
    : normalizeText(fallback);
}

export function DocumentLibrary({
  documents
}: {
  documents: DocumentRecord[];
}) {
  if (documents.length === 0) {
    return (
      <div className="empty-state">
        No documents indexed yet. Upload your first PDF, markdown file, or web page to start the RAG workflow.
      </div>
    );
  }

  return (
    <div className="documents-list">
      {documents.map((document) => {
        const summary = getSummary(document);
        const showSourcePath =
          document.source_path && normalizeText(document.source_path) !== normalizeText(document.title);

        return (
          <article
            className={`doc-card ${document.status === "failed" ? "doc-card-failed" : ""}`}
            key={document.id}
          >
            <div className="doc-top">
              <div className="doc-copy">
                <h3 className="doc-title" title={document.title}>{document.title}</h3>
                <div className="doc-meta">
                  <span>#{document.id}</span>
                  <span>{document.source_type}</span>
                  <span>{document.chunk_count} chunks</span>
                </div>
              </div>
              <span className={statusClass(document.status)}>{document.status}</span>
            </div>

            {showSourcePath ? (
              <p className="doc-source" title={document.source_path}>
                {document.source_path}
              </p>
            ) : null}

            {summary ? (
              <p className={`doc-summary ${document.status === "failed" ? "doc-summary-error" : ""}`}>
                {summary}
              </p>
            ) : null}
          </article>
        );
      })}
    </div>
  );
}
