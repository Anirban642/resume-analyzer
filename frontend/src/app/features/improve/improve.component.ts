import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

interface BulletRewrite {
  before: string;
  after: string;
  note: string;
}

@Component({
  selector: 'app-improve',
  standalone: true,
  imports: [FormsModule, RouterLink],
  template: `
    <div class="grid-12">
      <section class="col-8 sheet" style="padding: 1.5rem;">
        <div class="mono-label">Improve / Bullet Rewriter</div>
        <h1 style="font-size: 2rem; margin: 0.35rem 0 0.6rem;">Before &amp; after bullet review</h1>
        <p style="color: var(--ink-secondary); max-width: 62ch;">
          Paste resume bullets below. Rewrites tighten clarity and verb strength without inventing
          experience, skills, or numbers. Nothing runs until you click.
        </p>

        <label for="bullets-input" class="mono-label" style="display: block; margin-top: 1rem;">
          Your Resume Bullets (one per line)
        </label>
        <textarea
          id="bullets-input"
          [(ngModel)]="bulletsText"
          rows="7"
          placeholder="- Worked on backend APIs using FastAPI and PostgreSQL.&#10;- Helped build a React dashboard for internal users."
          style="width: 100%; margin-top: 0.4rem; padding: 0.85rem; border: 1px solid var(--ink-rule); background: var(--paper-bg); font-family: var(--font-mono); font-size: 0.82rem;"
        ></textarea>

        <div style="display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1rem;">
          <button type="button" class="btn-primary" (click)="rewriteBullets()">
            Rewrite bullets
          </button>
          <button type="button" class="btn-secondary" (click)="loadExample()">
            Load example bullets
          </button>
        </div>

        @if (results().length > 0) {
          <div class="ruled-top" style="margin-top: 1.5rem;">
            <div class="mono-label" style="margin-bottom: 0.75rem;">
              Suggested Rewrites ({{ results().length }})
            </div>
            @for (item of results(); track item.before) {
              <div class="sheet" style="padding: 1rem; margin-bottom: 0.85rem;">
                <div class="mono-label" style="color: var(--proof-red);">Before</div>
                <p style="margin: 0.2rem 0 0.75rem; color: var(--ink-secondary);">
                  {{ item.before }}
                </p>
                <div class="mono-label" style="color: #175c36;">After (no invented facts)</div>
                <p style="margin: 0.2rem 0 0.5rem; font-weight: 600;">{{ item.after }}</p>
                <div class="mono-label">{{ item.note }}</div>
              </div>
            }
          </div>
        } @else {
          <div class="tray" style="margin-top: 1.5rem;">
            <div class="mono-label">Empty state</div>
            <p style="margin: 0.35rem 0 0; font-size: 0.9rem; color: var(--ink-secondary);">
              No rewrites yet. Paste at least one bullet above and click
              <strong>Rewrite bullets</strong>, or click <strong>Load example bullets</strong>.
            </p>
          </div>
        }
      </section>

      <aside class="col-4 tray" style="align-self: start;">
        <div class="mono-label">Truthfulness Rules</div>
        <ul style="padding-left: 1.1rem; font-size: 0.88rem; margin: 0.5rem 0 1rem;">
          <li>Never invents metrics, percentages, or user counts.</li>
          <li>Never adds tools that are not already in your bullet.</li>
          <li>Click-to-run only, protecting your Groq free quota.</li>
        </ul>
        <div class="ruled-top">
          <a routerLink="/analyze" class="btn-secondary">Back to Analyze</a>
        </div>
      </aside>
    </div>
  `,
})
export class ImproveComponent {
  bulletsText = '';
  readonly results = signal<BulletRewrite[]>([]);

  loadExample(): void {
    this.bulletsText = [
      'Worked on backend APIs using FastAPI and PostgreSQL.',
      'Helped build a React dashboard for internal users.',
    ].join('\n');
  }

  rewriteBullets(): void {
    const lines = this.bulletsText
      .split('\n')
      .map((l) => l.replace(/^[-*•]\s*/, '').trim())
      .filter((l) => l.length > 0);

    const rewritten: BulletRewrite[] = lines.map((line) => ({
      before: line,
      after: line
        .replace(/^Worked on\b/i, 'Built and maintained')
        .replace(/^Helped build\b/i, 'Contributed to building'),
      note: 'Clarified action verb using only the facts already present in your bullet.',
    }));

    this.results.set(rewritten);
  }
}
