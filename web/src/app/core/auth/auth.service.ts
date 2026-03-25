import { Injectable, computed, signal } from '@angular/core';
import { AccountInfo, AuthenticationResult } from '@azure/msal-browser';
import { MsalService } from '@azure/msal-angular';

import { environment } from '@env/environment';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private readonly accountSignal = signal<AccountInfo | null>(
    this.msalService.instance.getActiveAccount() ?? this.msalService.instance.getAllAccounts()[0] ?? null
  );
  private readonly rolesSignal = signal<string[]>(this.extractRoles());

  readonly account = computed(() => this.accountSignal());
  readonly roles = computed(() => this.rolesSignal());
  readonly displayName = computed(() => {
    if (!environment.authEnabled) {
      return environment.devUser.displayName;
    }
    const account = this.accountSignal();
    return account?.name || account?.username || 'User';
  });

  constructor(private readonly msalService: MsalService) {
    this.syncAccount();
  }

  login(url?: string): void {
    if (!environment.authEnabled) {
      return;
    }
    void this.msalService.loginRedirect({
      scopes: [environment.azure.apiScope],
      redirectStartPage: url || environment.azure.redirectUri
    });
  }

  logout(): void {
    if (!environment.authEnabled) {
      return;
    }
    void this.msalService.logoutRedirect({
      postLogoutRedirectUri: environment.azure.postLogoutRedirectUri
    });
  }

  isLoggedIn(): boolean {
    if (!environment.authEnabled) {
      return true;
    }
    return this.msalService.instance.getAllAccounts().length > 0;
  }

  hasRole(role: string): boolean {
    return this.rolesSignal().includes(role);
  }

  getPrimaryRole(): string {
    return this.rolesSignal()[0] || 'Monitor.Reader';
  }

  syncAccount(): void {
    if (!environment.authEnabled) {
      this.accountSignal.set(null);
      this.rolesSignal.set(environment.devUser.roles.slice());
      return;
    }

    const account = this.msalService.instance.getActiveAccount() ?? this.msalService.instance.getAllAccounts()[0] ?? null;

    if (account && !this.msalService.instance.getActiveAccount()) {
      this.msalService.instance.setActiveAccount(account);
    }

    this.accountSignal.set(account);
    this.rolesSignal.set(this.extractRoles(account));
  }

  handleLoginResult(result: AuthenticationResult | null): void {
    if (!environment.authEnabled) {
      this.syncAccount();
      return;
    }
    if (result?.account) {
      this.msalService.instance.setActiveAccount(result.account);
    }
    this.syncAccount();
  }

  private extractRoles(account = this.msalService.instance.getActiveAccount() ?? this.msalService.instance.getAllAccounts()[0] ?? null): string[] {
    if (!environment.authEnabled) {
      return environment.devUser.roles.slice();
    }
    return ((account?.idTokenClaims?.['roles'] as string[] | undefined) ?? []).slice();
  }
}
