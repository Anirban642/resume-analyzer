import { Component, inject, input, output } from '@angular/core';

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

  downloadMarkdown(): void {
    this.markdownExport.download(this.report());
  }

  onNewReview(): void {
    this.resetRequested.emit();
  }
}
