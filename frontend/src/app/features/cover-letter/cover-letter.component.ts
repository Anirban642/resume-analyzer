import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { SAMPLE_ANALYSIS_REPORT } from '../../core/data/sample-report';

@Component({
  selector: 'app-cover-letter',
  standalone: true,
  imports: [FormsModule, RouterLink],
  template: `
    <div class="grid-12">
      <section class="col-8 sheet" style="padding: 1.5rem;">
        <div class="mono-label">Cover Letter / Evidence-Grounded Draft</div>
        <h1 style="font-size: 2rem; margin: 0.35rem 0 0.6rem;">
          Draft from stated &amp; implied skills only
        </h1>
        <p style="color: var(--ink-secondary); max-width: 62ch;">
          Generate a concise cover letter grounded strictly in your stated and implied skills. Missing
          skills and unverified claims are excluded.
        </p>

        <div class="grid-12" style="margin-top: 1rem;">
          <div class="col-6">
            <label for="role-input" class="mono-label">Target Role</label>
            <input
              id="role-input"
              type="text"
              [(ngModel)]="targetRole"
              placeholder="e.g. Full-Stack AI Engineer"
              style="width: 100%; margin-top: 0.35rem; padding: 0.6rem; border: 1px solid var(--ink-rule); background: var(--paper-bg);"
            />
          </div>
          <div class="col-6">
            <label for="company-input" class="mono-label">Company</label>
            <input
              id="company-input"
              type="text"
              [(ngModel)]="companyName"
              placeholder="e.g. Acme Labs"
              style="width: 100%; margin-top: 0.35rem; padding: 0.6rem; border: 1px solid var(--ink-rule); background: var(--paper-bg);"
            />
          </div>
        </div>

        <div style="display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1rem;">
          <button type="button" class="btn-primary" (click)="generateDraft()">
            Draft cover letter
          </button>
          <a routerLink="/analyze" class="btn-secondary">Analyze a resume first</a>
        </div>

        @if (draft()) {
          <div class="sheet ruled-top" style="margin-top: 1.5rem; padding: 1.25rem;">
            <div class="mono-label" style="margin-bottom: 0.5rem;">Draft (Stated &amp; Implied Only)</div>
            <pre style="white-space: pre-wrap; font-family: var(--font-sans); font-size: 0.94rem; margin: 0;">{{ draft() }}</pre>
          </div>
        } @else {
          <div class="tray" style="margin-top: 1.5rem;">
            <div class="mono-label">Empty state</div>
            <p style="margin: 0.35rem 0 0; font-size: 0.9rem; color: var(--ink-secondary);">
              No draft yet. Enter a role and company, then click <strong>Draft cover letter</strong>.
            </p>
          </div>
        }
      </section>

      <aside class="col-4 tray" style="align-self: start;">
        <div class="mono-label">Included Skills (Stated &amp; Implied)</div>
        <div style="display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.6rem;">
          @for (skill of allowedSkills; track skill) {
            <span class="status-pill status-stated">{{ skill }}</span>
          }
        </div>
        <p style="font-size: 0.85rem; color: var(--ink-secondary); margin-top: 0.9rem;">
          Skills marked <strong>verify</strong> or <strong>missing</strong> are deliberately excluded
          so the letter never exaggerates your background.
        </p>
      </aside>
    </div>
  `,
})
export class CoverLetterComponent {
  targetRole = 'Full-Stack AI Engineer';
  companyName = 'your team';
  readonly allowedSkills = (SAMPLE_ANALYSIS_REPORT.classified_skills ?? [])
    .filter((s) => s.status === 'stated' || s.status === 'implied')
    .map((s) => s.name);

  readonly draft = signal<string | null>(null);

  generateDraft(): void {
    const role = this.targetRole.trim() || 'the open role';
    const company = this.companyName.trim() || 'your team';
    const skillsList = this.allowedSkills.join(', ');

    this.draft.set(
      [
        `Dear Hiring Team at ${company},`,
        '',
        `I am writing to apply for the ${role} position. Based on my resume, my experience aligns with the following stated and implied skills required for the role: ${skillsList}.`,
        '',
        `I would welcome the opportunity to discuss how my background can contribute to ${company}.`,
        '',
        'Sincerely,',
        'Candidate',
      ].join('\n'),
    );
  }
}
