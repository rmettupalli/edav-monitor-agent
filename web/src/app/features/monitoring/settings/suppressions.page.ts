import { DatePipe } from '@angular/common';
import { Component, DestroyRef, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatTableModule } from '@angular/material/table';

import { SuppressionRule } from '@app/core/models/monitoring.models';
import { SuppressionsService } from '@app/core/services/suppressions.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';

@Component({
  selector: 'app-suppressions-page',
  standalone: true,
  imports: [DatePipe, FormsModule, MatButtonModule, MatFormFieldModule, MatInputModule, MatSelectModule, MatTableModule, SectionCardComponent],
  template: `
    <div class="page">
    <app-section-card eyebrow="Workflow" title="Add suppression or exception">
      <div class="form-grid">
        <mat-form-field appearance="outline">
          <mat-label>Rule type</mat-label>
          <mat-select [(ngModel)]="newRule.ruleType">
            <mat-option value="exception">Exception</mat-option>
            <mat-option value="suppression">Suppression</mat-option>
          </mat-select>
        </mat-form-field>
        <mat-form-field appearance="outline">
          <mat-label>Check code</mat-label>
          <input matInput [(ngModel)]="newRule.checkCode" />
        </mat-form-field>
        <mat-form-field appearance="outline">
          <mat-label>Resource ID</mat-label>
          <input matInput [(ngModel)]="newRule.resourceId" />
        </mat-form-field>
        <mat-form-field appearance="outline">
          <mat-label>Created by</mat-label>
          <input matInput [(ngModel)]="newRule.createdBy" />
        </mat-form-field>
      </div>
      <mat-form-field appearance="outline" class="full-width">
        <mat-label>Reason / exception message</mat-label>
        <input matInput [(ngModel)]="newRule.reason" />
      </mat-form-field>
      <div class="actions-row">
        <button mat-flat-button color="primary" (click)="saveRule()" [disabled]="saving()">Save</button>
      </div>
    </app-section-card>

    <app-section-card eyebrow="Workflow" title="Suppressions and exceptions">
      <div actions><button mat-stroked-button (click)="reload()">Refresh</button></div>
      <table mat-table [dataSource]="suppressions()" class="table">
        <ng-container matColumnDef="type">
          <th mat-header-cell *matHeaderCellDef>Type</th>
          <td mat-cell *matCellDef="let item">{{ item.ruleType }}</td>
        </ng-container>
        <ng-container matColumnDef="check">
          <th mat-header-cell *matHeaderCellDef>Check</th>
          <td mat-cell *matCellDef="let item">{{ item.checkCode }}</td>
        </ng-container>
        <ng-container matColumnDef="scope">
          <th mat-header-cell *matHeaderCellDef>Scope</th>
          <td mat-cell *matCellDef="let item">{{ item.resourceId || item.resourceType || item.resourceGroupName || item.subscriptionId || 'tenant' }}</td>
        </ng-container>
        <ng-container matColumnDef="reason">
          <th mat-header-cell *matHeaderCellDef>Reason</th>
          <td mat-cell *matCellDef="let item">{{ item.reason }}</td>
        </ng-container>
        <ng-container matColumnDef="expires">
          <th mat-header-cell *matHeaderCellDef>Expires</th>
          <td mat-cell *matCellDef="let item">{{ item.expiresAt ? (item.expiresAt | date: 'MMM d, y HH:mm') : 'Never' }}</td>
        </ng-container>
        <tr mat-header-row *matHeaderRowDef="columns"></tr>
        <tr mat-row *matRowDef="let row; columns: columns"></tr>
      </table>
    </app-section-card>
    </div>
  `,
  styles: [`
    .page { display: grid; gap: 24px; }
    .table { width: 100%; }
    .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
    .full-width { width: 100%; }
    .actions-row { display: flex; justify-content: flex-start; }
  `],
})
export class SuppressionsPageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly suppressionsService = inject(SuppressionsService);
  protected readonly suppressions = signal<SuppressionRule[]>([]);
  protected readonly saving = signal(false);
  protected readonly columns = ['type', 'check', 'scope', 'reason', 'expires'];
  protected readonly newRule = {
    ruleType: 'exception' as 'suppression' | 'exception',
    checkCode: '',
    resourceId: '',
    reason: '',
    createdBy: 'EDAV Developer',
  };

  constructor() {
    this.reload();
  }

  protected reload(): void {
    this.suppressionsService.listSuppressions().pipe(takeUntilDestroyed(this.destroyRef)).subscribe((response) => this.suppressions.set(response.items));
  }

  protected saveRule(): void {
    if (!this.newRule.checkCode || !this.newRule.reason || !this.newRule.resourceId) {
      return;
    }
    this.saving.set(true);
    this.suppressionsService.createSuppression({
      ruleType: this.newRule.ruleType,
      checkCode: this.newRule.checkCode.trim(),
      reason: this.newRule.reason.trim(),
      resourceId: this.newRule.resourceId.trim(),
      createdBy: this.newRule.createdBy.trim() || 'EDAV Developer',
    }).pipe(takeUntilDestroyed(this.destroyRef)).subscribe({
      next: () => {
        this.newRule.ruleType = 'exception';
        this.newRule.checkCode = '';
        this.newRule.resourceId = '';
        this.newRule.reason = '';
        this.newRule.createdBy = 'EDAV Developer';
        this.saving.set(false);
        this.reload();
      },
      error: () => this.saving.set(false),
    });
  }
}
