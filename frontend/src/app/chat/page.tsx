"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/app-shell";
import { ChatWorkspace } from "@/components/chat-workspace";
import { getDocuments } from "@/lib/api";
import { DocumentRecord } from "@/types/api";

export default function ChatPage() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadDocuments() {
      try {
        setError(null);
        const data = await getDocuments();
        setDocuments(data);
      } catch (caughtError) {
        setError(
          caughtError instanceof Error
            ? caughtError.message
            : "Failed to load available documents."
        );
      } finally {
        setLoading(false);
      }
    }

    void loadDocuments();
  }, []);

  return (
    <AppShell>
      <section className="panel" style={{ marginBottom: 22 }}>
        <div className="panel-header">
          <div>
            <span className="eyebrow">Chat</span>
            <h2 className="panel-title">Question answering over indexed documents</h2>
            <p className="helper">
              Ask questions grounded in the content you uploaded and inspect the retrieved source chunks that support the answer.
            </p>
          </div>
        </div>
      </section>

      {loading ? <div className="empty-state">Loading document context...</div> : null}
      {error ? <div className="feedback error">{error}</div> : null}
      {!loading && !error ? <ChatWorkspace documents={documents} /> : null}
    </AppShell>
  );
}
