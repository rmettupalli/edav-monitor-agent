import { DatePipe, NgIf } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatTableModule } from '@angular/material/table';

import { Finding } from '@app/core/models/monitoring.models';
import { FindingsService } from '@app/core/services/findings.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';
import { SeverityChipComponent } from '@app/shared/ui/severity-chip.component';

@Component({
  selector: 'app-findings-page',
  standalone: true,
  imports: [DatePipe, NgIf, MatButtonModule, MatTableModule, SectionCardComponent, SeverityChipComponent],
  template: `
    <div class="page">
      <app-section-card eyebrow="Workbench" title="Findings">
        <div actions class="actions">
          <button mat-stroked-button (click)="reload()">Refresh</button>
        </div>
        <div class="status-guide">
          <strong>Status guide:</strong>
          <span><b>open</b> is currently detected and needs attention.</span>
          <span><b>closed</b> is issue resolved and fixed.</span>
          <span><b>exempted</b> means the resource is currently detected but approved as an exception.</span>
          <span><b>out_of_scope</b> means the issue was detected before, but the resource is not part of the current monitored scope.</span>
        </div>
        <table mat-table [dataSource]="findings()" class="findings-table">
          <ng-container matColumnDef="title">
            <th mat-header-cell *matHeaderCellDef>Finding</th>
            <td mat-cell *matCellDef="let item">
              <a class="finding-link" [href]="'/findings/' + item.id">{{ item.title }}</a>
              <div class="subtle">{{ item.summary }}</div>
              <div class="exception-message" *ngIf="item.status === 'exempted' && item.exception.message">
                Exception: {{ item.exception.message }}
              </div>
            </td>
          </ng-container>
          <ng-container matColumnDef="resource">
            <th mat-header-cell *matHeaderCellDef>Resource</th>
            <td mat-cell *matCellDef="let item">
              <div class="resource-name">{{ item.resourceName || item.resourceId }}</div>
              <div class="subtle">{{ item.resourceGroupName || item.subscriptionName || item.subscriptionId }}</div>
            </td>
          </ng-container>
          <ng-container matColumnDef="status">
            <th mat-header-cell *matHeaderCellDef>Status</th>
            <td mat-cell *matCellDef="let item">
              <span
                class="status-chip"
                [class.exempted]="item.status === 'exempted'"
                [class.out-of-scope]="item.status === 'out_of_scope'"
                [class.closed]="item.status === 'closed'"
              >
                {{ item.status }}
              </span>
            </td>
          </ng-container>
          <ng-container matColumnDef="severity">
            <th mat-header-cell *matHeaderCellDef>Severity</th>
            <td mat-cell *matCellDef="let item"><app-severity-chip [severity]="item.severity" /></td>
          </ng-container>
          <ng-container matColumnDef="check">
            <th mat-header-cell *matHeaderCellDef>Check</th>
            <td mat-cell *matCellDef="let item">{{ item.checkCode }}</td>
          </ng-container>
          <ng-container matColumnDef="seen">
            <th mat-header-cell *matHeaderCellDef>Last seen</th>
            <td mat-cell *matCellDef="let item">{{ item.lastSeenAt | date: 'MMM d, y HH:mm' }}</td>
          </ng-container>
          <tr mat-header-row *matHeaderRowDef="columns"></tr>
          <tr mat-row *matRowDef="let row; columns: columns"></tr>
        </table>
      </app-section-card>
    </div>
  `,
  styles: [
    `
      .page { display: grid; gap: 24px; }
      .findings-table { width: 100%; }
      .findings-table td, .findings-table th { vertical-align: top; }
      .status-guide {
        display: grid;
        gap: 6px;
        margin-bottom: 16px;
        padding: 14px 16px;
        border: 1px solid var(--line);
        background: #f7f9fa;
        color: var(--muted);
        font-size: 0.88rem;
        line-height: 1.45;
      }
      .findings-table td:nth-child(1) { min-width: 280px; }
      .findings-table td:nth-child(2) { min-width: 240px; word-break: break-word; }
      .finding-link { color: var(--primary); text-decoration: none; font-weight: 700; }
      .resource-name { font-weight: 700; color: var(--primary-dark); }
      .exception-message { margin-top: 6px; color: var(--warning); font-size: 0.84rem; line-height: 1.4; }
      .status-chip {
        display: inline-flex;
        align-items: center;
        padding: 4px 10px;
        border: 1px solid var(--line);
        background: #f7f9fa;
        color: var(--primary-dark);
        text-transform: uppercase;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.04em;
      }
      .status-chip.exempted { background: #faf3d1; border-color: #ffbe2e; color: var(--warning); }
      .status-chip.out-of-scope { background: #f0f0f0; border-color: #adadad; color: #5c5c5c; }
      .status-chip.closed { background: #ecf3ec; border-color: #70e17b; color: var(--success); }
      .subtle, .actions { color: var(--muted); font-size: 0.88rem; }
    `,
  ],
})
export class FindingsPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly findingsService = inject(FindingsService);
  protected readonly findings = signal<Finding[]>([]);
  protected readonly columns = ['title', 'resource', 'status', 'severity', 'check', 'seen'];

  constructor() {
    this.reload();
  }

  protected reload(): void {
    this.findingsService.listFindings().pipe(takeUntilDestroyed(this.destroyRef)).subscribe((response) => this.findings.set(response.items));
  }
}
