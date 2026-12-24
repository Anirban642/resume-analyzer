import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { RoadmapComponent } from './roadmap.component';

describe('RoadmapComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [RoadmapComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('orders must-have skills before good-to-have skills', () => {
    const fixture = TestBed.createComponent(RoadmapComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    component.buildRoadmap();
    fixture.detectChanges();

    expect(component.steps().length).toBeGreaterThan(0);
    expect(component.steps()[0].priority).toBe('must');
  });
});
