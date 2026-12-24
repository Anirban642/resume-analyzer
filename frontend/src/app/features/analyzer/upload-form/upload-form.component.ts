import { Component, output, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { AnalysisSubmission } from '../../../core/models/analysis.model';

export const MAX_PDF_BYTES = 5 * 1024 * 1024;
export const MAX_RESUME_CHARS = 30_000;
export const MAX_JD_CHARS = 15_000;

@Component({
  selector: 'app-upload-form',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './upload-form.component.html',
  styleUrl: './upload-form.component.scss',
})
export class UploadFormComponent {
  readonly submitted = output<AnalysisSubmission>();

  readonly inputMode = signal<'pdf' | 'paste'>('pdf');
  readonly selectedFile = signal<File | null>(null);
  readonly resumeText = signal('');
  readonly jobDescription = signal('');
  readonly validationError = signal<string | null>(null);
  readonly isDragging = signal(false);

  readonly maxResumeChars = MAX_RESUME_CHARS;
  readonly maxJdChars = MAX_JD_CHARS;

  setMode(mode: 'pdf' | 'paste'): void {
    this.inputMode.set(mode);
    this.validationError.set(null);
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0] ?? null;
    this.handleFile(file);
  }

  onDragOver(event: DragEvent): void {
    event.preventDefault();
    this.isDragging.set(true);
  }

  onDragLeave(): void {
    this.isDragging.set(false);
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    this.isDragging.set(false);
    const file = event.dataTransfer?.files?.[0] ?? null;
    this.handleFile(file);
  }

  clearFile(): void {
    this.selectedFile.set(null);
    this.validationError.set(null);
  }

  onSubmit(): void {
    this.validationError.set(null);

    if (this.inputMode() === 'pdf') {
      const file = this.selectedFile();
      if (!file) {
        this.validationError.set('Please select a PDF resume or switch to Paste Text.');
        return;
      }
    } else {
      const text = this.resumeText().trim();
      if (!text) {
        this.validationError.set('Please paste your resume text before running the review.');
        return;
      }
      if (text.length > MAX_RESUME_CHARS) {
        this.validationError.set(
          `Resume text exceeds the ${MAX_RESUME_CHARS.toLocaleString()}-character limit.`,
        );
        return;
      }
    }

    if (this.jobDescription().trim().length > MAX_JD_CHARS) {
      this.validationError.set(
        `Job description exceeds the ${MAX_JD_CHARS.toLocaleString()}-character limit.`,
      );
      return;
    }

    this.submitted.emit({
      file: this.inputMode() === 'pdf' ? this.selectedFile() : null,
      resumeText: this.inputMode() === 'paste' ? this.resumeText() : '',
      jobDescription: this.jobDescription(),
    });
  }

  private handleFile(file: File | null): void {
    if (!file) {
      return;
    }
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      this.selectedFile.set(null);
      this.validationError.set('Only PDF files are supported. Please upload a .pdf file.');
      return;
    }
    if (file.size === 0) {
      this.selectedFile.set(null);
      this.validationError.set('The selected PDF file is empty.');
      return;
    }
    if (file.size > MAX_PDF_BYTES) {
      this.selectedFile.set(null);
      this.validationError.set('The selected PDF exceeds the 5 MB size limit.');
      return;
    }
    this.selectedFile.set(file);
    this.validationError.set(null);
  }
}
