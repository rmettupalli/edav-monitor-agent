import { Component, Input } from '@angular/core';
import { MatCardModule } from '@angular/material/card';

@Component({
  selector: 'app-section-card',
  standalone: true,
  imports: [MatCardModule],
  template: `
    <mat-card class="section-card">
      <div class="header">
        <div>
          <div class="eyebrow">{{ eyebrow }}</div>
          <h2>{{ title }}</h2>
        </div>
        <ng-content select="[actions]" />
      </div>
      <div class="body">
        <ng-content />
      </div>
    </mat-card>
  `,
  styles: [
    `
      .section-card {
        border-radius: 0;
        border: 1px solid var(--line);
        background: var(--surface);
        overflow: hidden;
      }
      .header {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 16px;
        margin-bottom: 0;
        padding: 20px 24px 12px;
        border-bottom: 4px solid var(--primary);
      }
      .eyebrow {
        color: var(--primary);
        font-size: 0.82rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        font-weight: 700;
      }
      h2 {
        margin: 4px 0 0;
        font-family: 'Merriweather Web', Georgia, serif;
        font-size: 1.2rem;
        color: var(--primary-dark);
        line-height: 1.25;
      }

      .body {
        padding: 18px 24px 24px;
      }

      @media (max-width: 640px) {
        .header {
          padding: 18px 18px 10px;
        }

        .body {
          padding: 16px 18px 18px;
        }
      }
    `,
  ],
})
export class SectionCardComponent {
  @Input() eyebrow = 'Section';
  @Input({ required: true }) title = '';
}
