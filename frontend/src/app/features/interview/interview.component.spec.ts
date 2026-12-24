import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { InterviewComponent } from './interview.component';

describe('InterviewComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [InterviewComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('generates targeted questions only when the user clicks', () => {
    const fixture = TestBed.createComponent(InterviewComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    expect(component.questions().length).toBe(0);
    component.generateQuestions();
    fixture.detectChanges();

    expect(component.questions().length).toBeGreaterThan(0);
  });
});
