import { Routes } from '@angular/router';

import { AboutComponent } from './features/about/about.component';
import { UploadFormComponent } from './features/analyzer/upload-form/upload-form.component';
import { HomeComponent } from './features/home/home.component';

export const routes: Routes = [
  { path: '', component: HomeComponent, title: 'Resume Proof — Home' },
  { path: 'analyze', component: UploadFormComponent, title: 'Resume Proof — Analyzer' },
  { path: 'about', component: AboutComponent, title: 'Resume Proof — About' },
  { path: '**', redirectTo: '' },
];
