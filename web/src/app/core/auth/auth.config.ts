import { InteractionType, RedirectRequest } from '@azure/msal-browser';
import {
  MsalGuardConfiguration,
  MsalInterceptorConfiguration
} from '@azure/msal-angular';
import { IPublicClientApplication, LogLevel, PublicClientApplication } from '@azure/msal-browser';
import { environment } from '@env/environment';

function appOrigin(): string {
  return typeof window === 'undefined' ? 'http://localhost:4200' : window.location.origin;
}

export function msalInstanceFactory(): IPublicClientApplication {
  return new PublicClientApplication({
    auth: {
      clientId: environment.azure.clientId,
      authority: `https://login.microsoftonline.com/${environment.azure.tenantId}`,
      redirectUri: appOrigin(),
      postLogoutRedirectUri: environment.azure.postLogoutRedirectUri,
      navigateToLoginRequestUrl: false
    },
    cache: {
      cacheLocation: 'sessionStorage',
      storeAuthStateInCookie: false
    },
    system: {
      loggerOptions: {
        logLevel: LogLevel.Warning
      }
    }
  });
}

export function msalGuardConfigFactory(): MsalGuardConfiguration {
  const authRequest: RedirectRequest = {
    scopes: [environment.azure.apiScope]
  };

  return {
    interactionType: InteractionType.Redirect,
    authRequest
  };
}

export function msalInterceptorConfigFactory(): MsalInterceptorConfiguration {
  return {
    interactionType: InteractionType.Redirect,
    protectedResourceMap: environment.authEnabled
      ? new Map([[environment.apiBaseUrl, [environment.azure.apiScope]]])
      : new Map()
  };
}
