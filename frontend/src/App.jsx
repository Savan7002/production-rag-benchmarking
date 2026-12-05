import {useState, useEffect} from "react";
import "./App.css";

function App() {
    const [activePage, setActivePage] = useState("ask");
    const [latestResult, setLatestResult] =
        useState(null);
    return (<div className="app-shell">
        <aside className="sidebar">
            <div>
                <h2>Production RAG</h2>
                <p className="sidebar-subtitle">
                    AI Engineering Portfolio
                </p>
            </div>

            <nav className="nav">
                <button
                    className={activePage === "ask" ? "nav-item active" : "nav-item"}
                    onClick={() => setActivePage("ask")}
                >
                    Ask
                </button>

                <button
                    className={activePage === "benchmark" ? "nav-item active" : "nav-item"}
                    onClick={() => setActivePage("benchmark")}
                >
                    Benchmark
                </button>

                <button
                    className={
                        activePage === "trace"
                            ? "nav-item active"
                            : "nav-item"
                    }
                    onClick={() => setActivePage("trace")}
                >
                    Trace
                </button>
            </nav>
        </aside>

        <main className="main-content">
            {activePage === "ask" && (<AskPage onResult={setLatestResult}/>)}

            {activePage === "benchmark" && (<BenchmarkPage/>)}

            {activePage === "trace" && (
                <TracePage result={latestResult}/>
            )}
        </main>
    </div>);
}

function MetricCard({label, value}) {
    return (<article className="metric-card">
        <span>{label}</span>
        <strong>{value}</strong>
    </article>);
}

export default App;

function AskPage({onResult}) {
    const [question, setQuestion] = useState("");
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const askQuestion = async () => {
        if (!question.trim()) {
            return;
        }

        setLoading(true);
        setError("");
        setResult(null);

        try {
            const response = await fetch(
                "http://127.0.0.1:8000/api/query",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        question,
                    }),
                }
            );

            if (!response.ok) {
                throw new Error(
                    `Request failed: ${response.status}`
                );
            }

            const data = await response.json();

            setResult(data);

            if (onResult) {
                onResult(data);
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <header className="page-header">
                <p className="eyebrow">
                    RAG Playground
                </p>

                <h1>
                    Ask your knowledge base
                </h1>

                <p className="description">
                    Query the indexed Flutter and
                    Google Play Billing knowledge base.
                </p>
            </header>

            <section className="query-card">
        <textarea
            value={question}
            onChange={(event) =>
                setQuestion(event.target.value)
            }
            placeholder="Ask something about Flutter in-app purchases..."
            rows={5}
        />

                <div className="query-actions">
          <span className="hint">
            Hybrid retrieval + reranking
          </span>

                    <button
                        className="ask-button"
                        onClick={askQuestion}
                        disabled={loading}
                    >
                        {loading
                            ? "Searching..."
                            : "Ask"}
                    </button>
                </div>
            </section>

            {error && (
                <div className="error-card">
                    {error}
                </div>
            )}

            {result && (
                <>
                    <section className="answer-card">
                        <div className="section-heading">
                            <h2>Answer</h2>

                            <span
                                className={
                                    result.abstained
                                        ? "badge badge-warning"
                                        : "badge badge-success"
                                }
                            >
                {result.abstained
                    ? "Abstained"
                    : "Grounded"}
              </span>
                        </div>

                        <p className="answer-text">
                            {result.answer}
                        </p>
                    </section>

                    <section className="metrics-grid">
                        <MetricCard
                            label="Total"
                            value={`${result.timing.total_ms.toFixed(
                                0
                            )} ms`}
                        />

                        <MetricCard
                            label="Embedding"
                            value={`${result.timing.embedding_ms.toFixed(
                                0
                            )} ms`}
                        />

                        <MetricCard
                            label="Retrieval"
                            value={`${result.timing.retrieval_ms.toFixed(
                                0
                            )} ms`}
                        />

                        <MetricCard
                            label="Generation"
                            value={`${result.timing.generation_ms.toFixed(
                                0
                            )} ms`}
                        />
                    </section>

                    <section className="sources-section">
                        <div className="section-heading">
                            <h2>Sources</h2>

                            <span className="source-count">
                {result.sources.length} chunks
              </span>
                        </div>

                        <div className="sources-grid">
                            {result.sources.map(
                                (source, index) => (
                                    <article
                                        className="source-card"
                                        key={source.chunk_id}
                                    >
                                        <div className="source-card-header">
                      <span>
                        Source {index + 1}
                      </span>

                                            <span className="score">
                        {source.score.toFixed(2)}
                      </span>
                                        </div>

                                        <h3>{source.title}</h3>

                                        <p>{source.content}</p>

                                        <div className="source-meta">
                                            Chunk:{" "}
                                            {source.chunk_id.slice(
                                                0,
                                                12
                                            )}
                                            ...
                                        </div>
                                    </article>
                                )
                            )}
                        </div>
                    </section>
                </>
            )}
        </div>
    );
}

