import { provideHttpClient } from '@angular/common/http';
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { ResumeAnalysis } from '../models/analysis.model';
import { AnalysisApiService } from './analysis-api.service';

const SAMPLE_REPORT: ResumeAnalysis = {
  summary: 'Strong backend foundation.',
  ats_score: 82,
  ats_score_note: 'Clear headings and relevant backend keywords.',
  strengths: ['FastAPI experience'],
  gaps: ['Missing metrics'],
  suggestions: [{ priority: 'high', title: 'Add numbers', detail: 'Include latency stats.' }],
  matched_skills: ['Python'],
  missing_skills: ['Docker'],
};

describe('AnalysisApiService', () => {
  let service: AnalysisApiService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(AnalysisApiService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('posts pasted resume text as FormData and returns report', () => {
    let result: ResumeAnalysis | undefined;
    service
      .analyze({ file: null, resumeText: 'My resume', jobDescription: 'Python' })
      .subscribe((res) => (result = res));

    const req = httpMock.expectOne((r) => r.url.endsWith('/api/analyze'));
    expect(req.request.method).toBe('POST');
    expect(req.request.body instanceof FormData).toBe(true);
    req.flush(SAMPLE_REPORT);

    expect(result).toEqual(SAMPLE_REPORT);
  });

  it('maps backend error payload to Error message', () => {
    let errorMessage = '';
    service
      .analyze({ file: null, resumeText: 'My resume', jobDescription: '' })
      .subscribe({
        error: (err: Error) => (errorMessage = err.message),
      });

    const req = httpMock.expectOne((r) => r.url.endsWith('/api/analyze'));
    req.flush(
      { error: { code: 'ollama_unavailable', message: 'Ollama is not running.' } },
      { status: 503, statusText: 'Service Unavailable' },
    );

    expect(errorMessage).toBe('Ollama is not running.');
  });
});
