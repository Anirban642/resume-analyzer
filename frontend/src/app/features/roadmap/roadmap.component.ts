import { Component, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

import { SAMPLE_ANALYSIS_REPORT } from '../../core/data/sample-report';

interface RoadmapStep {
  order: number;
  skill: string;
  priority: 'must' | 'good';
  action: string;
}

@Component({
  selector: 'app-roadmap',
  standalone: true,
  imports: [RouterLink],
  template: `
    <div class="grid-12">
      <section class="col-8 sheet" style="padding: 1.5rem;">
        <div class="mono-label">Roadmap / Ordered Study Plan</div>
        <h1 style="font-size: 2rem; margin: 0.35rem 0 0.6rem;">Close your skill gaps in order</h1>
        <p style="color: var(--ink-secondary); max-width: 62ch;">
          Missing and verify requirements sorted into a practical study sequence: must-haves first,
          then good-to-have skills.
        </p>

        <div style="display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1rem;">
          <button type="button" class="btn-primary" (click)="buildRoadmap()">Build roadmap</button>
          <a routerLink="/analyze" class="btn-secondary">Back to Analyze</a>
        </div>

        @if (steps().length > 0) {
          <div class="ruled-top" style="margin-top: 1.5rem;">
            @for (step of steps(); track step.skill) {
              <div
                class="sheet"
                style="padding: 0.95rem 1.1rem; margin-bottom: 0.75rem; display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem;"
              >
                <div>
                  <div class="mono-label">Step 0{{ step.order }} · {{ step.priority }}</div>
                  <strong style="font-size: 1.05rem;">{{ step.skill }}</strong>
                  <p style="margin: 0.2rem 0 0; font-size: 0.88rem; color: var(--ink-secondary);">
                    {{ step.action }}
                  </p>
                </div>
                <span
                  class="status-pill"
                  [class]="step.priority === 'must' ? 'status-pill status-verify' : 'status-pill status-missing'"
                >
                  {{ step.priority }}
                </span>
              </div>
            }
          </div>
        } @else {
          <div class="tray" style="margin-top: 1.5rem;">
            <div class="mono-label">Empty state</div>
            <p style="margin: 0.35rem 0 0; font-size: 0.9rem; color: var(--ink-secondary);">
              No roadmap yet. Click <strong>Build roadmap</strong> to order your missing and verify
              skills.
            </p>
          </div>
        }
      </section>

      <aside class="col-4 tray" style="align-self: start;">
        <div class="mono-label">Ordering Rule</div>
        <p style="font-size: 0.88rem; color: var(--ink-secondary); margin: 0.5rem 0 0;">
          Must-have gaps appear first so you spend time where it has the highest impact on role fit.
        </p>
      </aside>
    </div>
  `,
})
export class RoadmapComponent {
  readonly steps = signal<RoadmapStep[]>([]);

  buildRoadmap(): void {
    const skills = (SAMPLE_ANALYSIS_REPORT.classified_skills ?? []).filter(
      (s) => s.status === 'verify' || s.status === 'missing',
    );
    const ordered = [
      ...skills.filter((s) => s.tier === 'must'),
      ...skills.filter((s) => s.tier !== 'must'),
    ];
    this.steps.set(
      ordered.map((s, idx) => ({
        order: idx + 1,
        skill: s.name,
        priority: s.tier === 'must' ? 'must' : 'good',
        action:
          s.status === 'verify'
            ? `Review your past work for ${s.name} and add clear evidence only if accurate.`
            : `Build one small focused project or lab practicing ${s.name}.`,
      })),
    );
  }
}
