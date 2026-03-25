import { DatePipe, NgFor } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatTableModule } from '@angular/material/table';

import { MonitorRun } from '@app/core/models/monitoring.models';
import { RunsService } from '@app/core/services/runs.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';

@Component({
  selector: 'app-runs-page',
  standalone: true,
  imports: [DatePipe, NgFor, MatButtonModule, MatTableModule, SectionCardComponent],
  template: `
    <app-section-card eyebrow="History" title="Monitoring runs">
      <div actions class="actions">
        <button mat-stroked-button (click)="reload()">Refresh</button>
      </div>
      <table mat-table [dataSource]="runs()" class="runs-table">
        <ng-container matColumnDef="run">
          <th mat-header-cell *matHeaderCellDef>Run</th>
          <td mat-cell *matCellDef="let item">{{ item.runId }}</td>
        </ng-container>
        <ng-container matColumnDef="status">
          <th mat-header-cell *matHeaderCellDef>Status</th>
          <td mat-cell *matCellDef="let item">{{ item.status }}</td>
        </ng-container>
        <ng-container matColumnDef="started">
          <th mat-header-cell *matHeaderCellDef>Started</th>
          <td mat-cell *matCellDef="let item">{{ item.startedAt | date: 'MMM d, y HH:mm' }}</td>
        </ng-container>
        <ng-container matColumnDef="counts">
          <th mat-header-cell *matHeaderCellDef>Findings</th>
          <td mat-cell *matCellDef="let item">
            <div>{{ item.findingCounts.open }} open / {{ item.findingCounts.critical }} critical</div>
            <div class="group-breakdown" *ngFor="let result of groupedCheckResults(item)">
              {{ labelForCheck(result.checkCode) }}: {{ result.findingCount }}
            </div>
          </td>
        </ng-container>
        <tr mat-header-row *matHeaderRowDef="columns"></tr>
        <tr mat-row *matRowDef="let row; columns: columns"></tr>
      </table>
    </app-section-card>
  `,
  styles: [`.runs-table { width: 100%; } .actions { color: var(--muted); } .group-breakdown { color: var(--muted); font-size: 0.82rem; line-height: 1.35; margin-top: 4px; }`],
})
export class RunsPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly runsService = inject(RunsService);
  protected readonly runs = signal<MonitorRun[]>([]);
  protected readonly columns = ['run', 'status', 'started', 'counts'];

  constructor() {
    this.reload();
  }

  protected reload(): void {
    this.runsService.listRuns().pipe(takeUntilDestroyed(this.destroyRef)).subscribe((response) => this.runs.set(response.items));
  }

  protected groupedCheckResults(item: MonitorRun) {
    const knownCodes = [
      'disconnected_private_endpoints',
      'unattached_managed_disks',
      'public_network_enabled_resources',
      'deallocated_virtual_machines',
      'orphaned_network_security_groups',
      'critical_alerts_v1',
    ];
    const indexed = new Map(item.checkResults.map((result) => [result.checkCode, result]));
    return knownCodes.map((checkCode) => indexed.get(checkCode) ?? {
      checkCode,
      status: item.status,
      findingCount: 0,
      durationMs: 0,
    });
  }

  protected labelForCheck(checkCode: string): string {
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
