import { TestBed } from '@angular/core/testing';

import { ResumeAnalysis } from '../models/analysis.model';
import { MarkdownExportService } from './markdown-export.service';

describe('MarkdownExportService', () => {
  it('formats must-have score, experience check, contradictions, and grouped requirements', () => {
    const service = TestBed.inject(MarkdownExportService);
    const report: ResumeAnalysis = {
      summary: 'Concise summary.',
      ats_score: 79,
      ats_score_note: 'Good baseline alignment.',
      must_have_met: 2,
      must_have_total: 3,
      verify_count: 1,
      experience_check: {
        required_years: 3,
        candidate_years: 0.5,
        status: 'not met',
        note: 'JD asks for 3+ years; resume shows under 3 years.',
      },
      contradictions: [
        {
          topic: 'Experience level conflict',
          detail: 'Entry level mentioned alongside 3+ years.',
        },
      ],
      strengths: ['Clean layout'],
      gaps: ['No metrics'],
      suggestions: [
        { priority: 'high', title: 'Add numbers', detail: 'Include user counts.' },
      ],
      matched_skills: ['TypeScript'],
      missing_skills: ['Java'],
      classified_skills: [
        { name: 'TypeScript', status: 'stated', note: '', tier: 'must' },
        { name: 'HTML5', status: 'implied', note: '', tier: 'must' },
        { name: 'Responsive design', status: 'verify', note: '', tier: 'must' },
        { name: 'Java', status: 'missing', note: '', tier: 'must' },
        { name: 'Kubernetes', status: 'missing', note: '', tier: 'good' },
      ],
    };

    const md = service.toMarkdown(report);
    expect(md).toContain('**Score:** 2 of 3 must-have requirements met');
    expect(md).toContain('**To verify:** 1');
    expect(md).toContain('## Experience Check');
    expect(md).toContain('## Job Description Contradictions');
    expect(md).toContain('### Must-Have');
    expect(md).toContain('### Good-to-Have');
    expect(md).toContain('- **[HIGH] Add numbers:** Include user counts.');
  });
});
