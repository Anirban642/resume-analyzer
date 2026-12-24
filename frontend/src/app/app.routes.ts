import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./features/home/home.component').then((m) => m.HomeComponent),
    title: 'Resume Proof — Home',
  },
  {
    path: 'analyze',
    loadComponent: () =>
      import('./features/analyzer/analyzer-page/analyzer-page.component').then(
        (m) => m.AnalyzerPageComponent,
      ),
    title: 'Resume Proof — Analyzer',
  },
  {
    path: 'improve',
    loadComponent: () =>
      import('./features/improve/improve.component').then((m) => m.ImproveComponent),
    title: 'Resume Proof — Improve Bullets',
  },
  {
    path: 'cover-letter',
    loadComponent: () =>
      import('./features/cover-letter/cover-letter.component').then(
        (m) => m.CoverLetterComponent,
      ),
    title: 'Resume Proof — Cover Letter',
  },
  {
    path: 'interview',
    loadComponent: () =>
      import('./features/interview/interview.component').then((m) => m.InterviewComponent),
    title: 'Resume Proof — Interview Prep',
  },
  {
    path: 'roadmap',
    loadComponent: () =>
      import('./features/roadmap/roadmap.component').then((m) => m.RoadmapComponent),
    title: 'Resume Proof — Study Roadmap',
  },
  {
    path: 'compare',
    loadComponent: () =>
      import('./features/compare/compare.component').then((m) => m.CompareComponent),
    title: 'Resume Proof — Compare Jobs',
  },
  {
    path: 'history',
    loadComponent: () =>
      import('./features/history/history.component').then((m) => m.HistoryComponent),
    title: 'Resume Proof — History',
  },
  {
    path: 'how-it-works',
    loadComponent: () =>
      import('./features/about/about.component').then((m) => m.AboutComponent),
    title: 'Resume Proof — How It Works & Privacy',
  },
  { path: 'about', redirectTo: 'how-it-works', pathMatch: 'full' },
  {
    path: '**',
    loadComponent: () =>
      import('./features/not-found/not-found.component').then(
        (m) => m.NotFoundComponent,
      ),
    title: 'Resume Proof — Page Not Found',
  },
];
