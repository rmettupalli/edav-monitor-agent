import { Routes } from '@angular/router';

export const monitoringRoutes: Routes = [
  {
    path: 'summary',
    loadComponent: () => import('@app/features/monitoring/pages/summary.page').then((m) => m.SummaryPageComponent),
  },
  {
    path: 'dashboard',
    loadComponent: () => import('@app/features/monitoring/pages/dashboard.page').then((m) => m.DashboardPageComponent),
  },
  {
    path: 'findings',
    loadComponent: () => import('@app/features/monitoring/pages/findings.page').then((m) => m.FindingsPageComponent),
  },
  {
    path: 'findings/:findingId',
    loadComponent: () => import('@app/features/monitoring/pages/finding-detail.page').then((m) => m.FindingDetailPageComponent),
  },
  {
    path: 'runs',
    loadComponent: () => import('@app/features/monitoring/pages/runs.page').then((m) => m.RunsPageComponent),
  },
  {
    path: 'settings/scope',
    loadComponent: () => import('@app/features/monitoring/settings/scope.page').then((m) => m.ScopePageComponent),
  },
  {
    path: 'settings/suppressions',
    loadComponent: () => import('@app/features/monitoring/settings/suppressions.page').then((m) => m.SuppressionsPageComponent),
  },
];
