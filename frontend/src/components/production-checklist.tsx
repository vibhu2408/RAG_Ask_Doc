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
    <section className="panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Build notes</span>
          <h3 className="panel-title">Why this frontend is interview strong</h3>
        </div>
      </div>

      <div className="check-list">
        {checklist.map((item, index) => (
          <div className="check-item" key={item.title}>
            <div className="check-icon">{index + 1}</div>
            <div>
              <h4 className="section-title">{item.title}</h4>
              <p className="helper">{item.description}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
