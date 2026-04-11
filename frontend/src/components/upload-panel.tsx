"use client";

import { FormEvent, useState } from "react";
import { ingestUrl, uploadDocument } from "@/lib/api";
import { DocumentRecord } from "@/types/api";

type UploadPanelProps = {
  onDocumentCreated: (document: DocumentRecord) => void;
};

export function UploadPanel({ onDocumentCreated }: UploadPanelProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [url, setUrl] = useState("");
  const [title, setTitle] = useState("");
  const [fileMessage, setFileMessage] = useState<string | null>(null);
  const [urlMessage, setUrlMessage] = useState<string | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const [urlError, setUrlError] = useState<string | null>(null);
  const [uploadingFile, setUploadingFile] = useState(false);
  const [uploadingUrl, setUploadingUrl] = useState(false);

  async function handleFileUpload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedFile) {
      setFileError("Choose a PDF, TXT, or MD file first.");
      return;
    }

    try {
      setUploadingFile(true);
      setFileError(null);
      setFileMessage(null);
      const document = await uploadDocument(selectedFile);
      onDocumentCreated(document);
      setFileMessage(`Indexed ${document.title} successfully.`);
      setSelectedFile(null);
      event.currentTarget.reset();
    } catch (error) {
      setFileError(error instanceof Error ? error.message : "Upload failed.");
    } finally {
      setUploadingFile(false);
    }
  }

  async function handleUrlIngest(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    try {
      setUploadingUrl(true);
      setUrlError(null);
      setUrlMessage(null);
      const document = await ingestUrl({
        url,
        title: title || undefined
      });
      onDocumentCreated(document);
      setUrlMessage(`Indexed ${document.title} successfully.`);
      setUrl("");
      setTitle("");
    } catch (error) {
      setUrlError(error instanceof Error ? error.message : "URL ingestion failed.");
    } finally {
      setUploadingUrl(false);
    }
  }

  return (
    <div className="stack">
      <section className="panel">
        <div className="panel-header">
          <div>
            <span className="eyebrow">File ingestion</span>
            <h3 className="panel-title">Upload knowledge assets</h3>
          </div>
        </div>

        <form onSubmit={handleFileUpload}>
          <div className="field">
            <label htmlFor="file-upload">Document file</label>
            <input
              id="file-upload"
              className="input"
              type="file"
              accept=".pdf,.txt,.md"
              onChange={(event) =>
                setSelectedFile(event.target.files?.[0] ?? null)
              }
            />
          </div>

          <div className="actions">
            <button className="button button-primary" disabled={uploadingFile} type="submit">
              {uploadingFile ? "Indexing file..." : "Upload and index"}
            </button>
          </div>

          {fileMessage ? <div className="feedback success">{fileMessage}</div> : null}
          {fileError ? <div className="feedback error">{fileError}</div> : null}
        </form>
      </section>

      <section className="panel">
        <div className="panel-header">
          <div>
            <span className="eyebrow">Web ingestion</span>
            <h3 className="panel-title">Pull in a live web page</h3>
          </div>
        </div>

        <form onSubmit={handleUrlIngest}>
          <div className="grid-two">
            <div className="field">
              <label htmlFor="page-url">Page URL</label>
              <input
                id="page-url"
                className="input"
                placeholder="https://example.com/knowledge-base"
                value={url}
                onChange={(event) => setUrl(event.target.value)}
              />
            </div>
            <div className="field">
              <label htmlFor="page-title">Optional title override</label>
              <input
                id="page-title"
                className="input"
                placeholder="Customer policy page"
                value={title}
                onChange={(event) => setTitle(event.target.value)}
              />
            </div>
          </div>

          <div className="actions">
            <button className="button button-primary" disabled={uploadingUrl} type="submit">
              {uploadingUrl ? "Ingesting URL..." : "Ingest web page"}
            </button>
          </div>

          {urlMessage ? <div className="feedback success">{urlMessage}</div> : null}
          {urlError ? <div className="feedback error">{urlError}</div> : null}
        </form>
      </section>
    </div>
  );
}