function BenchmarkPage() {
    const [data, setData] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {
        const loadBenchmark = async () => {
            try {
                const response = await fetch("http://127.0.0.1:8000/api/benchmark");

                if (!response.ok) {
                    throw new Error(`Request failed: ${response.status}`);
                }

                const result = await response.json();

                setData(result);
            } catch (err) {
                setError(err.message);
            }
        };

        loadBenchmark();
    }, []);

    return (<div>
        <header className="page-header">
            <p className="eyebrow">Evaluation</p>

            <h1>Benchmark</h1>

            <p className="description">
                Compare retrieval and generation quality.
            </p>
        </header>

        {error && (<div className="error-card">
            {error}
        </div>)}

        {!data && !error && (<p>Loading benchmark...</p>)}

        {data && (<>
            <section>
                <h2>Retrieval</h2>

                <div className="benchmark-grid">
                    <RetrievalCard
                        title="Dense"
                        data={data.retrieval.dense}
                    />

                    <RetrievalCard
                        title="Hybrid"
                        data={data.retrieval.hybrid}
                    />

                    <RetrievalCard
                        title="Hybrid + Reranker"
                        data={data.retrieval.hybrid_reranker}
                    />
                </div>
            </section>

            <section className="generation-section">
                <h2>Generation</h2>

                <div className="metrics-grid">
                    <MetricCard
                        label="Abstention Accuracy"
                        value={`${(data.generation.abstention_accuracy * 100).toFixed(1)}%`}
                    />

                    <MetricCard
                        label="Fact Coverage"
                        value={`${(data.generation.average_fact_coverage * 100).toFixed(1)}%`}
                    />

                    <MetricCard
                        label="Citation Support"
                        value={`${(data.generation.average_citation_support * 100).toFixed(1)}%`}
                    />
                </div>
            </section>
        </>)}
    </div>);
}

function RetrievalCard({
                           title, data,
                       }) {
    return (<article className="benchmark-card">
        <h3>{title}</h3>

        <MetricRow
            label="Recall@1"
            value={data.recall_at_1}
        />

        <MetricRow
            label="Recall@3"
            value={data.recall_at_3}
        />

        <MetricRow
            label="Precision@1"
            value={data.precision_at_1}
        />

        <MetricRow
            label="Precision@3"
            value={data.precision_at_3}
        />

        <MetricRow
            label="MRR"
            value={data.mrr}
        />
    </article>);
}

function MetricRow({
                       label, value,
                   }) {
    return (<div className="metric-row">
        <span>{label}</span>

        <strong>
            {value.toFixed(2)}
        </strong>
    </div>);
}

function TracePage({result}) {
    if (!result) {
        return (
            <div>
                <header className="page-header">
                    <p className="eyebrow">
                        Observability
                    </p>

                    <h1>Trace</h1>

                    <p className="description">
                        Run a query first to inspect its trace.
                    </p>
                </header>
            </div>
        );
    }

    return (
        <div>
            <header className="page-header">
                <p className="eyebrow">
                    Observability
                </p>

                <h1>Trace</h1>

                <p className="description">
                    Inspect the latest RAG request.
                </p>
            </header>

            <section className="trace-card">
                <h2>Request</h2>

                <p>
                    {result.trace.question}
                </p>
            </section>

            <section className="metrics-grid">
                <MetricCard
                    label="Candidates"
                    value={
                        result.trace.candidate_count
                    }
                />

                <MetricCard
                    label="Final Contexts"
                    value={
                        result.trace.final_context_count
                    }
                />

                <MetricCard
                    label="Top Score"
                    value={
                        result.trace.top_reranker_score
                            ?.toFixed(2) ?? "-"
                    }
                />

                <MetricCard
                    label="Abstained"
                    value={
                        result.abstained
                            ? "Yes"
                            : "No"
                    }
                />
            </section>

            <section className="trace-section">
                <h2>Pipeline Latency</h2>

                {Object.entries(
                    result.timing
                ).map(([key, value]) => (
                    <div
                        className="metric-row"
                        key={key}
                    >
                        <span>{key}</span>

                        <strong>
                            {value.toFixed(2)} ms
                        </strong>
                    </div>
                ))}
            </section>

            <section className="trace-section">
                <h2>Retrieved Context</h2>

                {result.sources.map(
                    (source, index) => (
                        <article
                            className="source-card"
                            key={source.chunk_id}
                        >
                            <strong>
                                Context {index + 1}
                            </strong>

                            <p>{source.content}</p>

                            <small>
                                Score:{" "}
                                {source.score.toFixed(4)}
                            </small>
                        </article>
                    )
                )}
            </section>
        </div>
    );
}