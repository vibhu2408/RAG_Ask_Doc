const checklist = [
  {
    title: "Hybrid retrieval",
    description: "UI is designed for semantic + BM25 retrieval and shows evidence chunks returned by the backend."
  },
  {
    title: "Multiple ingestion paths",
    description: "Supports local files and webpage indexing, which makes the project feel like a real product instead of a demo script."
  },
  {
    title: "Resume-ready product surface",
    description: "Dashboard, document operations, and chat workflow make your project easier to present in interviews and on GitHub."
  }
];

export function ProductionChecklist() {
  return (
    <section className="panel production-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Build notes</span>
          <h3 className="panel-title">Why this frontend is interview strong</h3>
          <p className="helper production-intro">
            Product clarity matters as much as raw functionality. These are the cues that make the app feel intentional.
          </p>
        </div>
      </div>

      <div className="production-list">
        {checklist.map((item, index) => (
          <article className="production-note" key={item.title}>
            <div className="production-note-head">
              <div className="check-icon">{index + 1}</div>
              <h4 className="section-title">{item.title}</h4>
            </div>
            <p className="helper">{item.description}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
