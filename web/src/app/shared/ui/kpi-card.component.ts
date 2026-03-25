import { Component, Input } from '@angular/core';
import { MatCardModule } from '@angular/material/card';

@Component({
  selector: 'app-kpi-card',
  standalone: true,
  imports: [MatCardModule],
  template: `
    <mat-card class="kpi-card">
      <div class="kpi-content">
        <div class="label">{{ label }}</div>
        <div class="value" [class.compact]="compact">{{ value }}</div>
        <div class="detail">{{ detail }}</div>
      </div>
    </mat-card>
  `,
  styles: [
    `
      .kpi-card {
        min-height: 132px;
        border-radius: 0;
        background: linear-gradient(to right, var(--primary), var(--primary-light));
        border: 1px solid var(--line);
        box-shadow: var(--shadow);
      }

      .kpi-content {
        padding: 18px 20px 20px;
      }

      .label {
        color: rgba(255, 255, 255, 0.82);
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
        line-height: 1.2;
      }
      .value {
        margin-top: 12px;
        font-size: 2.1rem;
        font-weight: 800;
        color: #fff;
        line-height: 1;
      }
      .value.compact {
        font-size: 1.55rem;
        white-space: nowrap;
        letter-spacing: -0.01em;
      }
      .detail {
        margin-top: 10px;
        color: rgba(255, 255, 255, 0.88);
        font-size: 0.86rem;
        line-height: 1.35;
      }
    `,
  ],
})
export class KpiCardComponent {
  @Input({ required: true }) label = '';
  @Input({ required: true }) value: string | number = '';
  @Input() detail = '';
  @Input() compact = false;
}
