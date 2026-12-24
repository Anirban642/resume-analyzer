import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { ImproveComponent } from './improve.component';

describe('ImproveComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ImproveComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('shows empty state initially and rewrites bullets on click without inventing numbers', () => {
    const fixture = TestBed.createComponent(ImproveComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('No rewrites yet');

    component.loadExample();
    component.rewriteBullets();
    fixture.detectChanges();

    expect(component.results().length).toBe(2);
    expect(component.results()[0].after).toContain('Built and maintained backend APIs');
    expect(component.results()[0].after).not.toMatch(/\d+%/);
  });
});
