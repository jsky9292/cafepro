// API 응답 타입 정의

export interface Cafe {
  id: number;
  name: string;
  description?: string;
  url?: string;
  category?: string;
  is_active: boolean;
  total_members: number;
  daily_visitors: number;
  created_at: string;
  updated_at?: string;
}

export enum KeywordType {
  CORE = 'core',
  LONGTAIL = 'longtail',
  SEASONAL = 'seasonal',
  TRENDING = 'trending',
}

export interface Keyword {
  id: number;
  cafe_id: number;
  keyword: string;
  keyword_type: KeywordType;
  search_volume: number;
  competition: number;
  priority: number;
  is_active: boolean;
  used_count: number;
  last_used_at?: string;
  created_at: string;
  updated_at?: string;
}

export enum ContentType {
  GUIDE = 'guide',
  REVIEW = 'review',
  COMPARISON = 'comparison',
  QNA = 'qna',
  NEWS = 'news',
}

export enum ContentStatus {
  DRAFT = 'draft',
  READY = 'ready',
  PUBLISHED = 'published',
  ARCHIVED = 'archived',
}

export interface Content {
  id: number;
  cafe_id: number;
  keyword_id?: number;
  template_id?: number;
  title: string;
  content: string;
  content_type: ContentType;
  status: ContentStatus;
  quality_score: number;
  character_count: number;
  keyword_density: number;
  views: number;
  likes: number;
  comments: number;
  published_at?: string;
  published_url?: string;
  created_at: string;
  updated_at?: string;
}

export interface Template {
  id: number;
  name: string;
  description?: string;
  system_prompt: string;
  user_prompt_template: string;
  example_output?: string;
  is_active: boolean;
  used_count: number;
  created_at: string;
  updated_at?: string;
}

export enum ScheduleStatus {
  PENDING = 'pending',
  READY = 'ready',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
}

export interface Schedule {
  id: number;
  cafe_id: number;
  content_id?: number;
  scheduled_time: string;
  status: ScheduleStatus;
  executed_at?: string;
  error_message?: string;
  is_manual: boolean;
  created_at: string;
  updated_at?: string;
}

// 요청 타입
export interface ContentGenerateRequest {
  cafe_id: number;
  keyword_id?: number;
  keyword_text?: string;
  template_id?: number;
  content_type: ContentType;
  additional_instructions?: string;
}

// 통계 타입
export interface ContentStats {
  total_contents: number;
  status_distribution: Record<string, number>;
  type_distribution: Record<string, number>;
  avg_quality_score: number;
  total_views: number;
}

export interface KeywordStats {
  total_keywords: number;
  total_used: number;
  avg_priority: number;
  type_distribution: Record<string, number>;
}

export interface ScheduleStats {
  total_schedules: number;
  status_distribution: Record<string, number>;
  upcoming_count: number;
}
