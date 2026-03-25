import { Component, DestroyRef, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatTableModule } from '@angular/material/table';
import { NgFor, NgIf } from '@angular/common';

import { AzureResourceGroupDiscoveryItem, ResourceGroupTarget, SubscriptionTarget } from '@app/core/models/monitoring.models';
import { ScopeService } from '@app/core/services/scope.service';
import { SectionCardComponent } from '@app/shared/ui/section-card.component';

@Component({
  selector: 'app-scope-page',
  standalone: true,
  imports: [
    NgFor,
    NgIf,
    FormsModule,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatTableModule,
    SectionCardComponent
  ],
  template: `
    <div class="page">
      <app-section-card eyebrow="Scope" title="Add subscription">
        <div class="form-grid">
          <mat-form-field appearance="outline">
            <mat-label>Subscription name</mat-label>
            <input matInput [(ngModel)]="newSubscription.displayName" />
          </mat-form-field>
          <mat-form-field appearance="outline">
            <mat-label>Subscription ID</mat-label>
            <input matInput [(ngModel)]="newSubscription.subscriptionId" />
          </mat-form-field>
          <mat-form-field appearance="outline">
            <mat-label>Default region</mat-label>
            <input matInput [(ngModel)]="newSubscription.defaultRegion" />
          </mat-form-field>
        </div>
        <div class="form-actions">
          <button mat-flat-button color="primary" (click)="saveSubscription()" [disabled]="saving()">
            Add subscription
          </button>
        </div>
      </app-section-card>

      <app-section-card eyebrow="Scope" title="Add resource group">
        <div class="form-grid">
          <mat-form-field appearance="outline">
            <mat-label>Subscription</mat-label>
            <mat-select [(ngModel)]="newResourceGroup.subscriptionId" (selectionChange)="loadDiscoverableGroups()">
              <mat-option *ngFor="let item of subscriptions()" [value]="item.subscriptionId">
                {{ item.displayName }}
              </mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field appearance="outline">
            <mat-label>Or enter resource group name</mat-label>
            <input matInput [(ngModel)]="newResourceGroup.manualResourceGroupName" />
          </mat-form-field>
        </div>
        <div class="helper-row" *ngIf="newResourceGroup.subscriptionId">
          <div class="helper-text">
            Select a discovered resource group below or enter one manually.
          </div>
          <button mat-stroked-button type="button" (click)="loadDiscoverableGroups()" [disabled]="discovering()">
            {{ discovering() ? 'Refreshing...' : 'Refresh discovery' }}
          </button>
        </div>
        <div class="discovery-state" *ngIf="newResourceGroup.subscriptionId && discovering()">Discovering resource groups...</div>
        <div class="discovery-state error" *ngIf="discoveryError()">{{ discoveryError() }}</div>
        <div class="discovery-list" *ngIf="discoverableResourceGroups().length">
          <div class="discovery-item" *ngFor="let item of discoverableResourceGroups()">
            <div class="discovery-copy">
              <div class="discovery-name">{{ item.name }}</div>
              <div class="discovery-meta">{{ item.location || 'global' }}</div>
            </div>
            <button
              mat-stroked-button
              type="button"
              (click)="useDiscoveredResourceGroup(item.name)"
              [disabled]="saving()">
              Add
            </button>
          </div>
        </div>
        <div class="discovery-state" *ngIf="newResourceGroup.subscriptionId && !discovering() && !discoveryError() && !discoverableResourceGroups().length">
          No additional unmonitored resource groups were found for this subscription.
        </div>
        <div class="form-actions">
          <button mat-flat-button color="primary" (click)="saveResourceGroup()" [disabled]="saving()">
            Add resource group
          </button>
        </div>
      </app-section-card>

      <app-section-card eyebrow="Scope" title="Subscriptions">
        <div actions><button mat-stroked-button (click)="reload()">Refresh</button></div>
        <table mat-table [dataSource]="subscriptions()" class="table">
          <ng-container matColumnDef="name">
            <th mat-header-cell *matHeaderCellDef>Name</th>
            <td mat-cell *matCellDef="let item">{{ item.displayName }}</td>
          </ng-container>
          <ng-container matColumnDef="id">
            <th mat-header-cell *matHeaderCellDef>Subscription ID</th>
            <td mat-cell *matCellDef="let item">{{ item.subscriptionId }}</td>
          </ng-container>
          <tr mat-header-row *matHeaderRowDef="subscriptionColumns"></tr>
          <tr mat-row *matRowDef="let row; columns: subscriptionColumns"></tr>
        </table>
      </app-section-card>

      <app-section-card eyebrow="Scope" title="Resource groups">
        <table mat-table [dataSource]="resourceGroups()" class="table">
          <ng-container matColumnDef="name">
            <th mat-header-cell *matHeaderCellDef>Name</th>
            <td mat-cell *matCellDef="let item">{{ item.resourceGroupName }}</td>
          </ng-container>
          <ng-container matColumnDef="subscription">
            <th mat-header-cell *matHeaderCellDef>Subscription</th>
            <td mat-cell *matCellDef="let item">{{ item.subscriptionId }}</td>
          </ng-container>
          <tr mat-header-row *matHeaderRowDef="groupColumns"></tr>
          <tr mat-row *matRowDef="let row; columns: groupColumns"></tr>
        </table>
      </app-section-card>
    </div>
  `,
  styles: [`
    .page { display: grid; gap: 24px; }
    .table { width: 100%; }
    .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
    .helper-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }
    .form-actions { display: flex; justify-content: flex-start; }
    .helper-text { color: var(--muted); font-size: 0.86rem; }
    .discovery-state { color: var(--muted); font-size: 0.9rem; margin-bottom: 12px; }
    .discovery-state.error { color: #b50909; }
    .discovery-list { display: grid; gap: 10px; margin-bottom: 16px; }
    .discovery-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 14px 16px;
      border: 1px solid var(--line);
      background: #fff;
    }
    .discovery-copy { min-width: 0; }
    .discovery-name { font-weight: 700; color: var(--primary-dark); word-break: break-word; }
    .discovery-meta { color: var(--muted); font-size: 0.86rem; margin-top: 2px; }
    @media (max-width: 720px) {
      .discovery-item {
        align-items: flex-start;
        flex-direction: column;
      }
    }
  `],
})
export class ScopePageComponent {
  private readonly destroyRef = inject(DestroyRef);
  private readonly scopeService = inject(ScopeService);
  protected readonly subscriptions = signal<SubscriptionTarget[]>([]);
  protected readonly resourceGroups = signal<ResourceGroupTarget[]>([]);
  protected readonly discoverableResourceGroups = signal<AzureResourceGroupDiscoveryItem[]>([]);
  protected readonly discovering = signal(false);
  protected readonly discoveryError = signal('');
  protected readonly saving = signal(false);
  protected readonly subscriptionColumns = ['name', 'id'];
  protected readonly groupColumns = ['name', 'subscription'];
  protected readonly newSubscription = {
    displayName: '',
    subscriptionId: '',
    defaultRegion: 'eastus',
  };
  protected readonly newResourceGroup = {
    subscriptionId: '',
    manualResourceGroupName: '',
  };

