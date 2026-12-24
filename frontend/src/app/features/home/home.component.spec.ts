import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { HomeComponent } from './home.component';

describe('HomeComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [HomeComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('should render the editorial headline and sample preview', () => {
    const fixture = TestBed.createComponent(HomeComponent);
    fixture.detectChanges();
    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.querySelector('h1')?.textContent).toContain('proofreader');
    expect(compiled.textContent).toContain('Maya Lin');
  });

  it('should open and close the precomputed sample report without calling the API', () => {
    const fixture = TestBed.createComponent(HomeComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    expect(component.showSample()).toBe(false);
    component.openSample();
    fixture.detectChanges();
    expect(component.showSample()).toBe(true);
    expect((fixture.nativeElement as HTMLElement).textContent).toContain(
      'Precomputed Demo — No LLM Call',
    );

    component.closeSample();
    fixture.detectChanges();
    expect(component.showSample()).toBe(false);
  });
});
