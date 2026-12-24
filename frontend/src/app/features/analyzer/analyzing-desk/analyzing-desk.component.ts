import { Component, input, output } from '@angular/core';

export type ProgressStageId =
  | 'reading_file'
  | 'extracting_skills'
  | 'reading_job'
  | 'matching'
  | 'writing_report';

export interface ProgressStageState {
  id: ProgressStageId;
  label: string;
  status: 'pending' | 'active' | 'done';
  message?: string;
}

@Component({
  selector: 'app-analyzing-desk',
  standalone: true,
  templateUrl: './analyzing-desk.component.html',
  styleUrl: './analyzing-desk.component.scss',
})
export class AnalyzingDeskComponent {
  readonly stages = input.required<ProgressStageState[]>();
  readonly elapsedSeconds = input<number>(0);
  readonly errorMessage = input<string | null>(null);
  readonly tipText = input<string>(
    'Implied means the skill is strongly suggested by another tool you listed — e.g. React implies HTML5 and CSS3.',
  );

  readonly cancelRequested = output<void>();
  readonly retryRequested = output<void>();

  get formattedElapsed(): string {
    const total = Math.max(0, Math.floor(this.elapsedSeconds()));
    const mins = String(Math.floor(total / 60)).padStart(2, '0');
    const secs = String(total % 60).padStart(2, '0');
    return `${mins}:${secs}`;
  }
}
