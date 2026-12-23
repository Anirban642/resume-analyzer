import { Component, computed, inject, input, output } from '@angular/core';

import { ResumeAnalysis } from '../../../core/models/analysis.model';
import { MarkdownExportService } from '../../../core/services/markdown-export.service';

@Component({
  selector: 'app-report-view',
  standalone: true,
  templateUrl: './report-view.component.html',
  styleUrl: './report-view.component.scss',
})
export class ReportViewComponent {
  private readonly markdownExport = inject(MarkdownExportService);

  readonly report = input.required<ResumeAnalysis>();
  readonly resetRequested = output<void>();

  readonly atsTone = computed<'good' | 'mid' | 'low'>(() => {
    const score = this.report().ats_score;
    if (score >= 75) return 'good';
    if (score >= 50) return 'mid';
    return 'low';
  });

  readonly atsLabel = computed(() => {
    const tone = this.atsTone();
    if (tone === 'good') return 'Strong Match';
    if (tone === 'mid') return 'Solid Baseline';
    return 'Needs Polish';
  });

  downloadMarkdown(): void {
    this.markdownExport.download(this.report());
  }

  onNewReview(): void {
    this.resetRequested.emit();
  }
}
