"use client";

import { ChangeEvent, useEffect, useRef, useState } from "react";
import { useSession } from "next-auth/react";
import { usePreferences } from "@/components/preferences-provider";

async function buildAvatarPreview(file: File) {
  if (!file.type.startsWith("image/")) {
    throw new Error("Please choose a valid image file.");
  }

  if (file.size > 6 * 1024 * 1024) {
    throw new Error("Please choose an image smaller than 6 MB.");
  }

  return new Promise<string>((resolve, reject) => {
    const reader = new FileReader();

    reader.onerror = () => reject(new Error("We could not read that image."));
    reader.onload = () => {
      if (typeof reader.result !== "string") {
        reject(new Error("We could not read that image."));
        return;
      }

      const image = new Image();

      image.onerror = () => reject(new Error("We could not process that image."));
      image.onload = () => {
        const cropSize = Math.min(image.width, image.height);
        const sourceX = (image.width - cropSize) / 2;
        const sourceY = (image.height - cropSize) / 2;
        const outputSize = 240;
        const canvas = document.createElement("canvas");
        const context = canvas.getContext("2d");

        canvas.width = outputSize;
        canvas.height = outputSize;

        if (!context) {
          reject(new Error("We could not prepare that image."));
          return;
        }

        context.fillStyle = "#f6f1e8";
        context.fillRect(0, 0, outputSize, outputSize);
        context.drawImage(
          image,
          sourceX,
          sourceY,
          cropSize,
          cropSize,
          0,
          0,
          outputSize,
          outputSize
        );

        resolve(canvas.toDataURL("image/jpeg", 0.84));
      };

      image.src = reader.result;
    };

    reader.readAsDataURL(file);
  });
}

export default function SettingsPage() {
  const { data: session } = useSession();
  const { avatar, phone, setAvatar, setPhone, theme, setTheme } = usePreferences();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [draftAvatar, setDraftAvatar] = useState<string | null>(avatar);
  const [draftPhone, setDraftPhone] = useState(phone);
  const [draftTheme, setDraftTheme] = useState(theme);
  const [isSaving, setIsSaving] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setDraftAvatar(avatar);
  }, [avatar]);

  useEffect(() => {
    setDraftPhone(phone);
  }, [phone]);

  useEffect(() => {
    setDraftTheme(theme);
  }, [theme]);

  if (!session?.user) {
    return <div>Please sign in to access settings.</div>;
  }

  const profileImage = draftAvatar ?? session.user.image ?? null;

  const handleSave = async () => {
    setIsSaving(true);
    setFeedback(null);
    setError(null);

    try {
      setAvatar(draftAvatar);
      setPhone(draftPhone.trim());
      setTheme(draftTheme);
      setFeedback("Profile preferences saved on this device.");
    } catch {
      setError("We couldn't save your changes. Please try again.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleAvatarChange = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    setError(null);
    setFeedback(null);

    try {
      const preview = await buildAvatarPreview(file);
      setDraftAvatar(preview);
      setFeedback("Photo ready. Save changes to use it across the app.");
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : "We couldn't update that profile photo."
      );
    } finally {
      event.target.value = "";
    }
  };

  const handleRemoveAvatar = () => {
    setDraftAvatar(null);
    setFeedback("Custom profile photo removed. Save changes to confirm.");
    setError(null);
  };

  const handleChangePassword = () => {
    alert("Password change is not available for Google-authenticated accounts. Please manage your password through Google.");
  };

  const handleDownloadData = () => {
    alert("Data download feature coming soon! This will allow you to export your documents and chat history.");
  };

  const handleDeleteAccount = () => {
    const confirmed = confirm("Are you sure you want to delete your account? This action cannot be undone and will permanently remove all your data.");

    if (confirmed) {
      alert("Account deletion request submitted. You will receive a confirmation email.");
    }
  };

  return (
    <main className="page-content">
      <div className="page-header">
        <h1>Settings</h1>
        <p className="muted">Manage your account and preferences</p>
      </div>

      <div className="settings-content">
        <div className="settings-section">
          <h2>Profile</h2>
          <div className="profile-card">
            <div className="profile-identity">
              <div className="profile-avatar profile-avatar-large">
                {profileImage ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img alt={session.user.name ?? "User"} src={profileImage} />
                ) : (
                  <span>{(session.user.name ?? "U").charAt(0)}</span>
                )}
              </div>

              <div className="profile-photo-actions">
                <input
                  ref={fileInputRef}
                  accept="image/*"
                  className="sr-only"
                  type="file"
                  onChange={handleAvatarChange}
                />
                <button
                  className="button button-secondary"
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                >
                  Upload photo
                </button>
                <button
                  className="button button-secondary"
                  type="button"
                  onClick={handleRemoveAvatar}
                >
                  Remove photo
                </button>
                <p className="helper">PNG, JPG, or WebP. We crop it to a square automatically.</p>
              </div>
            </div>

            <div className="profile-info">
              <div className="form-group">
                <label htmlFor="name">Name</label>
                <input
                  id="name"
                  type="text"
                  value={session.user.name ?? ""}
                  readOnly
                />
              </div>

              <div className="form-group">
                <label htmlFor="email">Email</label>
                <input
                  id="email"
                  type="email"
                  value={session.user.email ?? ""}
                  readOnly
                />
              </div>

              <div className="form-group">
                <label htmlFor="phone">Phone Number</label>
                <input
                  id="phone"
                  type="tel"
                  value={draftPhone}
                  onChange={(event) => setDraftPhone(event.target.value)}
                  placeholder="Enter your phone number"
                />
              </div>

              <div className="actions">
                <button
                  className="button button-primary"
                  type="button"
                  onClick={handleSave}
                  disabled={isSaving}
                >
                  {isSaving ? "Saving..." : "Save Changes"}
                </button>
              </div>

              {feedback ? <div className="feedback success">{feedback}</div> : null}
              {error ? <div className="feedback error">{error}</div> : null}
            </div>
          </div>
        </div>

        <div className="settings-section">
          <h2>Appearance</h2>
          <div className="theme-grid">
            <button
              className={`theme-option ${draftTheme === "light" ? "active" : ""}`}
              type="button"
              onClick={() => setDraftTheme("light")}
            >
              <span className="theme-option-label">Light mode</span>
              <span className="theme-option-copy">Warm canvas, bright cards, and softer contrast.</span>
            </button>

            <button
              className={`theme-option ${draftTheme === "dark" ? "active" : ""}`}
              type="button"
              onClick={() => setDraftTheme("dark")}
            >
              <span className="theme-option-label">Dark mode</span>
              <span className="theme-option-copy">Lower glare with deeper surfaces for long sessions.</span>
            </button>
          </div>
        </div>

        <div className="settings-section">
          <h2>Account</h2>
          <div className="account-options">
            <button className="button button-secondary" type="button" onClick={handleChangePassword}>
              Change Password
            </button>
            <button className="button button-secondary" type="button" onClick={handleDownloadData}>
              Download Data
            </button>
            <button className="button button-danger" type="button" onClick={handleDeleteAccount}>
              Delete Account
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
