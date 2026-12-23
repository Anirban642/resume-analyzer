import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, catchError, throwError } from 'rxjs';

import { environment } from '../../../environments/environment';
import {
  AnalysisSubmission,
  ApiErrorPayload,
  ResumeAnalysis,
} from '../models/analysis.model';

@Injectable({ providedIn: 'root' })
export class AnalysisApiService {
  private readonly http = inject(HttpClient);
  private readonly analyzeUrl = `${environment.apiBaseUrl}/api/analyze`;

  analyze(submission: AnalysisSubmission): Observable<ResumeAnalysis> {
    const formData = new FormData();

    if (submission.file) {
      formData.append('file', submission.file, submission.file.name);
    } else {
      formData.append('resume_text', submission.resumeText);
    }

    const jd = submission.jobDescription.trim();
    if (jd) {
      formData.append('job_description', jd);
    }

    return this.http.post<ResumeAnalysis>(this.analyzeUrl, formData).pipe(
      catchError((err: HttpErrorResponse) => {
        const payload = err.error as Partial<ApiErrorPayload> | null;
        const message =
          payload?.error?.message ??
          'Unable to reach the analysis server. Please try again.';
        return throwError(() => new Error(message));
      }),
    );
  }
}
