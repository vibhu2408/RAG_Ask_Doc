import { DocumentRecord } from "@/types/api";

type DashboardHeroProps = {
  documents: DocumentRecord[];
};

export function DashboardHero({ documents }: DashboardHeroProps) {
  const indexedDocuments = documents.filter((doc) => doc.status === "indexed");
  const totalChunks = indexedDocuments.reduce(
    (count, doc) => count + doc.chunk_count,
    0
  );

  return (
    <section className="hero">
      <div className="hero-copy">
        <span className="eyebrow">Production-ready RAG UI</span>
        <h2>Upload knowledge. Ask sharp questions. Cite every answer.</h2>
        <p>
          This interface is designed to sit on top of your FastAPI + Chroma backend and
          turn document ingestion into a polished product experience.
        </p>
      </div>

      <div className="hero-stats">
        <div className="metric">
          <span className="metric-label">Indexed documents</span>
          <span className="metric-value">{indexedDocuments.length}</span>
          <span className="metric-note">Ready for grounded retrieval</span>
        </div>
        <div className="metric">
          <span className="metric-label">Knowledge chunks</span>
          <span className="metric-value">{totalChunks}</span>
          <span className="metric-note">Hybrid retrieval works best with dense chunk coverage</span>
        </div>
      </div>
    </section>
  );
}
