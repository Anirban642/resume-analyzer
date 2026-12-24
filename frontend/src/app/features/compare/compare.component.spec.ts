import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { CompareComponent } from './compare.component';

describe('CompareComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CompareComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('compares one resume against multiple job descriptions deterministically', () => {
    const fixture = TestBed.createComponent(CompareComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    component.runCompare();
    fixture.detectChanges();

    expect(component.rows().length).toBe(3);
    expect(component.rows()[0].score).toBe(100);
    expect(component.rows()[1].score).toBe(0);
  });
});
