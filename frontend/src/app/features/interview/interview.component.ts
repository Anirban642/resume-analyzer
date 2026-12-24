import { Component, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

import { SAMPLE_ANALYSIS_REPORT } from '../../core/data/sample-report';

interface InterviewQuestion {
  topic: string;
  source: 'stated' | 'verify' | 'missing';
  question: string;
  hint: string;
}

@Component({
  selector: 'app-interview',
  standalone: true,
  imports: [RouterLink],
  template: `
    <div class="grid-12">
      <section class="col-8 sheet" style="padding: 1.5rem;">
        <div class="mono-label">Interview Prep / Projects &amp; Gaps</div>
        <h1 style="font-size: 2rem; margin: 0.35rem 0 0.6rem;">Practice questions</h1>
        <p style="color: var(--ink-secondary); max-width: 62ch;">
          Questions are derived from your stated projects, items marked <strong>verify</strong>, and
          missing skills. Click the button below to generate your question list.
        </p>

        <div style="display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1rem;">
          <button type="button" class="btn-primary" (click)="generateQuestions()">
            Generate questions
          </button>
          <a routerLink="/analyze" class="btn-secondary">Analyze a resume</a>
        </div>

        @if (questions().length > 0) {
          <div class="ruled-top" style="margin-top: 1.5rem;">
            @for (q of questions(); track q.question; let i = $index) {
              <div class="sheet" style="padding: 1rem; margin-bottom: 0.85rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; gap: 0.5rem;">
                  <span class="mono-label">Q{{ i + 1 }} · {{ q.topic }}</span>
                  <span class="status-pill" [class]="'status-pill status-' + q.source">
                    {{ q.source }}
                  </span>
                </div>
                <p style="font-weight: 600; margin: 0.4rem 0;">{{ q.question }}</p>
                <div class="mono-label">{{ q.hint }}</div>
              </div>
            }
          </div>
        } @else {
          <div class="tray" style="margin-top: 1.5rem;">
            <div class="mono-label">Empty state</div>
            <p style="margin: 0.35rem 0 0; font-size: 0.9rem; color: var(--ink-secondary);">
              No questions generated yet. Click <strong>Generate questions</strong> to build a
              targeted practice list from the current report.
            </p>
          </div>
        }
      </section>

      <aside class="col-4 tray" style="align-self: start;">
        <div class="mono-label">How to prepare</div>
        <ul style="padding-left: 1.1rem; font-size: 0.88rem; margin: 0.5rem 0 0;">
          <li>For <strong>stated</strong> skills: prepare concrete architecture trade-offs.</li>
          <li>For <strong>verify</strong> items: decide if you have real experience to share.</li>
          <li>For <strong>missing</strong> skills: be honest and explain how you would ramp up.</li>
        </ul>
      </aside>
    </div>
  `,
})
export class InterviewComponent {
  readonly questions = signal<InterviewQuestion[]>([]);

  generateQuestions(): void {
    const skills = SAMPLE_ANALYSIS_REPORT.classified_skills ?? [];
    const list: InterviewQuestion[] = [];

    for (const s of skills.filter((x) => x.status === 'stated').slice(0, 2)) {
      list.push({
        topic: s.name,
        source: 'stated',
        question: `Walk through a concrete project where you used ${s.name}. What trade-offs did you make?`,
        hint: 'Focus on decisions, constraints, and what you actually built.',
      });
    }
    for (const s of skills.filter((x) => x.status === 'verify').slice(0, 2)) {
      list.push({
        topic: s.name,
        source: 'verify',
        question: `Your resume does not explicitly list ${s.name}. Do you have hands-on experience with it?`,
        hint: 'Answer honestly — share real examples or note your plan to learn.',
      });
    }
    for (const s of skills.filter((x) => x.status === 'missing').slice(0, 1)) {
      list.push({
        topic: s.name,
        source: 'missing',
        question: `This role lists ${s.name} as a nice-to-have. How would you get up to speed on it?`,
        hint: 'Relate it to a similar tool you already know well.',
      });
    }

    this.questions.set(list);
  }
}
