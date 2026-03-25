import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { ApiListResponse } from '@app/core/models/api.models';
import { MonitorRun } from '@app/core/models/monitoring.models';
import { BaseApiService } from '@app/core/services/base-api.service';

@Injectable({
  providedIn: 'root'
})
export class RunsService extends BaseApiService {
  constructor(http: HttpClient) {
    super(http);
  }

  listRuns(): Observable<ApiListResponse<MonitorRun>> {
    return this.get<ApiListResponse<MonitorRun>>('/runs');
  }

  getRun(runId: string): Observable<MonitorRun> {
    return this.get<MonitorRun>(`/runs/${runId}`);
  }

  triggerRun(): Observable<MonitorRun> {
    return this.post<MonitorRun>('/runs', { trigger_type: 'manual' });
  }
}
