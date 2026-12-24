import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { HistoryComponent } from './history.component';

describe('HistoryComponent', () => {
  beforeEach(async () => {
    localStorage.clear();
    await TestBed.configureTestingModule({
      imports: [HistoryComponent],
      providers: [provideRouter([])],
    }).compileComponents();
  });

  it('supports opt-in toggle, delete one, and delete all', () => {
    localStorage.setItem(
      'resume_analyzer_history_v1',
      JSON.stringify([
        { id: '1', title: 'Job A', savedAt: '2026-01-01', mustHaveSummary: '8/10' },
        { id: '2', title: 'Job B', savedAt: '2026-01-02', mustHaveSummary: '6/10' },
      ]),
    );

    const fixture = TestBed.createComponent(HistoryComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    expect(component.entries().length).toBe(2);
    component.deleteOne('1');
    expect(component.entries().length).toBe(1);

    component.deleteAll();
    expect(component.entries().length).toBe(0);

    component.toggleOptIn();
    expect(component.optIn()).toBe(true);
  });
});
