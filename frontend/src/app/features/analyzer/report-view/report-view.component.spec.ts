import { TestBed } from '@angular/core/testing';

import { ResumeAnalysis } from '../../../core/models/analysis.model';
import { ReportViewComponent } from './report-view.component';

const MOCK_REPORT: ResumeAnalysis = {
  summary: 'Solid engineering profile.',
  ats_score: 85,
  ats_score_note: 'Well-structured with core keywords.',
  strengths: ['Clear project ownership'],
  gaps: ['Missing quantified outcomes'],
  suggestions: [{ priority: 'high', title: 'Add metrics', detail: 'Include latency numbers.' }],
  matched_skills: ['Python', 'Angular'],
  missing_skills: ['Docker'],
};

describe('ReportViewComponent', () => {
  it('renders ATS score, summary, strengths, gaps, and margin notes', async () => {
    await TestBed.configureTestingModule({
      imports: [ReportViewComponent],
    }).compileComponents();

    const fixture = TestBed.createComponent(ReportViewComponent);
    fixture.componentRef.setInput('report', MOCK_REPORT);
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('85');
    expect(text).toContain('Solid engineering profile.');
    expect(text).toContain('Clear project ownership');
    expect(text).toContain('Missing quantified outcomes');
    expect(text).toContain('Add metrics');
  });
});
