"use client";

import { createContext, useContext, useEffect, useState } from "react";

type ThemeMode = "light" | "dark";

type PreferencesContextValue = {
  avatar: string | null;
  phone: string;
  theme: ThemeMode;
  setAvatar: (avatar: string | null) => void;
  setPhone: (phone: string) => void;
  setTheme: (theme: ThemeMode) => void;
};

const STORAGE_KEYS = {
  avatar: "user_profile_avatar",
  phone: "user_phone",
  theme: "app_theme"
} as const;

const PreferencesContext = createContext<PreferencesContextValue | null>(null);

export function PreferencesProvider({
  children
}: {
  children: React.ReactNode;
}) {
  const [theme, setTheme] = useState<ThemeMode>("light");
  const [phone, setPhone] = useState("");
  const [avatar, setAvatar] = useState<string | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    const storedTheme = window.localStorage.getItem(STORAGE_KEYS.theme);
    const storedPhone = window.localStorage.getItem(STORAGE_KEYS.phone);
    const storedAvatar = window.localStorage.getItem(STORAGE_KEYS.avatar);

    if (storedTheme === "light" || storedTheme === "dark") {
      setTheme(storedTheme);
    }

    if (storedPhone) {
      setPhone(storedPhone);
    }

    if (storedAvatar) {
      setAvatar(storedAvatar);
    }

    setIsReady(true);
  }, []);

  useEffect(() => {
    if (!isReady) {
      return;
    }

    window.localStorage.setItem(STORAGE_KEYS.theme, theme);
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
  }, [isReady, theme]);

  useEffect(() => {
    if (!isReady) {
      return;
    }

    window.localStorage.setItem(STORAGE_KEYS.phone, phone);
  }, [isReady, phone]);

  useEffect(() => {
    if (!isReady) {
      return;
    }

    if (avatar) {
      window.localStorage.setItem(STORAGE_KEYS.avatar, avatar);
      return;
    }

    window.localStorage.removeItem(STORAGE_KEYS.avatar);
  }, [avatar, isReady]);

  return (
    <PreferencesContext.Provider
      value={{
        avatar,
        phone,
        theme,
        setAvatar,
        setPhone,
        setTheme
      }}
    >
      {children}
    </PreferencesContext.Provider>
  );
}

export function usePreferences() {
  const context = useContext(PreferencesContext);

  if (!context) {
    throw new Error("usePreferences must be used inside PreferencesProvider.");
  }

  return context;
}
