import { DatePipe, NgFor, NgIf } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatTableModule } from '@angular/material/table';
import { finalize } from 'rxjs';

import { DashboardSummary, Finding, FindingGroupSummary } from '@app/core/models/monitoring.models';
import { FindingsService } from '@app/core/services/findings.service';
import { MonitoringSummaryService } from '@app/core/services/monitoring-summary.service';
import { RunsService } from '@app/core/services/runs.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';
import { KpiCardComponent } from '@app/shared/ui/kpi-card.component';
import { SeverityChipComponent } from '@app/shared/ui/severity-chip.component';

@Component({
  selector: 'app-dashboard-page',
  standalone: true,
  imports: [
    DatePipe,
    NgFor,
    NgIf,
    MatButtonModule,
    MatProgressBarModule,
    MatTableModule,
    SectionCardComponent,
    KpiCardComponent,
    SeverityChipComponent,
  ],
  template: `
    <div class="page">
      <div class="hero">
        <div class="hero-copy">
          <div class="eyebrow">EDAV resource monitoring workspace</div>
          <h1>EDAV Resource Monitor</h1>
          <div class="refresh-note">
            Last refreshed {{ lastRefreshedLabel() }}
          </div>
        </div>
        <div class="hero-actions">
          <button class="run-button" mat-flat-button color="primary" (click)="runNow()" [disabled]="runInProgress()">
            {{ runInProgress() ? 'Running...' : 'Run now' }}
          </button>
        </div>
      </div>
      <mat-progress-bar *ngIf="runInProgress()" mode="indeterminate"></mat-progress-bar>
      <div class="run-status" *ngIf="runMessage()">{{ runMessage() }}</div>
      <div class="run-status error" *ngIf="runError()">{{ runError() }}</div>

      <div class="kpis" *ngIf="summary() as s">
        <app-kpi-card label="Critical" [value]="s.criticalFindings" detail="Immediate attention" />
        <app-kpi-card label="Open" [value]="s.openFindings" detail="Currently active findings" />
        <app-kpi-card label="Subscriptions" [value]="s.totalSubscriptions" detail="Monitored subscriptions" />
        <app-kpi-card label="Next run" [value]="(s.nextRunAt | date: 'MMM d, HH:mm') || 'Pending'" detail="Scheduled daily scan" [compact]="true" />
      </div>

      <app-section-card eyebrow="Groups" title="Open findings by group">
        <div class="group-grid" *ngIf="findingGroups().length; else noGroups">
          <div class="group-card" *ngFor="let group of findingGroups()">
            <div class="group-label">{{ group.label }}</div>
            <div class="group-count">{{ group.count }}</div>
          </div>
        </div>
        <ng-template #noGroups>
          <div class="empty">No grouped findings yet.</div>
        </ng-template>
      </app-section-card>

      <app-section-card eyebrow="Overview" title="Latest findings">
        <div actions class="actions">{{ summary()?.lastRun?.status || 'no-runs' }}</div>
        <div class="table-wrap" *ngIf="findings().length; else emptyState">
          <table mat-table [dataSource]="findings()" class="findings-table">
            <ng-container matColumnDef="title">
              <th mat-header-cell *matHeaderCellDef>Finding</th>
              <td mat-cell *matCellDef="let item">
                <a class="finding-link" [href]="'/findings/' + item.id">{{ item.title }}</a>
                <div class="subtle">{{ item.summary }}</div>
              </td>
            </ng-container>
            <ng-container matColumnDef="severity">
              <th mat-header-cell *matHeaderCellDef>Severity</th>
              <td mat-cell *matCellDef="let item"><app-severity-chip [severity]="item.severity" /></td>
            </ng-container>
            <ng-container matColumnDef="resource">
              <th mat-header-cell *matHeaderCellDef>Resource</th>
              <td mat-cell *matCellDef="let item">{{ item.resourceName || item.resourceId }}</td>
            </ng-container>
            <tr mat-header-row *matHeaderRowDef="columns"></tr>
            <tr mat-row *matRowDef="let row; columns: columns"></tr>
          </table>
        </div>
        <ng-template #emptyState>
          <div class="empty">No active findings yet. Trigger a scan to populate the dashboard.</div>
        </ng-template>
      </app-section-card>
    </div>
  `,
  styles: [
    `
      .page { display: grid; gap: 24px; max-width: 1180px; }
      .hero {
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto;
        align-items: start;
        gap: 24px;
        padding: 28px;
        border: 1px solid var(--line);
        background: linear-gradient(180deg, #fff, #f7f9fa);
      }
      .hero-copy { min-width: 0; }
      .hero-actions {
        display: flex;
        justify-content: flex-end;
        align-items: flex-start;
        min-width: 132px;
      }
      .eyebrow { color: var(--primary); font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; }
      h1 { margin: 6px 0 10px; max-width: none; white-space: nowrap; font-family: 'Merriweather Web', Georgia, serif; font-size: clamp(1.7rem, 2.35vw, 2.35rem); color: var(--primary-dark); line-height: 1.1; }
      .refresh-note { color: var(--muted); font-size: 0.95rem; line-height: 1.4; }
      .run-status {
        margin-top: -8px;
        color: var(--muted);
        font-size: 0.92rem;
        line-height: 1.45;
      }
      .run-status.error { color: #b50909; }
      .run-button {
        min-height: 44px;
        min-width: 124px;
        padding: 0 18px;
        white-space: nowrap;
        border-radius: 999px;
        font-weight: 700;
        letter-spacing: 0.01em;
        line-height: 1;
      }
      .kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }
      .group-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
      .group-card { border: 1px solid var(--line); background: #fff; padding: 18px; }
      .group-label { color: var(--muted); font-size: 0.88rem; line-height: 1.35; }
      .group-count { margin-top: 8px; font-size: 1.7rem; font-weight: 700; color: var(--primary-dark); }
      .table-wrap { overflow: auto; }
      .findings-table { width: 100%; }
      .findings-table th, .findings-table td { vertical-align: top; }
      .findings-table td:nth-child(1) { min-width: 280px; }
      .findings-table td:nth-child(3) { min-width: 240px; word-break: break-word; }
      .finding-link { color: var(--primary); text-decoration: none; font-weight: 700; }
      .subtle, .actions, .empty { color: var(--muted); font-size: 0.88rem; line-height: 1.45; }
      .actions { text-transform: uppercase; font-weight: 700; white-space: nowrap; }
      @media (max-width: 920px) {
        .hero {
          grid-template-columns: 1fr;
          padding: 22px;
        }

        .hero-actions {
          justify-content: flex-start;
        }

        h1 { white-space: nowrap; }

        .kpis {
          grid-template-columns: repeat(2, minmax(0, 1fr));
        }
      }
      @media (max-width: 640px) {
        .page { gap: 18px; }
        .hero { padding: 18px; }
        .kpis { grid-template-columns: 1fr; }
      }
    `,
  ],
})
export class DashboardPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly summaryService = inject(MonitoringSummaryService);
  private readonly findingsService = inject(FindingsService);
  private readonly runsService = inject(RunsService);

  protected readonly summary = signal<DashboardSummary | null>(null);
  protected readonly findings = signal<Finding[]>([]);
  protected readonly findingGroups = signal<FindingGroupSummary[]>([]);
  protected readonly runInProgress = signal(false);
  protected readonly runMessage = signal('');
  protected readonly runError = signal('');
  protected readonly columns = ['title', 'severity', 'resource'];

  constructor() {
    this.reload();
  }

  protected runNow(): void {
    if (this.runInProgress()) {
      return;
    }
    this.runInProgress.set(true);
    this.runError.set('');
    this.runMessage.set('Manual scan is running. The dashboard will refresh when the run completes.');
    this.runsService
      .triggerRun()
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.runInProgress.set(false)),
      )
      .subscribe({
        next: () => {
          this.runMessage.set('Manual scan completed. Refreshing findings and summary.');
          this.reload();
        },
        error: () => {
          this.runMessage.set('');
          this.runError.set('Manual scan failed. Check the backend logs and try again.');
        },
      });
  }

  protected lastRefreshedLabel(): string {
    const lastRun = this.summary()?.lastRun;
    const timestamp = lastRun?.completedAt || lastRun?.startedAt;
    if (!timestamp) {
      return 'not available yet';
    }
    const value = new Date(timestamp);
    return Number.isNaN(value.getTime()) ? 'not available yet' : value.toLocaleString();
  }

  private reload(): void {
    this.summaryService.getSummary().pipe(takeUntilDestroyed(this.destroyRef)).subscribe((value) => this.summary.set(value));
    this.findingsService
      .listFindings({ status: 'open' })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((value) => {
        const items = value.items;
        this.findings.set(items.slice(0, 8));
        this.findingGroups.set(this.buildFindingGroups(items));
      });
  }

  private buildFindingGroups(items: Finding[]): FindingGroupSummary[] {
    const groups = new Map<string, FindingGroupSummary>();
    for (const checkCode of this.allCheckCodes()) {
      groups.set(checkCode, {
        checkCode,
        label: this.labelForCheck(checkCode),
        count: 0,
      });
    }
    for (const item of items) {
      const current = groups.get(item.checkCode) ?? {
        checkCode: item.checkCode,
        label: this.labelForCheck(item.checkCode),
        count: 0,
      };
      current.count += 1;
      groups.set(item.checkCode, current);
    }
    return Array.from(groups.values()).sort((left, right) => right.count - left.count);
  }

  private allCheckCodes(): string[] {
    return [
      'disconnected_private_endpoints',
      'unattached_managed_disks',
      'public_network_enabled_resources',
      'deallocated_virtual_machines',
      'orphaned_network_security_groups',
      'critical_alerts_v1',
    ];
  }

  private labelForCheck(checkCode: string): string {
    switch (checkCode) {
      case 'disconnected_private_endpoints':
        return 'Disconnected private endpoints';
      case 'unattached_managed_disks':
        return 'Unattached managed disks';
      case 'public_network_enabled_resources':
        return 'Public resources';
      case 'deallocated_virtual_machines':
        return 'VMs deallocated';
      case 'orphaned_network_security_groups':
        return 'Network security group orphaned';
      case 'critical_alerts_v1':
        return 'Critical alerts';
      default:
        return checkCode.replaceAll('_', ' ');
    }
  }
}
