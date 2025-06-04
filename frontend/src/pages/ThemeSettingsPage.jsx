import React, { useState, useEffect } from 'react';
import { useTheme } from '../contexts/ThemeContext';
import api from '../services/api';
import './ThemeSettingsPage.css';

const ThemeSettingsPage = () => {
  const { theme: activeTheme, loadActiveTheme, activateTheme } = useTheme();
  const [themes, setThemes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [editingTheme, setEditingTheme] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    primary_color: '#3498db',
    secondary_color: '#2ecc71',
    accent_color: '#e74c3c',
    text_color: '#333333',
    background_color: '#ffffff',
    font_family: "'Roboto', sans-serif",
    custom_css: '',
  });
  const [logo, setLogo] = useState(null);
  const [favicon, setFavicon] = useState(null);
  const [previewMode, setPreviewMode] = useState(false);

  // Carregar temas disponíveis
  const loadThemes = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/themes/');
      setThemes(response.data);
      setError(null);
    } catch (err) {
      console.error('Erro ao carregar temas:', err);
      setError('Não foi possível carregar os temas.');
    } finally {
      setLoading(false);
    }
  };

  // Carregar temas ao montar o componente
  useEffect(() => {
    loadThemes();
  }, []);

  // Iniciar edição de tema
  const handleEditTheme = (theme) => {
    setEditingTheme(theme);
    setFormData({
      name: theme.name,
      primary_color: theme.primary_color,
      secondary_color: theme.secondary_color,
      accent_color: theme.accent_color,
      text_color: theme.text_color,
      background_color: theme.background_color,
      font_family: theme.font_family,
      custom_css: theme.custom_css || '',
    });
    setLogo(null);
    setFavicon(null);
  };

  // Iniciar criação de novo tema
  const handleNewTheme = () => {
    setEditingTheme(null);
    setFormData({
      name: 'Novo Tema',
      primary_color: '#3498db',
      secondary_color: '#2ecc71',
      accent_color: '#e74c3c',
      text_color: '#333333',
      background_color: '#ffffff',
      font_family: "'Roboto', sans-serif",
      custom_css: '',
    });
    setLogo(null);
    setFavicon(null);
  };

  // Atualizar dados do formulário
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value,
    });
  };

  // Lidar com upload de logo
  const handleLogoChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setLogo(e.target.files[0]);
    }
  };

  // Lidar com upload de favicon
  const handleFaviconChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFavicon(e.target.files[0]);
    }
  };

  // Aplicar tema para pré-visualização
  const handlePreview = () => {
    const previewTheme = {
      ...formData,
      css_variables: {
        '--primary-color': formData.primary_color,
        '--secondary-color': formData.secondary_color,
        '--accent-color': formData.accent_color,
        '--text-color': formData.text_color,
        '--background-color': formData.background_color,
        '--font-family': formData.font_family,
      },
    };

    // Aplicar temporariamente para pré-visualização
    const root = document.documentElement;
    Object.entries(previewTheme.css_variables).forEach(([key, value]) => {
      root.style.setProperty(key, value);
    });

    // Aplicar CSS personalizado
    let styleElement = document.getElementById('preview-theme-css');
    if (!styleElement) {
      styleElement = document.createElement('style');
      styleElement.id = 'preview-theme-css';
      document.head.appendChild(styleElement);
    }
    styleElement.textContent = formData.custom_css;

    setPreviewMode(true);
  };

  // Cancelar pré-visualização
  const handleCancelPreview = () => {
    // Restaurar tema ativo
    if (activeTheme) {
      const root = document.documentElement;
      Object.entries(activeTheme.css_variables).forEach(([key, value]) => {
        root.style.setProperty(key, value);
      });
    }

    // Remover CSS personalizado de pré-visualização
    const styleElement = document.getElementById('preview-theme-css');
    if (styleElement) {
      styleElement.textContent = '';
    }

    setPreviewMode(false);
  };

  // Salvar tema
  const handleSaveTheme = async () => {
    try {
      setLoading(true);
      
      // Preparar FormData para envio de arquivos
      const formDataToSend = new FormData();
      Object.entries(formData).forEach(([key, value]) => {
        formDataToSend.append(key, value);
      });
      
      if (logo) {
        formDataToSend.append('logo', logo);
      }
      
      if (favicon) {
        formDataToSend.append('favicon', favicon);
      }
      
      let response;
      if (editingTheme) {
        // Atualizar tema existente
        response = await api.put(`/api/themes/${editingTheme.id}/`, formDataToSend, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });
      } else {
        // Criar novo tema
        response = await api.post('/api/themes/', formDataToSend, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });
      }
      
      // Recarregar temas
      await loadThemes();
      
      // Limpar formulário
      setEditingTheme(null);
      setFormData({
        name: '',
        primary_color: '#3498db',
        secondary_color: '#2ecc71',
        accent_color: '#e74c3c',
        text_color: '#333333',
        background_color: '#ffffff',
        font_family: "'Roboto', sans-serif",
        custom_css: '',
      });
      setLogo(null);
      setFavicon(null);
      
      // Cancelar pré-visualização
      handleCancelPreview();
      
      setError(null);
    } catch (err) {
      console.error('Erro ao salvar tema:', err);
      setError('Não foi possível salvar o tema.');
    } finally {
      setLoading(false);
    }
  };

  // Ativar tema selecionado
  const handleActivateTheme = async (themeId) => {
    try {
      await activateTheme(themeId);
      await loadThemes();
    } catch (err) {
      console.error('Erro ao ativar tema:', err);
      setError('Não foi possível ativar o tema.');
    }
  };

  // Excluir tema
  const handleDeleteTheme = async (themeId) => {
    if (!window.confirm('Tem certeza que deseja excluir este tema?')) {
      return;
    }
    
    try {
      setLoading(true);
      await api.delete(`/api/themes/${themeId}/`);
      await loadThemes();
      setError(null);
    } catch (err) {
      console.error('Erro ao excluir tema:', err);
      setError('Não foi possível excluir o tema.');
    } finally {
      setLoading(false);
    }
  };

  // Cancelar edição
  const handleCancelEdit = () => {
    setEditingTheme(null);
    setFormData({
      name: '',
      primary_color: '#3498db',
      secondary_color: '#2ecc71',
      accent_color: '#e74c3c',
      text_color: '#333333',
      background_color: '#ffffff',
      font_family: "'Roboto', sans-serif",
      custom_css: '',
    });
    setLogo(null);
    setFavicon(null);
    handleCancelPreview();
  };

  return (
    <div className="theme-settings-container">
      <h1>Configurações de Tema</h1>
      
      {error && <div className="alert alert-danger">{error}</div>}
      
      <div className="themes-list-section">
        <h2>Temas Disponíveis</h2>
        <button className="btn btn-primary" onClick={handleNewTheme}>Criar Novo Tema</button>
        
        {loading && <p>Carregando temas...</p>}
        
        <div className="themes-grid">
          {themes.map((theme) => (
            <div key={theme.id} className={`theme-card ${theme.is_active ? 'active' : ''}`}>
              <div className="theme-preview" style={{
                backgroundColor: theme.background_color,
                color: theme.text_color,
                fontFamily: theme.font_family,
              }}>
                <div className="theme-preview-header" style={{ backgroundColor: theme.primary_color }}></div>
                <div className="theme-preview-sidebar" style={{ backgroundColor: theme.secondary_color }}></div>
                <div className="theme-preview-content">
                  <div className="theme-preview-button" style={{ backgroundColor: theme.accent_color }}></div>
                </div>
              </div>
              <h3>{theme.name}</h3>
              {theme.is_active ? (
                <span className="active-badge">Ativo</span>
              ) : (
                <button 
                  className="btn btn-sm btn-success"
                  onClick={() => handleActivateTheme(theme.id)}
                >
                  Ativar
                </button>
              )}
              <div className="theme-actions">
                <button 
                  className="btn btn-sm btn-primary"
                  onClick={() => handleEditTheme(theme)}
                >
                  Editar
                </button>
                {!theme.is_active && (
                  <button 
                    className="btn btn-sm btn-danger"
                    onClick={() => handleDeleteTheme(theme.id)}
                  >
                    Excluir
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
      
      {(editingTheme !== null || formData.name) && (
        <div className="theme-editor-section">
          <h2>{editingTheme ? `Editar Tema: ${editingTheme.name}` : 'Criar Novo Tema'}</h2>
          
          <div className="form-group">
            <label htmlFor="name">Nome do Tema</label>
            <input
              type="text"
              id="name"
              name="name"
              className="form-control"
              value={formData.name}
              onChange={handleInputChange}
              required
            />
          </div>
          
          <div className="form-row">
            <div className="form-group col">
              <label htmlFor="primary_color">Cor Primária</label>
              <div className="color-input-container">
                <input
                  type="color"
                  id="primary_color"
                  name="primary_color"
                  className="form-control color-picker"
                  value={formData.primary_color}
                  onChange={handleInputChange}
                />
                <input
                  type="text"
                  className="form-control color-text"
                  value={formData.primary_color}
                  onChange={handleInputChange}
                  name="primary_color"
                />
              </div>
            </div>
            
            <div className="form-group col">
              <label htmlFor="secondary_color">Cor Secundária</label>
              <div className="color-input-container">
                <input
                  type="color"
                  id="secondary_color"
                  name="secondary_color"
                  className="form-control color-picker"
                  value={formData.secondary_color}
                  onChange={handleInputChange}
                />
                <input
                  type="text"
                  className="form-control color-text"
                  value={formData.secondary_color}
                  onChange={handleInputChange}
                  name="secondary_color"
                />
              </div>
            </div>
            
            <div className="form-group col">
              <label htmlFor="accent_color">Cor de Destaque</label>
              <div className="color-input-container">
                <input
                  type="color"
                  id="accent_color"
                  name="accent_color"
                  className="form-control color-picker"
                  value={formData.accent_color}
                  onChange={handleInputChange}
                />
                <input
                  type="text"
                  className="form-control color-text"
                  value={formData.accent_color}
                  onChange={handleInputChange}
                  name="accent_color"
                />
              </div>
            </div>
          </div>
          
          <div className="form-row">
            <div className="form-group col">
              <label htmlFor="text_color">Cor do Texto</label>
              <div className="color-input-container">
                <input
                  type="color"
                  id="text_color"
                  name="text_color"
                  className="form-control color-picker"
                  value={formData.text_color}
                  onChange={handleInputChange}
                />
                <input
                  type="text"
                  className="form-control color-text"
                  value={formData.text_color}
                  onChange={handleInputChange}
                  name="text_color"
                />
              </div>
            </div>
            
            <div className="form-group col">
              <label htmlFor="background_color">Cor de Fundo</label>
              <div className="color-input-container">
                <input
                  type="color"
                  id="background_color"
                  name="background_color"
                  className="form-control color-picker"
                  value={formData.background_color}
                  onChange={handleInputChange}
                />
                <input
                  type="text"
                  className="form-control color-text"
                  value={formData.background_color}
                  onChange={handleInputChange}
                  name="background_color"
                />
              </div>
            </div>
            
            <div className="form-group col">
              <label htmlFor="font_family">Família de Fonte</label>
              <select
                id="font_family"
                name="font_family"
                className="form-control"
                value={formData.font_family}
                onChange={handleInputChange}
              >
                <option value="'Roboto', sans-serif">Roboto</option>
                <option value="'Open Sans', sans-serif">Open Sans</option>
                <option value="'Lato', sans-serif">Lato</option>
                <option value="'Montserrat', sans-serif">Montserrat</option>
                <option value="'Poppins', sans-serif">Poppins</option>
                <option value="'Arial', sans-serif">Arial</option>
                <option value="'Helvetica', sans-serif">Helvetica</option>
                <option value="'Georgia', serif">Georgia</option>
                <option value="'Times New Roman', serif">Times New Roman</option>
              </select>
            </div>
          </div>
          
          <div className="form-row">
            <div className="form-group col">
              <label htmlFor="logo">Logo</label>
              <input
                type="file"
                id="logo"
                name="logo"
                className="form-control-file"
                onChange={handleLogoChange}
                accept="image/*"
              />
              {editingTheme && editingTheme.logo_url && !logo && (
                <div className="current-image">
                  <p>Logo atual:</p>
                  <img src={editingTheme.logo_url} alt="Logo atual" height="50" />
                </div>
              )}
            </div>
            
            <div className="form-group col">
              <label htmlFor="favicon">Favicon</label>
              <input
                type="file"
                id="favicon"
                name="favicon"
                className="form-control-file"
                onChange={handleFaviconChange}
                accept="image/*"
              />
              {editingTheme && editingTheme.favicon_url && !favicon && (
                <div className="current-image">
                  <p>Favicon atual:</p>
                  <img src={editingTheme.favicon_url} alt="Favicon atual" height="32" />
                </div>
              )}
            </div>
          </div>
          
          <div className="form-group">
            <label htmlFor="custom_css">CSS Personalizado</label>
            <textarea
              id="custom_css"
              name="custom_css"
              className="form-control code-editor"
              value={formData.custom_css}
              onChange={handleInputChange}
              rows="10"
              placeholder="/* Adicione CSS personalizado aqui */"
            ></textarea>
          </div>
          
          <div className="theme-editor-actions">
            {!previewMode ? (
              <button 
                className="btn btn-secondary"
                onClick={handlePreview}
                disabled={loading}
              >
                Pré-visualizar
              </button>
            ) : (
              <button 
                className="btn btn-warning"
                onClick={handleCancelPreview}
                disabled={loading}
              >
                Cancelar Pré-visualização
              </button>
            )}
            
            <button 
              className="btn btn-primary"
              onClick={handleSaveTheme}
              disabled={loading}
            >
              {loading ? 'Salvando...' : 'Salvar Tema'}
            </button>
            
            <button 
              className="btn btn-danger"
              onClick={handleCancelEdit}
              disabled={loading}
            >
              Cancelar
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ThemeSettingsPage;
