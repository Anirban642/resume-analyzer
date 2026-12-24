import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { CoverLetterComponent } from './cover-letter.component';

describe('CoverLetterComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CoverLetterComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('generates a draft using stated and implied skills only', () => {
    const fixture = TestBed.createComponent(CoverLetterComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    expect(component.allowedSkills).toContain('TypeScript');
    expect(component.allowedSkills).toContain('HTML5');
    expect(component.allowedSkills).not.toContain('Kubernetes');

    component.companyName = 'Northstar';
    component.generateDraft();
    fixture.detectChanges();

    expect(component.draft()).toContain('Northstar');
    expect(component.draft()).not.toContain('Kubernetes');
  });
});
