import { DocumentRecord } from "@/types/api";

function statusClass(status: string) {
  if (status === "failed") return "pill failed";
  if (status === "processing") return "pill processing";
  return "pill";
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
      {documents.map((document) => (
        <article className="doc-card" key={document.id}>
          <div className="doc-top">
            <div>
              <h3 className="doc-title">{document.title}</h3>
              <div className="doc-meta">
                <span>#{document.id}</span>
                <span>{document.source_type}</span>
                <span>{document.chunk_count} chunks</span>
              </div>
            </div>
            <span className={statusClass(document.status)}>{document.status}</span>
          </div>

          <p className="doc-summary">
            {document.summary || document.source_path}
          </p>
        </article>
      ))}
    </div>
  );
}
