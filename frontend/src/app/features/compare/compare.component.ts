import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

interface JobComparisonRow {
  label: string;
  matched: string[];
  missing: string[];
  score: number;
}

@Component({
  selector: 'app-compare',
  standalone: true,
  imports: [FormsModule, RouterLink],
  template: `
    <div class="grid-12">
      <section class="col-12 sheet" style="padding: 1.5rem;">
        <div class="mono-label">Compare / One Resume vs. 2–3 Jobs</div>
        <h1 style="font-size: 2rem; margin: 0.35rem 0 0.6rem;">Compare role fit side by side</h1>
        <p style="color: var(--ink-secondary); max-width: 65ch;">
          Paste your resume and 2 or 3 target job postings (comma-separated skills or full text).
          This quick deterministic comparison runs locally in your browser — no LLM call used.
        </p>

        <div class="grid-12" style="margin-top: 1rem;">
          <div class="col-6">
            <label for="cmp-resume" class="mono-label">Your Resume</label>
            <textarea
              id="cmp-resume"
              [(ngModel)]="resumeText"
              rows="5"
              style="width: 100%; margin-top: 0.35rem; padding: 0.7rem; border: 1px solid var(--ink-rule); background: var(--paper-bg); font-family: var(--font-mono); font-size: 0.8rem;"
            ></textarea>
          </div>
          <div class="col-6">
            <label for="cmp-job-a" class="mono-label">Job A Skills / Requirements</label>
            <textarea
              id="cmp-job-a"
              [(ngModel)]="jobA"
              rows="5"
              style="width: 100%; margin-top: 0.35rem; padding: 0.7rem; border: 1px solid var(--ink-rule); background: var(--paper-bg); font-family: var(--font-mono); font-size: 0.8rem;"
            ></textarea>
          </div>
          <div class="col-6">
            <label for="cmp-job-b" class="mono-label">Job B Skills / Requirements</label>
            <textarea
              id="cmp-job-b"
              [(ngModel)]="jobB"
              rows="4"
              style="width: 100%; margin-top: 0.35rem; padding: 0.7rem; border: 1px solid var(--ink-rule); background: var(--paper-bg); font-family: var(--font-mono); font-size: 0.8rem;"
            ></textarea>
          </div>
          <div class="col-6">
            <label for="cmp-job-c" class="mono-label">Job C (Optional)</label>
            <textarea
              id="cmp-job-c"
              [(ngModel)]="jobC"
              rows="4"
              style="width: 100%; margin-top: 0.35rem; padding: 0.7rem; border: 1px solid var(--ink-rule); background: var(--paper-bg); font-family: var(--font-mono); font-size: 0.8rem;"
            ></textarea>
          </div>
        </div>

        <div style="display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1rem;">
          <button type="button" class="btn-primary" (click)="runCompare()">Compare jobs</button>
          <a routerLink="/analyze" class="btn-secondary">Back to Analyze</a>
        </div>

        @if (rows().length > 0) {
          <div class="grid-12 ruled-top" style="margin-top: 1.5rem;">
            @for (row of rows(); track row.label) {
              <div class="col-4 tray">
                <div style="display: flex; justify-content: space-between; align-items: baseline;">
                  <strong>{{ row.label }}</strong>
                  <span class="status-pill status-stated">{{ row.score }}%</span>
                </div>
                <div class="mono-label" style="margin-top: 0.75rem;">Matched ({{ row.matched.length }})</div>
                <div style="display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.35rem;">
                  @for (s of row.matched; track s) {
                    <span class="status-pill status-stated">{{ s }}</span>
                  }
                </div>
                <div class="mono-label" style="margin-top: 0.75rem;">Missing ({{ row.missing.length }})</div>
                <div style="display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.35rem;">
                  @for (s of row.missing; track s) {
                    <span class="status-pill status-missing">{{ s }}</span>
                  }
                </div>
              </div>
            }
          </div>
        }
      </section>
    </div>
  `,
})
export class CompareComponent {
  resumeText = 'TypeScript, Python, FastAPI, React, PostgreSQL, Docker, RAG, LLM APIs';
  jobA = 'TypeScript, Python, FastAPI, PostgreSQL, Docker';
  jobB = 'Java, Spring Boot, Kubernetes, AWS, Redis';
  jobC = 'React, TypeScript, Docker, CI/CD';

  readonly rows = signal<JobComparisonRow[]>([]);

  runCompare(): void {
    const resumeLower = this.resumeText.toLowerCase();
    const candidates = [
      { label: 'Job A', text: this.jobA },
      { label: 'Job B', text: this.jobB },
      { label: 'Job C', text: this.jobC },
    ].filter((c) => c.text.trim().length > 0);

    const results: JobComparisonRow[] = candidates.map((c) => {
      const tokens = c.text
        .split(/[\n,;]+/)
        .map((t) => t.trim())
        .filter((t) => t.length > 0);
      const matched = tokens.filter((t) => resumeLower.includes(t.toLowerCase()));
      const missing = tokens.filter((t) => !resumeLower.includes(t.toLowerCase()));
      const score = tokens.length > 0 ? Math.round((matched.length / tokens.length) * 100) : 0;
      return { label: c.label, matched, missing, score };
    });

    this.rows.set(results);
  }
}
