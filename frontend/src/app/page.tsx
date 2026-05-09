import Link from "next/link";
import { AppShell } from "@/components/app-shell";
import { DashboardHero } from "@/components/dashboard-hero";
import { DocumentLibrary } from "@/components/document-library";
import { ProductionChecklist } from "@/components/production-checklist";
import { getDocuments } from "@/lib/api";

export default async function HomePage() {
  const documents = await getDocuments().catch(() => []);

  return (
    <AppShell>
      <DashboardHero documents={documents} />

      <div className="dashboard-layout">
        <div className="dashboard-overview-grid">
          <section className="panel">
            <div className="panel-header">
              <div>
                <span className="eyebrow">Workspace</span>
                <h3 className="panel-title">What this application covers</h3>
              </div>
            </div>

            <div className="check-list">
              <div className="check-item">
                <div className="check-icon">A</div>
                <div>
                  <h4 className="section-title">Document ingestion</h4>
                  <p className="helper">
                    Upload PDFs, markdown, and text files or ingest a webpage directly into your retrieval pipeline.
                  </p>
                </div>
              </div>
              <div className="check-item">
                <div className="check-icon">B</div>
                <div>
                  <h4 className="section-title">Knowledge visibility</h4>
                  <p className="helper">
                    Review indexed documents, chunk counts, and indexing status so the product feels transparent.
                  </p>
                </div>
              </div>
              <div className="check-item">
                <div className="check-icon">C</div>
                <div>
                  <h4 className="section-title">Grounded chat</h4>
                  <p className="helper">
                    Ask focused questions against all documents or a selected subset and inspect returned source chunks.
                  </p>
                </div>
              </div>
            </div>

            <div className="actions">
              <Link className="button button-primary" href="/documents">
                Open document workspace
              </Link>
              <Link className="button button-secondary" href="/chat">
                Open chat workspace
              </Link>
            </div>
          </section>

          <ProductionChecklist />
        </div>

        <section className="panel">
          <div className="panel-header">
            <div>
              <span className="eyebrow">Indexed library</span>
              <h3 className="panel-title">Latest backend knowledge assets</h3>
            </div>
          </div>
          <DocumentLibrary documents={documents} />
        </section>
      </div>
    </AppShell>
  );
}
