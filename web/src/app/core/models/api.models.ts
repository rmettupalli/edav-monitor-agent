export interface ApiListResponse<T> {
  items: T[];
  count: number;
  total?: number;
}

export interface ApiPageRequest {
  page?: number;
  pageSize?: number;
}
