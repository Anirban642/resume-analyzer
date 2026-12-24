import { TestBed } from '@angular/core/testing';

import { AnalyzingDeskComponent } from './analyzing-desk.component';

describe('AnalyzingDeskComponent', () => {
  it('renders stages, elapsed time, and cancel action', () => {
    const fixture = TestBed.createComponent(AnalyzingDeskComponent);
    fixture.componentRef.setInput('stages', [
      { id: 'reading_file', label: 'Reading file', status: 'done' },
      { id: 'extracting_skills', label: 'Extracting skills', status: 'active' },
    ]);
    fixture.componentRef.setInput('elapsedSeconds', 65);
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('01:05');
    expect(text).toContain('Reading file');
    expect(text).toContain('Extracting skills');
    expect(text).toContain('never a fake timer');
  });

  it('shows error box and retry button when errorMessage is set', () => {
    const fixture = TestBed.createComponent(AnalyzingDeskComponent);
    fixture.componentRef.setInput('stages', [
      { id: 'reading_file', label: 'Reading file', status: 'done' },
    ]);
    fixture.componentRef.setInput('errorMessage', 'Rate limit reached.');
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Rate limit reached.');
    expect(text).toContain('Retry');
  });
});
