import { DatePipe, JsonPipe, NgFor, NgIf } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';

import { Finding, FindingEvent } from '@app/core/models/monitoring.models';
import { FindingsService } from '@app/core/services/findings.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';
import { SeverityChipComponent } from '@app/shared/ui/severity-chip.component';

@Component({
  selector: 'app-finding-detail-page',
  standalone: true,
  imports: [DatePipe, JsonPipe, NgFor, NgIf, MatButtonModule, SectionCardComponent, SeverityChipComponent],
  template: `
    <div class="page" *ngIf="finding() as item">
      <app-section-card eyebrow="Finding detail" [title]="item.title">
        <div actions><app-severity-chip [severity]="item.severity" /></div>
        <div class="grid">
          <div><span>Resource</span><strong>{{ item.resourceId }}</strong></div>
          <div><span>Status</span><strong>{{ item.status }}</strong></div>
          <div><span>Check</span><strong>{{ item.checkCode }}</strong></div>
          <div><span>Last seen</span><strong>{{ item.lastSeenAt | date: 'MMM d, y HH:mm' }}</strong></div>
        </div>
        <div class="status-note">{{ statusHelp(item.status) }}</div>
        <p class="summary">{{ item.summary }}</p>
        <p class="summary" *ngIf="item.status === 'exempted' && item.exception.message">
          Exception: {{ item.exception.message }}
        </p>
        <div class="actions-row">
          <a mat-stroked-button [href]="item.portalUrl" target="_blank">Open in Azure</a>
        </div>
      </app-section-card>

      <app-section-card eyebrow="Evidence" title="Query payload">
        <pre>{{ item.evidence.fields | json }}</pre>
      </app-section-card>

      <app-section-card eyebrow="Timeline" title="Finding events">
        <div class="event" *ngFor="let event of events()">
          <strong>{{ event.eventType }}</strong>
          <span>{{ event.observedAt | date: 'MMM d, y HH:mm' }}</span>
        </div>
      </app-section-card>
    </div>
  `,
  styles: [
    `
      .page { display: grid; gap: 24px; }
      .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
      .grid span { display: block; color: var(--muted); font-size: 0.82rem; }
      .grid strong { display: block; margin-top: 4px; word-break: break-word; }
      .status-note { margin-top: 14px; padding: 12px 14px; border: 1px solid var(--line); background: #f7f9fa; color: var(--muted); }
      .summary { color: var(--muted); }
      .actions-row { display: flex; gap: 12px; flex-wrap: wrap; }
      pre { white-space: pre-wrap; margin: 0; }
      .event { display: flex; justify-content: space-between; gap: 12px; padding: 8px 0; border-bottom: 1px solid var(--line); }
    `,
  ],
})
export class FindingDetailPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly route = inject(ActivatedRoute);
  private readonly findingsService = inject(FindingsService);
  protected readonly finding = signal<Finding | null>(null);
  protected readonly events = signal<FindingEvent[]>([]);

  constructor() {
    const findingId = this.route.snapshot.paramMap.get('findingId');
    if (!findingId) {
      return;
    }
    this.findingsService.getFindingById(findingId).pipe(takeUntilDestroyed(this.destroyRef)).subscribe((value) => this.finding.set(value));
    this.findingsService
      .getFindingEvents(findingId)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((response) => this.events.set(response.items as FindingEvent[]));
  }

  protected statusHelp(status: string): string {
    switch (status) {
      case 'open':
        return 'Open means the issue is currently detected and needs attention.';
      case 'exempted':
        return 'Exempted means the issue is still detected, but it is approved as an exception.';
      case 'out_of_scope':
        return 'Out of scope means the issue was detected before, but the resource is not part of the current monitored scope.';
      case 'closed':
        return 'Closed means the issue is resolved and fixed.';
      default:
        return 'This status describes how the monitor currently classifies the finding.';
    }
  }
}
