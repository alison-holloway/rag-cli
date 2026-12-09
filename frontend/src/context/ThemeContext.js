import { createContext, useContext } from 'react';

/**
 * Theme context and its consumer hook.
 *
 * Kept separate from ThemeProvider.jsx so that the provider module only
 * exports components, which is what react-refresh needs for reliable HMR.
 */
export const ThemeContext = createContext(null);

export function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
}
