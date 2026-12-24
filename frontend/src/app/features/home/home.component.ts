import { Component, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

import { SAMPLE_ANALYSIS_REPORT } from '../../core/data/sample-report';
import { ResumeAnalysis } from '../../core/models/analysis.model';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './home.component.html',
  styleUrl: './home.component.scss',
})
export class HomeComponent {
  readonly sampleReport: ResumeAnalysis = SAMPLE_ANALYSIS_REPORT;
  readonly showSample = signal(false);

  openSample(): void {
    this.showSample.set(true);
  }

  closeSample(): void {
    this.showSample.set(false);
  }
}
