import { TestBed } from '@angular/core/testing';

import { ResumeAnalysis } from '../models/analysis.model';
import { MarkdownExportService } from './markdown-export.service';

describe('MarkdownExportService', () => {
  it('formats ATS score, sections, and numbered suggestions', () => {
    const service = TestBed.inject(MarkdownExportService);
    const report: ResumeAnalysis = {
      summary: 'Concise summary.',
      ats_score: 79,
      ats_score_note: 'Good baseline alignment.',
      strengths: ['Clean layout'],
      gaps: ['No metrics'],
      suggestions: [
        { priority: 'high', title: 'Add numbers', detail: 'Include user counts.' },
      ],
      matched_skills: ['Python'],
      missing_skills: ['Kubernetes'],
    };

    const md = service.toMarkdown(report);
    expect(md).toContain('**Estimated ATS Readiness Score:** 79/100');
    expect(md).toContain('1. **[HIGH] Add numbers** — Include user counts.');
    expect(md).toContain('### Matched Skills');
    expect(md).toContain('### Missing Skills');
  });
});
