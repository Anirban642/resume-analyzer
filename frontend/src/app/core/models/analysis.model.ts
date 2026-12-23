export type SuggestionPriority = 'high' | 'medium' | 'low';

export interface PrioritizedSuggestion {
  priority: SuggestionPriority;
  title: string;
  detail: string;
}

export interface ResumeAnalysis {
  summary: string;
  ats_score: number;
  ats_score_note: string;
  strengths: string[];
  gaps: string[];
  suggestions: PrioritizedSuggestion[];
  matched_skills: string[];
  missing_skills: string[];
}

export interface ApiErrorPayload {
  error: {
    code: string;
    message: string;
  };
}

export interface AnalysisSubmission {
  file: File | null;
  resumeText: string;
  jobDescription: string;
}
