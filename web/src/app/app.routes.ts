import { Routes } from '@angular/router';
import { MsalRedirectComponent } from '@azure/msal-angular';

import { authChildGuard, authGuard, roleGuard } from '@app/core/auth/auth.guard';
import { ShellComponent } from '@app/core/layout/shell.component';
import { monitoringRoutes } from '@app/features/monitoring/monitoring.routes';
import { environment } from '@env/environment';

export const appRoutes: Routes = [
  ...(environment.authEnabled
    ? [
        {
          path: 'auth',
          component: MsalRedirectComponent
        }
      ]
    : [{ path: 'auth', pathMatch: 'full' as const, redirectTo: 'dashboard' }]),
  {
    path: '',
    component: ShellComponent,
    canActivateChild: [authChildGuard],
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'dashboard' },
      ...monitoringRoutes,
      {
        path: 'settings/scope',
        canActivate: [roleGuard],
        data: { requiredRoles: ['Monitor.Admin', 'Monitor.Operator'] },
        loadComponent: () => import('@app/features/monitoring/settings/scope.page').then((m) => m.ScopePageComponent)
      },
      {
        path: 'settings/suppressions',
        canActivate: [roleGuard],
        data: { requiredRoles: ['Monitor.Admin', 'Monitor.Operator'] },
        loadComponent: () =>
          import('@app/features/monitoring/settings/suppressions.page').then((m) => m.SuppressionsPageComponent)
      }
    ]
  },
  { path: '**', redirectTo: 'dashboard' }
];
