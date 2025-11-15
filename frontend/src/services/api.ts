import axios from 'axios';
import type {
  Cafe,
  Keyword,
  Content,
  Template,
  Schedule,
  ContentGenerateRequest,
  ContentStats,
  KeywordStats,
  ScheduleStats,
} from '@/types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Cafes API
export const cafesApi = {
  list: () => api.get<Cafe[]>('/cafes/'),
  get: (id: number) => api.get<Cafe>(`/cafes/${id}`),
  create: (data: Partial<Cafe>) => api.post<Cafe>('/cafes/', data),
  update: (id: number, data: Partial<Cafe>) => api.put<Cafe>(`/cafes/${id}`, data),
  delete: (id: number) => api.delete(`/cafes/${id}`),
};

// Keywords API
export const keywordsApi = {
  list: (params?: { cafe_id?: number; is_active?: boolean }) =>
    api.get<Keyword[]>('/keywords/', { params }),
  get: (id: number) => api.get<Keyword>(`/keywords/${id}`),
  create: (data: Partial<Keyword>) => api.post<Keyword>('/keywords/', data),
  update: (id: number, data: Partial<Keyword>) => api.put<Keyword>(`/keywords/${id}`, data),
  delete: (id: number) => api.delete(`/keywords/${id}`),
  stats: (cafeId: number) => api.get<KeywordStats>(`/keywords/cafe/${cafeId}/stats`),
  next: (cafeId: number) => api.get<Keyword>(`/keywords/cafe/${cafeId}/next`),
  underused: (cafeId: number, limit = 10) =>
    api.get<Keyword[]>(`/keywords/cafe/${cafeId}/underused`, { params: { limit } }),
  trending: (cafeId: number, limit = 10) =>
    api.get<Keyword[]>(`/keywords/cafe/${cafeId}/trending`, { params: { limit } }),
};

// Contents API
export const contentsApi = {
  list: (params?: { cafe_id?: number; status?: string }) =>
    api.get<Content[]>('/contents/', { params }),
  get: (id: number) => api.get<Content>(`/contents/${id}`),
  create: (data: Partial<Content>) => api.post<Content>('/contents/', data),
  generate: (data: ContentGenerateRequest) => api.post<Content>('/contents/generate', data),
  update: (id: number, data: Partial<Content>) => api.put<Content>(`/contents/${id}`, data),
  delete: (id: number) => api.delete(`/contents/${id}`),
  stats: (cafeId: number) => api.get<ContentStats>(`/contents/cafe/${cafeId}/stats`),
};

// Templates API
export const templatesApi = {
  listDefaults: () => api.get('/templates/defaults'),
  list: (params?: { is_active?: boolean }) => api.get<Template[]>('/templates/', { params }),
  get: (id: number) => api.get<Template>(`/templates/${id}`),
  create: (data: Partial<Template>) => api.post<Template>('/templates/', data),
  update: (id: number, data: Partial<Template>) => api.put<Template>(`/templates/${id}`, data),
  delete: (id: number) => api.delete(`/templates/${id}`),
};

// Schedules API
export const schedulesApi = {
  list: (params?: { cafe_id?: number; status?: string }) =>
    api.get<Schedule[]>('/schedules/', { params }),
  upcoming: (params?: { cafe_id?: number; limit?: number }) =>
    api.get<Schedule[]>('/schedules/upcoming', { params }),
  get: (id: number) => api.get<Schedule>(`/schedules/${id}`),
  create: (data: Partial<Schedule>) => api.post<Schedule>('/schedules/', data),
  update: (id: number, data: Partial<Schedule>) => api.put<Schedule>(`/schedules/${id}`, data),
  delete: (id: number) => api.delete(`/schedules/${id}`),
  stats: (cafeId: number) => api.get<ScheduleStats>(`/schedules/cafe/${cafeId}/stats`),
};

export default api;
