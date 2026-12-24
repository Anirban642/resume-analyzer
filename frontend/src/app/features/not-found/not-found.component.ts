import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-not-found',
  standalone: true,
  imports: [RouterLink],
  template: `
    <section class="sheet" style="padding: 2rem; max-width: 640px; margin: 2rem auto;">
      <div class="mono-label">Error 404 / Page not found</div>
      <h1 style="font-size: 2.2rem; margin-top: 0.4rem;">This sheet is missing.</h1>
      <p style="color: var(--ink-secondary);">
        The page you requested does not exist. Return to the Home desk or start a new analysis.
      </p>
      <div style="display: flex; flex-wrap: wrap; gap: 0.75rem; margin-top: 1.25rem;">
        <a routerLink="/" class="btn-primary">Back to Home</a>
        <a routerLink="/analyze" class="btn-secondary">Go to Analyze</a>
      </div>
    </section>
  `,
})
export class NotFoundComponent {}
