import { TestBed } from '@angular/core/testing';

import { UploadFormComponent } from './upload-form.component';

describe('UploadFormComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [UploadFormComponent],
    }).compileComponents();
  });

  it('shows validation error when submitting without a PDF', () => {
    const fixture = TestBed.createComponent(UploadFormComponent);
    const component = fixture.componentInstance;
    component.onSubmit();
    expect(component.validationError()).toContain('Please select a PDF resume');
  });

  it('emits pasted resume text when valid', () => {
    const fixture = TestBed.createComponent(UploadFormComponent);
    const component = fixture.componentInstance;
    const emitted: unknown[] = [];
    component.submitted.subscribe((value) => emitted.push(value));

    component.setMode('paste');
    component.resumeText.set('Anirban Das - Software Engineer');
    component.jobDescription.set('Python and Angular');
    component.onSubmit();

    expect(component.validationError()).toBeNull();
    expect(emitted.length).toBe(1);
  });
});
