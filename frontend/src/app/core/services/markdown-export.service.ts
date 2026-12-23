import { Injectable } from '@angular/core';

import { ClassifiedSkill, ResumeAnalysis, SkillStatus } from '../models/analysis.model';

const STATUS_LABELS: Record<SkillStatus, string> = {
  stated: 'Stated',
  implied: 'Implied',
  verify: 'Verify',
  missing: 'Missing',
};

@Injectable({ providedIn: 'root' })
export class MarkdownExportService {
  toMarkdown(report: ResumeAnalysis): string {
    const lines: string[] = [];

    lines.push('# Resume Review Report');
    lines.push('');

    const total = report.must_have_total ?? 0;
    const met = report.must_have_met ?? 0;
    const verifyCount = report.verify_count ?? 0;
    const metHeadline =
      total > 0 ? `${met} of ${total} must-have requirements met` : report.ats_score_note;
    lines.push(`**Score:** ${metHeadline}`);
    if (verifyCount > 0) {
      lines.push(`**To verify:** ${verifyCount}`);
    }
    lines.push('');

    lines.push('## Summary');
    lines.push(report.summary);
    lines.push('');

    if (report.experience_check) {
      lines.push('## Experience Check');
      lines.push(`- **Status:** ${report.experience_check.status}`);
      if (report.experience_check.note) {
        lines.push(`- **Note:** ${report.experience_check.note}`);
      }
      lines.push('');
    }

    const contradictions = report.contradictions ?? [];
    if (contradictions.length > 0) {
      lines.push('## Job Description Contradictions');
      for (const c of contradictions) {
        lines.push(`- **${c.topic}:** ${c.detail}`);
      }
      lines.push('');
    }

    const classified = report.classified_skills ?? [];
    const mustSkills = classified.filter((s) => (s.tier ?? 'must') === 'must');
    const goodSkills = classified.filter((s) => s.tier === 'good');

    if (mustSkills.length > 0 || goodSkills.length > 0) {
      lines.push('## Requirements Matrix');
      lines.push('');
      if (mustSkills.length > 0) {
        lines.push('### Must-Have');
        lines.push(...this.formatGroupedSkills(mustSkills));
        lines.push('');
      }
      if (goodSkills.length > 0) {
        lines.push('### Good-to-Have');
        lines.push(...this.formatGroupedSkills(goodSkills));
        lines.push('');
      }
    }

    if (report.strengths.length > 0) {
      lines.push('## Strengths');
      for (const s of report.strengths) lines.push(`- ${s}`);
      lines.push('');
    }

    if (report.gaps.length > 0) {
      lines.push('## Gaps');
      for (const g of report.gaps) lines.push(`- ${g}`);
      lines.push('');
    }

    if (report.suggestions.length > 0) {
      lines.push('## Prioritized Suggestions');
      for (const s of report.suggestions) {
        lines.push(`- **[${s.priority.toUpperCase()}] ${s.title}:** ${s.detail}`);
      }
      lines.push('');
    }

    return lines.join('\n').trim() + '\n';
  }

  private formatGroupedSkills(skills: ClassifiedSkill[]): string[] {
    const order: SkillStatus[] = ['stated', 'implied', 'verify', 'missing'];
    const out: string[] = [];
    for (const status of order) {
      const group = skills.filter((s) => s.status === status);
      if (group.length > 0) {
        out.push(`- **${STATUS_LABELS[status]}:** ${group.map((g) => g.name).join(', ')}`);
      }
    }
    return out;
  }

  download(report: ResumeAnalysis, filename = 'resume-review.md'): void {
    const blob = new Blob([this.toMarkdown(report)], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  }
}
