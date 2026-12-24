import { Component, computed, inject, input, output, signal } from '@angular/core';

import {
  ClassifiedSkill,
  ResumeAnalysis,
  SkillStatus,
} from '../../../core/models/analysis.model';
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

  readonly statusFilter = signal<'all' | SkillStatus>('all');
  readonly selectedSkill = signal<ClassifiedSkill | null>(null);

  readonly allSkills = computed<ClassifiedSkill[]>(() => this.report().classified_skills ?? []);

  readonly filteredSkills = computed<ClassifiedSkill[]>(() => {
    const filter = this.statusFilter();
    const list = this.allSkills();
    if (filter === 'all') return list;
    return list.filter((s) => s.status === filter);
  });

  readonly statusCounts = computed(() => {
    const counts = { stated: 0, implied: 0, verify: 0, missing: 0 };
    for (const s of this.allSkills()) {
      if (s.status in counts) {
        counts[s.status]++;
      }
    }
    return counts;
  });

  readonly activeEvidence = computed<ClassifiedSkill | null>(() => {
    return this.selectedSkill() ?? this.filteredSkills()[0] ?? null;
  });

  readonly atsTone = computed<'good' | 'mid' | 'low'>(() => {
    const score = this.report().ats_score;
    if (score >= 75) return 'good';
    if (score >= 50) return 'mid';
    return 'low';
  });

  setFilter(filter: 'all' | SkillStatus): void {
    this.statusFilter.set(filter);
  }

  selectSkill(skill: ClassifiedSkill): void {
    this.selectedSkill.set(skill);
  }

  downloadMarkdown(): void {
    this.markdownExport.download(this.report());
  }

  onNewReview(): void {
    this.resetRequested.emit();
  }
}
