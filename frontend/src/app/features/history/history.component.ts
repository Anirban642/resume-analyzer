import { Component, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

export interface HistoryEntry {
  id: string;
  title: string;
  savedAt: string;
  mustHaveSummary: string;
}

const STORAGE_KEY = 'resume_analyzer_history_v1';
const OPT_IN_KEY = 'resume_analyzer_history_opt_in';

@Component({
  selector: 'app-history',
  standalone: true,
  imports: [RouterLink],
  template: `
    <div class="grid-12">
      <section class="col-8 sheet" style="padding: 1.5rem;">
        <div class="mono-label">History / Local Browser Only</div>
        <h1 style="font-size: 2rem; margin: 0.35rem 0 0.6rem;">Saved analyses</h1>
        <p style="color: var(--ink-secondary); max-width: 62ch;">
          Opt-in only. Nothing is sent to a server or tied to an account — saved reports live only
          in this browser and can be deleted at any time.
        </p>

        <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; margin-top: 1rem;">
          <label style="display: inline-flex; align-items: center; gap: 0.45rem; cursor: pointer;">
            <input
              type="checkbox"
              [checked]="optIn()"
              (change)="toggleOptIn()"
            />
            <span>Save future analyses in this browser</span>
          </label>
          <button
            type="button"
            class="btn-secondary"
            [disabled]="entries().length === 0"
            (click)="deleteAll()"
          >
            Delete all
          </button>
        </div>

        @if (entries().length > 0) {
          <div class="ruled-top" style="margin-top: 1.5rem;">
            @for (entry of entries(); track entry.id) {
              <div
                class="sheet"
                style="padding: 0.9rem 1.1rem; margin-bottom: 0.75rem; display: flex; justify-content: space-between; align-items: center; gap: 1rem;"
              >
                <div>
                  <strong>{{ entry.title }}</strong>
                  <div class="mono-label">{{ entry.savedAt }} · {{ entry.mustHaveSummary }}</div>
                </div>
                <button type="button" class="btn-secondary" (click)="deleteOne(entry.id)">
                  Delete
                </button>
              </div>
            }
          </div>
        } @else {
          <div class="tray" style="margin-top: 1.5rem;">
            <div class="mono-label">Empty state</div>
            <p style="margin: 0.35rem 0 0; font-size: 0.9rem; color: var(--ink-secondary);">
              No saved analyses in this browser yet.
              @if (!optIn()) {
                Turn on opt-in above if you want to keep future reports locally.
              }
            </p>
            <div style="margin-top: 0.75rem;">
              <a routerLink="/analyze" class="btn-primary">Analyze a resume</a>
            </div>
          </div>
        }
      </section>

      <aside class="col-4 tray" style="align-self: start;">
        <div class="mono-label">Privacy Guarantee</div>
        <p style="font-size: 0.88rem; color: var(--ink-secondary); margin: 0.5rem 0 0;">
          History uses browser <code>localStorage</code> under your control. Clearing site data or
          clicking <strong>Delete all</strong> removes every entry immediately.
        </p>
      </aside>
    </div>
  `,
})
export class HistoryComponent {
  readonly optIn = signal(this.readOptIn());
  readonly entries = signal<HistoryEntry[]>(this.readEntries());

  toggleOptIn(): void {
    const next = !this.optIn();
    this.optIn.set(next);
    try {
      localStorage.setItem(OPT_IN_KEY, String(next));
    } catch {
      // ignore storage errors
    }
  }

  deleteOne(id: string): void {
    const next = this.entries().filter((e) => e.id !== id);
    this.entries.set(next);
    this.writeEntries(next);
  }

  deleteAll(): void {
    this.entries.set([]);
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore storage errors
    }
  }

  private readOptIn(): boolean {
    try {
      return localStorage.getItem(OPT_IN_KEY) === 'true';
    } catch {
      return false;
    }
  }

  private readEntries(): HistoryEntry[] {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? (JSON.parse(raw) as HistoryEntry[]) : [];
    } catch {
      return [];
    }
  }

  private writeEntries(list: HistoryEntry[]): void {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
    } catch {
      // ignore storage errors
    }
  }
}
