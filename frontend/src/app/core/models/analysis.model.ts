export type PriorityLevel = 'high' | 'medium' | 'low';

export type SkillStatus = 'stated' | 'implied' | 'verify' | 'missing';

export interface ClassifiedSkill {
  name: string;
  status: SkillStatus;
  note: string;
}

export interface PrioritizedSuggestion {
  priority: PriorityLevel;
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
  classified_skills?: ClassifiedSkill[];
}

export interface AnalysisSubmission {
  file: File | null;
  resumeText: string;
  jobDescription: string;
}

export interface ApiErrorPayload {
  error: {
    message: string;
  };
}
