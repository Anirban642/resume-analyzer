import { Injectable } from '@angular/core';

import { ResumeAnalysis } from '../models/analysis.model';

@Injectable({ providedIn: 'root' })
export class MarkdownExportService {
  toMarkdown(report: ResumeAnalysis): string {
    const lines: string[] = [
      '# Resume Proof — Editorial Review',
      '',
      `**Estimated ATS Readiness Score:** ${report.ats_score}/100`,
      `> ${report.ats_score_note}`,
      '',
      '## Summary',
      report.summary,
      '',
      '## Strengths',
      ...this.formatList(report.strengths, 'No specific strengths noted.'),
      '',
      '## Gaps',
      ...this.formatList(report.gaps, 'No major gaps flagged.'),
      '',
      '## Prioritized Suggestions',
    ];

    if (report.suggestions.length === 0) {
      lines.push('- No suggestions provided.');
    } else {
      report.suggestions.forEach((item, index) => {
        lines.push(
          `${index + 1}. **[${item.priority.toUpperCase()}] ${item.title}** — ${item.detail}`,
        );
      });
    }

    if (report.matched_skills.length > 0 || report.missing_skills.length > 0) {
      lines.push(
        '',
        '## Job Description Skill Alignment',
        '### Matched Skills',
        ...this.formatList(report.matched_skills, 'None identified.'),
        '',
        '### Missing Skills',
        ...this.formatList(report.missing_skills, 'None identified.'),
      );
    }

    return lines.join('\n') + '\n';
  }

  download(report: ResumeAnalysis, filename = 'resume-review.md'): void {
    const markdown = this.toMarkdown(report);
    const blob = new Blob([markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  }

  private formatList(items: string[], fallback: string): string[] {
    if (items.length === 0) {
      return [`- ${fallback}`];
    }
    return items.map((item) => `- ${item}`);
  }
}
