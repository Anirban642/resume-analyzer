export type SkillStatus = 'stated' | 'implied' | 'verify' | 'missing';
export type RequirementTier = 'must' | 'good';
export type ExperienceStatus = 'met' | 'not met' | 'unclear';

export interface ClassifiedSkill {
  name: string;
  status: SkillStatus;
  note: string;
  tier?: RequirementTier;
  alternatives?: string[];
}

export interface ExperienceCheck {
  required_years: number | null;
  candidate_years: number | null;
  status: ExperienceStatus;
  note: string;
}

export interface Contradiction {
  topic: string;
  detail: string;
}

export interface PrioritizedSuggestion {
  priority: 'high' | 'medium' | 'low';
  title: string;
  detail: string;
}

export interface ResumeAnalysis {
  summary: string;
  ats_score: number;
  ats_score_note: string;
  must_have_met?: number;
  must_have_total?: number;
  verify_count?: number;
  experience_check?: ExperienceCheck | null;
  contradictions?: Contradiction[];
  strengths: string[];
  gaps: string[];
  suggestions: PrioritizedSuggestion[];
  matched_skills: string[];
  missing_skills: string[];
  classified_skills?: ClassifiedSkill[];
}

export interface AnalysisSubmission {
  file?: File | null;
  resumeText: string;
  jobDescription: string;
}

export interface ApiErrorPayload {
  error: {
    code: string;
    message: string;
  };
}
