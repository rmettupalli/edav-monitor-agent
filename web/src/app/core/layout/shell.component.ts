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
        <a class="brand" href="https://edav.cdc.gov/" target="_blank" rel="noreferrer">
          <img class="brand-mark" src="assets/brand/edav-mark.svg" alt="EDAV logo" />
          <div>
            <div class="brand-title">EDAV</div>
            <div class="brand-subtitle">Enterprise Data and Analytics Visualization</div>
          </div>
        </a>

        <div class="header-utilities">
          <div class="toolbar-copy">
            <div class="toolbar-title">EDAV Resource Monitor</div>
            <div class="toolbar-subtitle">Azure resource monitoring workspace for read-only visibility into private endpoint connection health</div>
          </div>
          <div class="header-actions">
            <button mat-stroked-button color="primary" (click)="auth.logout()" *ngIf="authEnabled">
              Sign out
            </button>
          </div>
        </div>
      </div>

      <nav class="site-nav">
        <div class="site-nav-inner">
          <a routerLink="/summary" routerLinkActive="active">Summary</a>
          <a routerLink="/dashboard" routerLinkActive="active" [routerLinkActiveOptions]="{ exact: true }">Dashboard</a>
          <a routerLink="/findings" routerLinkActive="active">Findings</a>
          <a routerLink="/runs" routerLinkActive="active">Runs</a>
          <a routerLink="/settings/scope" routerLinkActive="active">Scope</a>
          <a routerLink="/settings/suppressions" routerLinkActive="active">Suppressions</a>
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
        align-items: flex-start;
        justify-content: space-between;
        gap: 24px;
        padding: 22px 0 16px;
      }

      .brand {
        display: flex;
        align-items: center;
        gap: 16px;
        min-width: 280px;
        text-decoration: none;
      }

      .brand-mark {
        width: 52px;
        height: 52px;
        flex: 0 0 auto;
      }

      .brand-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: var(--primary);
        line-height: 1.1;
        letter-spacing: 0.02em;
      }

      .brand-subtitle {
        color: var(--muted);
        font-size: 0.88rem;
        line-height: 1.25;
        margin-top: 4px;
      }

      .header-utilities {
        display: grid;
        gap: 10px;
        min-width: 0;
        flex: 1 1 auto;
      }

      .toolbar-copy {
        display: grid;
        gap: 6px;
        min-width: 0;
      }

      .toolbar-title {
        font-family: 'Merriweather Web', Georgia, serif;
        font-size: 1.8rem;
        font-weight: 700;
        color: var(--primary-dark);
        line-height: 1.1;
      }

      .toolbar-subtitle {
        color: var(--muted);
        font-size: 0.98rem;
        line-height: 1.35;
        max-width: 60ch;
      }

      .header-actions {
        display: flex;
        align-items: center;
        justify-content: flex-end;
        gap: 12px;
        flex-wrap: wrap;
      }

      .site-nav {
        border-top: 1px solid var(--line);
        background: #fff;
      }

      .site-nav-inner {
        display: flex;
        align-items: center;
        gap: 4px;
        flex-wrap: wrap;
      }

      .site-nav a {
        display: inline-flex;
        align-items: center;
        padding: 14px 16px;
        color: var(--primary);
        text-decoration: none;
        font-weight: 700;
        border-bottom: 4px solid transparent;
        transition: background-color 140ms ease, border-color 140ms ease;
      }

      .site-nav a:hover {
        background: #f7f9fa;
      }

      .site-nav a.active {
        border-bottom-color: var(--primary);
        color: var(--primary-dark);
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
