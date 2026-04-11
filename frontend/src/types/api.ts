export type DocumentRecord = {
  id: number;
  source_type: string;
  title: string;
  source_path: string;
  status: string;
  chunk_count: number;
  summary?: string | null;
  created_at: string;
};

export type AskSource = {
  document_id?: number | null;
  title?: string | null;
  chunk_id?: string | null;
  score?: number | null;
  content: string;
};

export type AskResponse = {
  answer: string;
  sources: AskSource[];
};

export type IngestUrlPayload = {
  url: string;
  title?: string;
};
