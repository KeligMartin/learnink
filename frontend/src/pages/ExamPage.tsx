import { useCallback, useEffect, useState } from 'react';
import { api } from '../api/client';
import type { Exam, ExamQueryResult } from '../api/types';
import { useAuth } from '../auth/AuthContext';
import { QueryEditor } from '../components/QueryEditor';
import { ResultTable } from '../components/ResultTable';
import { SchemaExplorer } from '../components/SchemaExplorer';

const DEFAULT_QUERY = "-- Écrivez la requête demandée puis Ctrl + Entrée pour l'exécuter\nSELECT ";

interface HistoryEntry {
  query: string;
  ok: boolean;
  at: string;
}

function storageKey(userId: number | undefined) {
  return `learnink.exam.${userId ?? 'anonyme'}`;
}

/** Requêtes libres sur les tables de l'examen : pas de note, l'enseignant demande les requêtes en direct. */
export function ExamPage() {
  const { user } = useAuth();
  const [exam, setExam] = useState<Exam | null>(null);
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [outcome, setOutcome] = useState<ExamQueryResult | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.exam().then(setExam).catch((e) => setError(e.message));
    try {
      const saved = localStorage.getItem(storageKey(user?.id));
      if (saved) setQuery(saved);
    } catch {
      /* stockage indisponible */
    }
  }, [user?.id]);

  const changeQuery = (value: string) => {
    setQuery(value);
    try {
      localStorage.setItem(storageKey(user?.id), value);
    } catch {
      /* stockage indisponible */
    }
  };

  const run = useCallback(async () => {
    if (running || !query.trim()) return;
    setRunning(true);
    setError(null);
    try {
      const result = await api.examQuery(query);
      setOutcome(result);
      const at = new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
      setHistory((h) => [{ query, ok: !result.error, at }, ...h].slice(0, 30));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Exécution impossible.');
    } finally {
      setRunning(false);
    }
  }, [query, running]);

  if (error && !exam) return <p className="page form-error">{error}</p>;
  if (!exam) return <div className="page-loading">Chargement…</div>;
  if (!exam.enabled) {
    return (
      <div className="page">
        <div className="card empty">
          <h2>Examen</h2>
          <p className="muted">Aucun examen n'est ouvert pour votre jeu de données.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="workspace">
      <aside className="panel statement">
        <span className="level-number">Examen</span>
        <h1>{exam.title}</h1>
        <p className="muted">
          Écrivez les requêtes que l'enseignant vous demande. Aucune note n'est calculée ici : seules les tables de
          l'examen sont listées ci-dessous.
        </p>
        <h2>Tables de l'examen</h2>
        <SchemaExplorer schema={exam.schema ?? undefined} />
        {history.length > 0 && (
          <>
            <h2>Mes requêtes</h2>
            <ul className="history">
              {history.map((h, i) => (
                <li key={i}>
                  <button type="button" onClick={() => changeQuery(h.query)} title="Recharger cette requête">
                    <span className={h.ok ? 'ok' : 'ko'}>{h.ok ? '✓' : '✗'}</span>
                    <code>{h.query.replace(/\s+/g, ' ').slice(0, 60)}</code>
                    <time className="muted">{h.at}</time>
                  </button>
                </li>
              ))}
            </ul>
          </>
        )}
      </aside>

      <section className="panel editor-panel">
        <div className="editor-toolbar">
          <span className="muted">Lecture seule · SELECT uniquement</span>
          <div className="toolbar-actions">
            <button type="button" className="button button-primary" onClick={run} disabled={running}>
              {running ? 'Exécution…' : '▶ Exécuter'} <kbd>Ctrl ↵</kbd>
            </button>
          </div>
        </div>
        <QueryEditor engine="SQL" value={query} onChange={changeQuery} onRun={run} schema={exam.schema ?? undefined} />
        <div className="output">
          {error && <p className="form-error">{error}</p>}
          {outcome ? (
            outcome.error ? (
              <div className="card">
                <p className="form-error">{outcome.error}</p>
                {outcome.hints.map((hint) => (
                  <p key={hint} className="muted">
                    💡 {hint}
                  </p>
                ))}
              </div>
            ) : (
              outcome.result && <ResultTable result={outcome.result} />
            )
          ) : (
            <p className="muted placeholder">Exécutez votre requête pour voir le résultat.</p>
          )}
        </div>
      </section>
    </div>
  );
}
