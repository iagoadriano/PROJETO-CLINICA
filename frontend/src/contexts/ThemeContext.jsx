import React, { createContext, useState, useContext, useEffect } from 'react';
import api from '../services/api';

// Criar o contexto de tema
const ThemeContext = createContext();

// Hook personalizado para usar o contexto de tema
export const useTheme = () => useContext(ThemeContext);

// Provedor de tema
export const ThemeProvider = ({ children }) => {
  const [theme, setTheme] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Função para carregar o tema ativo
  const loadActiveTheme = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/themes/active/');
      setTheme(response.data);
      applyTheme(response.data);
      setError(null);
    } catch (err) {
      console.error('Erro ao carregar tema:', err);
      setError('Não foi possível carregar o tema. Usando tema padrão.');
      // Aplicar tema padrão em caso de erro
      applyDefaultTheme();
    } finally {
      setLoading(false);
    }
  };

  // Função para aplicar o tema ao DOM
  const applyTheme = (themeData) => {
    const root = document.documentElement;
    
    // Aplicar variáveis CSS
    if (themeData.css_variables) {
      Object.entries(themeData.css_variables).forEach(([key, value]) => {
        root.style.setProperty(key, value);
      });
    }

    // Aplicar fonte
    if (themeData.font_family) {
      root.style.setProperty('--font-family', themeData.font_family);
    }

    // Aplicar CSS personalizado
    if (themeData.custom_css) {
      let styleElement = document.getElementById('custom-theme-css');
      if (!styleElement) {
        styleElement = document.createElement('style');
        styleElement.id = 'custom-theme-css';
        document.head.appendChild(styleElement);
      }
      styleElement.textContent = themeData.custom_css;
    }

    // Atualizar favicon se disponível
    if (themeData.favicon_url) {
      let faviconElement = document.querySelector('link[rel="icon"]');
      if (!faviconElement) {
        faviconElement = document.createElement('link');
        faviconElement.rel = 'icon';
        document.head.appendChild(faviconElement);
      }
      faviconElement.href = themeData.favicon_url;
    }
  };

  // Aplicar tema padrão
  const applyDefaultTheme = () => {
    const defaultTheme = {
      primary_color: '#3498db',
      secondary_color: '#2ecc71',
      accent_color: '#e74c3c',
      text_color: '#333333',
      background_color: '#ffffff',
      font_family: "'Roboto', sans-serif",
    };

    const root = document.documentElement;
    root.style.setProperty('--primary-color', defaultTheme.primary_color);
    root.style.setProperty('--secondary-color', defaultTheme.secondary_color);
    root.style.setProperty('--accent-color', defaultTheme.accent_color);
    root.style.setProperty('--text-color', defaultTheme.text_color);
    root.style.setProperty('--background-color', defaultTheme.background_color);
    root.style.setProperty('--font-family', defaultTheme.font_family);
  };

  // Função para ativar um tema
  const activateTheme = async (themeId) => {
    try {
      setLoading(true);
      await api.post(`/api/themes/${themeId}/activate/`);
      await loadActiveTheme();
    } catch (err) {
      console.error('Erro ao ativar tema:', err);
      setError('Não foi possível ativar o tema.');
    } finally {
      setLoading(false);
    }
  };

  // Carregar tema ativo ao montar o componente
  useEffect(() => {
    loadActiveTheme();
  }, []);

  // Valor do contexto
  const value = {
    theme,
    loading,
    error,
    loadActiveTheme,
    activateTheme,
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};

export default ThemeContext;