  constructor() {
    this.reload();
  }

  protected reload(): void {
    this.scopeService.listSubscriptions().pipe(takeUntilDestroyed(this.destroyRef)).subscribe((response) => this.subscriptions.set(response.items));
    this.scopeService.listResourceGroups().pipe(takeUntilDestroyed(this.destroyRef)).subscribe((response) => {
      this.resourceGroups.set(response.items);
      if (this.newResourceGroup.subscriptionId) {
        this.loadDiscoverableGroups();
      }
    });
  }

  protected loadDiscoverableGroups(): void {
    if (!this.newResourceGroup.subscriptionId) {
      this.discoverableResourceGroups.set([]);
      this.discoveryError.set('');
      this.discovering.set(false);
      return;
    }
    this.discovering.set(true);
    this.discoveryError.set('');
    this.scopeService
      .discoverResourceGroups(this.newResourceGroup.subscriptionId)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (response) => {
          const existing = new Set(
            this.resourceGroups()
              .filter((item) => item.subscriptionId === this.newResourceGroup.subscriptionId)
              .map((item) => item.resourceGroupName.toLowerCase()),
          );
          this.discoverableResourceGroups.set(response.items.filter((item) => !existing.has(item.name.toLowerCase())));
          this.discovering.set(false);
        },
        error: () => {
          this.discoverableResourceGroups.set([]);
          this.discoveryError.set('Unable to discover resource groups for this subscription right now.');
          this.discovering.set(false);
        },
      });
  }

  protected useDiscoveredResourceGroup(resourceGroupName: string): void {
    this.newResourceGroup.manualResourceGroupName = resourceGroupName;
    this.saveResourceGroup();
  }

  protected saveSubscription(): void {
    if (!this.newSubscription.subscriptionId || !this.newSubscription.displayName) {
      return;
    }
    this.saving.set(true);
    this.scopeService.createSubscription({
      subscriptionId: this.newSubscription.subscriptionId.trim(),
      displayName: this.newSubscription.displayName.trim(),
      defaultRegion: this.newSubscription.defaultRegion.trim(),
      resourceGroupIds: [],
      checkProfileId: 'profile:default-prod',
    }).pipe(takeUntilDestroyed(this.destroyRef)).subscribe({
      next: () => {
        this.newSubscription.displayName = '';
        this.newSubscription.subscriptionId = '';
        this.newSubscription.defaultRegion = 'eastus';
        this.saving.set(false);
        this.reload();
      },
      error: () => this.saving.set(false),
    });
  }

  protected saveResourceGroup(): void {
    const resourceGroupName = this.newResourceGroup.manualResourceGroupName.trim();
    if (!this.newResourceGroup.subscriptionId || !resourceGroupName) {
      return;
    }
    this.saving.set(true);
    this.scopeService.createResourceGroup({
      subscriptionId: this.newResourceGroup.subscriptionId,
      resourceGroupName,
      resourceGroupId: `/subscriptions/${this.newResourceGroup.subscriptionId}/resourceGroups/${resourceGroupName}`,
    }).pipe(takeUntilDestroyed(this.destroyRef)).subscribe({
      next: () => {
        this.newResourceGroup.subscriptionId = '';
        this.newResourceGroup.manualResourceGroupName = '';
        this.discoverableResourceGroups.set([]);
        this.discoveryError.set('');
        this.saving.set(false);
        this.reload();
      },
      error: () => this.saving.set(false),
    });
  }
}
