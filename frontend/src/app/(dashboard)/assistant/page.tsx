"use client";

import { useState } from "react";
import { PageHeader } from "@/components/ui/PageHeader";
import { askAssistant, isPublicSnapshot } from "@/lib/api";
import type { AssistantResponse } from "@/lib/types";
import styles from "../dashboard.module.css";

export default function AssistantPage() {
  const publicDemo = isPublicSnapshot();
  const [question, setQuestion] = useState("What was total GMV and how many orders did we have?");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<AssistantResponse | null>(null);

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(await askAssistant(question));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Assistant failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className={styles.stack}>
      <PageHeader
        title="Analytics assistant"
        description={
          publicDemo
            ? "The chatbot is not on this public snapshot. It needs FastAPI, Groq, and a read-only Snowflake Gold session — run the app locally."
            : "Ask in plain language. Qwen writes SQL, FastAPI allows only SELECT on GOLD, then the model answers from the table. Repeat questions hit the Snowflake cache."
        }
      />
      {publicDemo ? (
        <p className={styles.note}>
          This GitHub Pages site is a frozen Gold dashboard: no FastAPI, no Snowflake, no generated SQL.
          Clone the repo and use start.ps1 to try the assistant.
        </p>
      ) : (
        <>
          <form className={styles.assistantForm} onSubmit={onSubmit}>
            <label htmlFor="question">Stakeholder question</label>
            <textarea
              id="question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              rows={3}
              required
            />
            <button type="submit" disabled={loading}>
              {loading ? "Running Gold query…" : "Ask"}
            </button>
          </form>
          {error ? <p className={styles.note}>{error}</p> : null}
          {result ? (
            <>
              <p className={styles.note}>
                {result.cached ? "Answered from cache. " : "Fresh Gold query. "}
                Model {result.model}. The browser never connects to Snowflake.
              </p>
              <article className={styles.answerCard}>
                <h2>Answer</h2>
                <p>{result.answer}</p>
              </article>
              <pre className={styles.sqlBlock}>{result.sql}</pre>
              {result.rows.length ? (
                <div className={styles.tableWrap}>
                  <table>
                    <thead>
                      <tr>
                        {Object.keys(result.rows[0]).map((column) => (
                          <th key={column}>{column}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {result.rows.slice(0, 50).map((row, index) => (
                        <tr key={index}>
                          {Object.keys(result.rows[0]).map((column) => (
                            <td key={column}>{String(row[column] ?? "")}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className={styles.note}>The query returned no rows.</p>
              )}
            </>
          ) : null}
        </>
      )}
    </div>
  );
}
