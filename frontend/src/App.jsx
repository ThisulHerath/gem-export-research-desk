import { useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

const examples = [
  "How can a Sri Lankan gem dealer export sapphires?",
  "What documents are needed for a gem dealer licence?",
  "What record keeping guidance applies to gem dealers?",
];

export default function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function runResearch(event) {
    event.preventDefault();
    if (!question.trim() || loading) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question.trim() }),
      });

      if (!response.ok) {
        throw new Error("Research failed. Check the backend terminal.");
      }

      setResult(await response.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="workspace">
      <header className="topbar">
        <div className="brand">
          <span className="mark">G</span>
          <div>
            <strong>Gem Export Research Desk</strong>
            <small>Research workspace</small>
          </div>
        </div>
        <span className="badge">Sri Lanka</span>
      </header>

      <section className="intro">
        <p className="eyebrow">MULTI-AGENT RESEARCH</p>
        <h1>Research with evidence.</h1>
        <p>Explore gem licensing, export procedures and compliance guidance.</p>
      </section>

      <form className="composer" onSubmit={runResearch}>
        <label htmlFor="question">Research question</label>
        <textarea
          id="question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about Sri Lankan gem exports..."
          maxLength={2000}
          rows={4}
        />
        <button disabled={loading || !question.trim()}>
          {loading ? "Researching…" : "Generate report →"}
        </button>
      </form>

      <section className="examples">
        <p>Try a question</p>
        {examples.map((example) => (
          <button key={example} onClick={() => setQuestion(example)} disabled={loading}>
            {example}
          </button>
        ))}
      </section>

      {error && <p role="alert" className="error">{error}</p>}

      {loading && (
        <p role="status" className="status">
          Planning, retrieving evidence and reviewing your report…
        </p>
      )}

      {result && (
        <section className="report">
          <div className="reportHeader">
            <h2>Research report</h2>
            <span className={result.approved ? "approved" : "pending"}>
              {result.approved ? "Review passed" : "Review needs attention"}
            </span>
          </div>
          <p className="review">
            {result.review_feedback} · Revisions {result.revisions}
          </p>
          <article>
            <ReactMarkdown>{result.report}</ReactMarkdown>
          </article>
        </section>
      )}
    </main>
  );
}