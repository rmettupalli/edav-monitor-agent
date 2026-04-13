import { Component, computed, inject } from '@angular/core';
import { NgIf } from '@angular/common';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';

import { AuthService } from '@app/core/auth/auth.service';
import { environment } from '@env/environment';

@Component({
  selector: 'app-shell',
  standalone: true,
  imports: [
    RouterLink,
    RouterLinkActive,
    RouterOutlet,
    NgIf,
    MatButtonModule
  ],
  template: `
    <div class="site-banner"></div>
    <header class="site-header">
      <div class="site-header-inner">
        <a class="brand" routerLink="/dashboard">
          <img class="brand-mark" src="assets/brand/edav-mark.svg" alt="EDAV logo" />
          <div>
            <div class="brand-title">EDAV Resource Monitor</div>
          </div>
        </a>

        <div class="header-utilities">
          <div class="header-actions">
            <button mat-stroked-button color="primary" (click)="auth.logout()" *ngIf="authEnabled">
              Sign out
            </button>
          </div>
        </div>
      </div>

      <nav class="site-nav">
        <div class="site-nav-inner">
          <a routerLink="/dashboard" routerLinkActive="active" [routerLinkActiveOptions]="{ exact: true }">Dashboard</a>
          <a routerLink="/findings" routerLinkActive="active">Findings</a>
          <a routerLink="/runs" routerLinkActive="active">Runs</a>
          <a routerLink="/settings/scope" routerLinkActive="active">Scope</a>
          <a routerLink="/settings/suppressions" routerLinkActive="active">Suppressions</a>
          <a routerLink="/summary" routerLinkActive="active">Summary</a>
        </div>
      </nav>
    </header>

    <main class="shell-main">
      <div class="shell-main-inner">
        <router-outlet />
      </div>
    </main>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <div>
          <div class="footer-title">EDAV Resource Monitor</div>
          <div class="footer-copy">Enterprise Data and Analytics Visualization</div>
        </div>
      </div>
    </footer>
  `,
  styles: [
    `
      .site-banner {
        height: 8px;
        background: linear-gradient(90deg, var(--primary), var(--primary-light));
      }

      .site-header {
        background: #fff;
        border-bottom: 1px solid var(--line);
      }

      .site-header-inner,
      .site-nav-inner,
      .shell-main-inner,
      .site-footer-inner {
        width: min(1280px, calc(100% - 48px));
        margin: 0 auto;
      }

      .site-header-inner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 24px;
        padding: 14px 0;
      }

      .brand {
        display: flex;
        align-items: center;
        gap: 14px;
        text-decoration: none;
      }

      .brand-mark {
        width: 40px;
        height: 40px;
        flex: 0 0 auto;
      }

      .brand-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--primary);
        line-height: 1.1;
        letter-spacing: 0.02em;
      }

      .header-utilities {
        display: flex;
        align-items: center;
        justify-content: flex-end;
      }

      .header-actions {
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .site-nav {
        background: var(--primary);
      }

      .site-nav-inner {
        display: flex;
        align-items: center;
        gap: 0;
        flex-wrap: wrap;
      }

      .site-nav a {
        display: inline-flex;
        align-items: center;
        padding: 12px 18px;
        color: rgba(255, 255, 255, 0.85);
        text-decoration: none;
        font-weight: 600;
        font-size: 0.95rem;
        border-bottom: 3px solid transparent;
        transition: background-color 140ms ease, color 140ms ease, border-color 140ms ease;
      }

      .site-nav a:hover {
        background: rgba(255, 255, 255, 0.1);
        color: #fff;
      }

      .site-nav a.active {
        border-bottom-color: var(--accent-gold);
        color: #fff;
        background: rgba(255, 255, 255, 0.08);
      }

      .shell-main {
        min-height: calc(100vh - 220px);
        padding: 32px 0 48px;
        background: var(--bg);
      }

      .shell-main-inner {
        display: block;
      }

      .site-footer {
        margin-top: 32px;
        background: linear-gradient(to right, var(--primary), var(--primary-light));
        color: #fff;
        border-top: 1px solid rgba(255, 255, 255, 0.14);
      }

      .site-footer-inner {
        display: block;
        padding: 24px 0 28px;
      }

      .footer-title {
        font-size: 1.05rem;
        font-weight: 700;
      }

      .footer-copy {
        margin-top: 4px;
        color: rgba(255, 255, 255, 0.84);
        font-size: 0.92rem;
      }

      @media (max-width: 980px) {
        .site-header-inner {
          flex-direction: column;
          align-items: stretch;
        }

        .brand {
          min-width: 0;
        }

        .header-actions {
          justify-content: flex-start;
        }
      }

      @media (max-width: 760px) {
        .site-header-inner,
        .site-nav-inner,
        .shell-main-inner,
        .site-footer-inner {
          width: min(1280px, calc(100% - 28px));
        }

        .toolbar-title {
          font-size: 1.45rem;
        }

        .toolbar-subtitle {
          font-size: 0.94rem;
        }

        .site-nav a {
          padding: 12px 10px;
        }

        .shell-main {
          padding: 20px 0 36px;
        }

        .site-footer-inner {
          grid-template-columns: 1fr;
        }
      }
    `
  ]
})
export class ShellComponent {
  protected readonly auth = inject(AuthService);
  protected readonly authEnabled = environment.authEnabled;
  protected readonly tenantId = computed(() => 'cdc.onmicrosoft.com');
}
