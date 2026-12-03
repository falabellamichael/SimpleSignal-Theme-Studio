export interface UISectionColor {
  id: string;
  name: string;
  description: string;
  category: 'core' | 'bars' | 'editor' | 'tabs' | 'terminal' | 'chat';
  defaultValue: string;
}

export interface TokenRule {
  scope: string | string[];
  settings: {
    foreground?: string;
    fontStyle?: string;
  };
}

export interface SyntaxScopeItem {
  id: string;
  name: string;
  description: string;
  scopes: string[];
  defaultColor: string;
}

export interface ThemePreset {
  id: string;
  name: string;
  /** Decorative label only; never part of the persisted profile name. */
  icon?: string;
  description: string;
  author?: string;
  type: 'dark' | 'light';
  accentColor: string;
  colors: Record<string, string>;
  /** Optional workbench colors outside the Studio's editable palette. */
  colorOverrides?: Readonly<Record<string, string>>;
  tokenColors: TokenRule[];
}

export type PaletteSyntaxRole = 'keywords' | 'functions' | 'strings' | 'variables' | 'properties'
  | 'types' | 'comments' | 'numbers' | 'operators' | 'tags';

export interface StudioPalette {
  id: string;
  name: string;
  icon: string;
  description: string;
  type: ThemePreset['type'];
  ink: string;
  muted: string;
  faint: string;
  accent: string;
  badge: string;
  badgeText: string;
  canvas: string;
  chrome: string;
  raised: string;
  bubble: string;
  input: string;
  border: string;
  popup: string;
  selection: string;
  panel: string;
  syntax: Record<PaletteSyntaxRole, string>;
}

export interface ThemeProfile {
  id: string;
  name: string;
  createdAt: number;
  updatedAt: number;
  type: 'dark' | 'light';
  colors: Record<string, string>;
  tokenColors: TokenRule[];
}

export interface StudioState {
  currentProfileName: string;
  isModified: boolean;
  colors: Record<string, string>;
  syntaxColors: Record<string, string>;
  activeTab: 'ui' | 'syntax' | 'presets' | 'profiles' | 'export';
  searchFilter: string;
  categoryFilter: string;
  liveApply: boolean;
}
