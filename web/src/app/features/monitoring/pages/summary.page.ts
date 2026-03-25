import { DatePipe, DecimalPipe, NgFor, NgIf } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';

import { InventoryResourceTypeCount, InventorySummary } from '@app/core/models/monitoring.models';
import { MonitoringSummaryService } from '@app/core/services/monitoring-summary.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';

@Component({
  selector: 'app-summary-page',
  standalone: true,
  imports: [DatePipe, DecimalPipe, NgFor, NgIf, SectionCardComponent],
  template: `
    <div class="page" *ngIf="summary() as data">
      <div class="hero">
        <div>
          <div class="eyebrow">Inventory summary</div>
          <h1>Azure resource inventory by scope</h1>
          <div class="hero-copy">
            Current monitored scope: {{ data.totalSubscriptions }} subscriptions, {{ data.totalResourceGroups }} resource groups.
          </div>
        </div>
        <div class="hero-meta">
          <div class="meta-label">Last refreshed</div>
          <div class="meta-value">{{ data.generatedAt | date: 'MMM d, y, h:mm a' }}</div>
        </div>
      </div>

      <app-section-card eyebrow="Inventory" title="Count of all resources in scope">
        <div class="error-banner" *ngIf="data.errorMessage">{{ data.errorMessage }}</div>
        <div class="total-count">{{ data.totalResources | number }}</div>
      </app-section-card>

      <app-section-card eyebrow="Subscriptions" title="Resource count per subscription">
        <div class="subscription-grid">
          <div class="stat-card" *ngFor="let item of data.subscriptions">
            <div class="stat-label">{{ item.subscriptionName }}</div>
            <div class="stat-value">{{ item.totalResources | number }}</div>
          </div>
        </div>
      </app-section-card>

      <app-section-card eyebrow="Resource types" title="Top 10 resource counts">
        <div class="type-grid">
          <div class="stat-card" *ngFor="let item of topResourceTypes(data.resourceTypes)">
            <div class="stat-label">{{ item.label }}</div>
            <div class="stat-value">{{ item.totalResources | number }}</div>
          </div>
        </div>
      </app-section-card>
    </div>
  `,
  styles: [
    `
      .page { display: grid; gap: 24px; max-width: 1180px; }
      .hero {
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto;
        gap: 24px;
        padding: 28px;
        border: 1px solid var(--line);
        background: linear-gradient(180deg, #fff, #f7f9fa);
        align-items: end;
      }
      .eyebrow {
        color: var(--primary);
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
      }
      h1 {
        margin: 6px 0 8px;
        font-family: 'Merriweather Web', Georgia, serif;
        font-size: clamp(1.8rem, 2.5vw, 2.5rem);
        color: var(--primary-dark);
        line-height: 1.1;
      }
      .hero-copy, .meta-label { color: var(--muted); }
      .hero-meta {
        min-width: 220px;
        padding: 16px 18px;
        border: 1px solid var(--line);
        background: #fff;
      }
      .meta-label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
      }
      .meta-value {
        margin-top: 8px;
        color: var(--primary-dark);
        font-weight: 700;
        font-size: 1.05rem;
      }
      .total-count {
        font-size: clamp(2.5rem, 5vw, 4rem);
        line-height: 1;
        font-weight: 700;
        color: var(--primary-dark);
      }
      .error-banner {
        margin-bottom: 16px;
        padding: 12px 14px;
        border: 1px solid #f0d6a8;
        background: #fff7e8;
        color: #5c3b00;
        line-height: 1.45;
      }
      .subscription-grid,
      .type-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 14px;
      }
      .stat-card {
        min-height: 108px;
        padding: 18px;
        border: 1px solid var(--line);
        background: linear-gradient(to right, var(--primary), var(--primary-light));
        box-shadow: var(--shadow);
      }
      .stat-label {
        color: rgba(255, 255, 255, 0.82);
        font-size: 0.95rem;
        line-height: 1.35;
        min-height: 2.6em;
      }
      .stat-value {
        margin-top: 12px;
        color: #fff;
        font-size: 2rem;
        line-height: 1;
        font-weight: 700;
      }
      @media (max-width: 860px) {
        .hero {
          grid-template-columns: 1fr;
          align-items: start;
        }
      }
    `,
  ],
})
export class SummaryPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly summaryService = inject(MonitoringSummaryService);

  protected readonly summary = signal<InventorySummary | null>(null);

  constructor() {
    this.summaryService
      .getInventorySummary()
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((value) => this.summary.set(value));
  }

  protected topResourceTypes(items: InventoryResourceTypeCount[]): InventoryResourceTypeCount[] {
    return [...items].slice(0, 10);
  }
}
