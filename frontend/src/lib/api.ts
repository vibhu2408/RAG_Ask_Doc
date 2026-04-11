import { AskResponse, DocumentRecord, IngestUrlPayload } from "@/types/api";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let message = "Something went wrong while talking to the backend.";

    try {
      const data = (await response.json()) as { detail?: string };
      if (data.detail) {
        message = data.detail;
      }
    } catch {
      message = response.statusText || message;
    }

    throw new Error(message);
  }

  return (await response.json()) as T;
}

export async function getDocuments(): Promise<DocumentRecord[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/documents`, {
    cache: "no-store"
  });

  return parseResponse<DocumentRecord[]>(response);
}

export async function uploadDocument(file: File): Promise<DocumentRecord> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/v1/documents/upload`, {
    method: "POST",
    body: formData
  });

  return parseResponse<DocumentRecord>(response);
}

export async function ingestUrl(payload: IngestUrlPayload): Promise<DocumentRecord> {
  const response = await fetch(`${API_BASE_URL}/api/v1/documents/ingest-url`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });

  return parseResponse<DocumentRecord>(response);
}

export async function askQuestion(input: {
  question: string;
  document_ids?: number[];
}): Promise<AskResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/chat/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(input)
  });

  return parseResponse<AskResponse>(response);
}
