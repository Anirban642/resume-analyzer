import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';

import { AnalysisSubmission, ResumeAnalysis } from '../../../core/models/analysis.model';
import { AnalysisApiService } from '../../../core/services/analysis-api.service';
import { ReportViewComponent } from '../report-view/report-view.component';
import { UploadFormComponent } from '../upload-form/upload-form.component';

@Component({
  selector: 'app-analyzer-page',
  standalone: true,
  imports: [UploadFormComponent, ReportViewComponent],
  templateUrl: './analyzer-page.component.html',
  styleUrl: './analyzer-page.component.scss',
})
export class AnalyzerPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly api = inject(AnalysisApiService);

  readonly status = signal<'idle' | 'loading' | 'success' | 'error'>('idle');
  readonly report = signal<ResumeAnalysis | null>(null);
  readonly errorMessage = signal<string | null>(null);

  onAnalyze(submission: AnalysisSubmission): void {
    this.status.set('loading');
    this.errorMessage.set(null);

    this.api
      .analyze(submission)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (result) => {
          this.report.set(result);
          this.status.set('success');
        },
        error: (err: Error) => {
          this.errorMessage.set(err.message);
          this.status.set('error');
        },
      });
  }

  onReset(): void {
    this.report.set(null);
    this.errorMessage.set(null);
    this.status.set('idle');
  }
}
