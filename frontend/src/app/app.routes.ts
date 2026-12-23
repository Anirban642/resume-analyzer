import { Routes } from '@angular/router';

import { AboutComponent } from './features/about/about.component';
import { AnalyzerPageComponent } from './features/analyzer/analyzer-page/analyzer-page.component';
import { HomeComponent } from './features/home/home.component';

export const routes: Routes = [
  { path: '', component: HomeComponent, title: 'Resume Proof — Home' },
  { path: 'analyze', component: AnalyzerPageComponent, title: 'Resume Proof — Analyzer' },
  { path: 'about', component: AboutComponent, title: 'Resume Proof — About' },
  { path: '**', redirectTo: '' },
];
