import { inject } from '@angular/core';
import { CanActivateChildFn, CanActivateFn, Router, UrlTree } from '@angular/router';

import { AuthService } from '@app/core/auth/auth.service';
import { environment } from '@env/environment';

function requireLogin(url?: string): true | UrlTree {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (!environment.authEnabled) {
    return true;
  }

  if (authService.isLoggedIn()) {
    return true;
  }

  authService.login(url);
  return router.parseUrl('/auth');
}

export const authGuard: CanActivateFn = (_route, state) => requireLogin(state.url);
export const authChildGuard: CanActivateChildFn = (_route, state) => requireLogin(state.url);

export const roleGuard: CanActivateFn = (route) => {
  const authService = inject(AuthService);
  const router = inject(Router);
  const requiredRoles = (route.data['requiredRoles'] as string[] | undefined) ?? [];

  if (!environment.authEnabled) {
    return true;
  }

  if (!requiredRoles.length || requiredRoles.some((role) => authService.hasRole(role))) {
    return true;
  }

  return router.parseUrl('/dashboard');
};
