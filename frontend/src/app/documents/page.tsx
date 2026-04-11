"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { DocumentLibrary } from "@/components/document-library";
import { UploadPanel } from "@/components/upload-panel";
import { getDocuments } from "@/lib/api";
import { DocumentRecord } from "@/types/api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function refreshDocuments() {
    try {
      setError(null);
      const data = await getDocuments();
      setDocuments(data);
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : "Failed to load documents."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refreshDocuments();
  }, []);

  function handleDocumentCreated(document: DocumentRecord) {
    setDocuments((current) => [document, ...current]);
  }

  return (
    <AppShell>
      <section className="panel" style={{ marginBottom: 22 }}>
        <div className="panel-header">
          <div>
            <span className="eyebrow">Documents</span>
            <h2 className="panel-title">Ingestion and indexing workspace</h2>
            <p className="helper">
              Use this page to push data into the backend and track what is available for retrieval.
            </p>
          </div>
        </div>
      </section>

      <div className="content-grid">
        <UploadPanel onDocumentCreated={handleDocumentCreated} />

        <section className="panel">
          <div className="panel-header">
            <div>
              <span className="eyebrow">Library</span>
              <h3 className="panel-title">Indexed document inventory</h3>
            </div>
            <button className="button button-secondary" onClick={() => void refreshDocuments()} type="button">
              Refresh
            </button>
          </div>

          {loading ? <div className="empty-state">Loading documents...</div> : null}
          {error ? <div className="feedback error">{error}</div> : null}
          {!loading && !error ? <DocumentLibrary documents={documents} /> : null}
        </section>
      </div>
    </AppShell>
  );
}
