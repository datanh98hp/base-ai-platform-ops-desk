export default function HomePage() {
  return (
    <main className="shell">
      <section className="hero">
        <p className="eyebrow">AI BUSINESS PLATFORM</p>
        <h1>Ops Desk</h1>
        <p className="lead">Nền tảng vận hành doanh nghiệp đa tenant, ưu tiên bảo mật và kiểm soát AI.</p>
        <div className="status"><span className="dot" />Core foundation · Development</div>
      </section>
      <section className="panel">
        <h2>Platform modules</h2>
        <div className="modules">
          <article><strong>Core Platform</strong><span>Identity · Tenant · RBAC · Audit</span></article>
          <article><strong>Document Engine</strong><span>Ingestion · Parsing · Metadata</span></article>
          <article><strong>Knowledge</strong><span>Permission-aware retrieval · RAG</span></article>
          <article><strong>AI Harness</strong><span>Security · Execution · Quality</span></article>
        </div>
        <p className="note">Autonomous agent write actions are disabled by default. This is starter scaffolding, not a production release.</p>
      </section>
    </main>
  );
}
