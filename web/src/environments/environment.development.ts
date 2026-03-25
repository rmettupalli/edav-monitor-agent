export const environment = {
  production: false,
  apiBaseUrl: '/api/v1',
  authEnabled: false,
  devUser: {
    displayName: 'EDAV Developer',
    roles: ['Monitor.Reader', 'Monitor.Operator', 'Monitor.Admin']
  },
  azure: {
    tenantId: 'cdc.onmicrosoft.com',
    clientId: '00000000-0000-0000-0000-000000000000',
    apiScope: 'api://edav-monitor-api/access_as_user',
    redirectUri: '/',
    postLogoutRedirectUri: '/'
  }
};
