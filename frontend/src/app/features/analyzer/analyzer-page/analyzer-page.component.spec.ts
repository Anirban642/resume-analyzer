import { TestBed } from '@angular/core/testing';
import { of, throwError } from 'rxjs';

import { ResumeAnalysis } from '../../../core/models/analysis.model';
import { AnalysisApiService } from '../../../core/services/analysis-api.service';
import { AnalyzerPageComponent } from './analyzer-page.component';

const MOCK_REPORT: ResumeAnalysis = {
  summary: 'Strong profile.',
  ats_score: 88,
  ats_score_note: 'Well formatted.',
  strengths: ['Good structure'],
  gaps: [],
  suggestions: [],
  matched_skills: ['Python'],
  missing_skills: [],
};

describe('AnalyzerPageComponent', () => {
  it('transitions to success and shows report', async () => {
    const apiMock = { analyze: () => of(MOCK_REPORT) };
    await TestBed.configureTestingModule({
      imports: [AnalyzerPageComponent],
      providers: [{ provide: AnalysisApiService, useValue: apiMock }],
    }).compileComponents();

    const fixture = TestBed.createComponent(AnalyzerPageComponent);
    const component = fixture.componentInstance;
    component.onAnalyze({ file: null, resumeText: 'Text', jobDescription: '' });
    fixture.detectChanges();

    expect(component.status()).toBe('success');
    expect((fixture.nativeElement as HTMLElement).textContent).toContain('88');
  });

  it('transitions to error on API failure', async () => {
    const apiMock = {
      analyze: () => throwError(() => new Error('Backend unavailable')),
    };
    await TestBed.configureTestingModule({
      imports: [AnalyzerPageComponent],
      providers: [{ provide: AnalysisApiService, useValue: apiMock }],
    }).compileComponents();

    const fixture = TestBed.createComponent(AnalyzerPageComponent);
    const component = fixture.componentInstance;
    component.onAnalyze({ file: null, resumeText: 'Text', jobDescription: '' });
    fixture.detectChanges();

    expect(component.status()).toBe('error');
    expect((fixture.nativeElement as HTMLElement).textContent).toContain('Backend unavailable');
  });
});
