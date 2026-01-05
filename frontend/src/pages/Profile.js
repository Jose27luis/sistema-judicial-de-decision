import React, { useState } from 'react';
import '../styles/Profile.css';

const Profile = ({ user, onUpdateUser }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [formData, setFormData] = useState({
    full_name: user.full_name || '',
    email: user.email || '',
    username: user.username || '',
    current_password: '',
    new_password: '',
    confirm_password: '',
  });
  const [previewImage, setPreviewImage] = useState(user.profile_picture || null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setMessage({ type: 'error', text: 'La imagen no debe superar los 5MB' });
        return;
      }

      const reader = new FileReader();
      reader.onloadend = () => {
        setPreviewImage(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ type: '', text: '' });

    try {
      // Validar contraseñas si se están cambiando
      if (formData.new_password) {
        if (formData.new_password !== formData.confirm_password) {
          setMessage({ type: 'error', text: 'Las contraseñas no coinciden' });
          setLoading(false);
          return;
        }
        if (formData.new_password.length < 6) {
          setMessage({ type: 'error', text: 'La contraseña debe tener al menos 6 caracteres' });
          setLoading(false);
          return;
        }
      }

      const token = localStorage.getItem('token');
      const updateData = {
        full_name: formData.full_name,
        email: formData.email,
      };

      // Solo incluir password si se está cambiando
      if (formData.new_password) {
        updateData.password = formData.new_password;
      }

      // TODO: Si hay imagen, también enviarla
      if (previewImage && previewImage !== user.profile_picture) {
        updateData.profile_picture = previewImage;
      }

      const response = await fetch(`${process.env.REACT_APP_API_URL}/users/${user.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(updateData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Error al actualizar el perfil');
      }

      const updatedUser = await response.json();

      // Actualizar usuario en localStorage
      const storedUser = JSON.parse(localStorage.getItem('user'));
      const newUserData = { ...storedUser, ...updatedUser };
      localStorage.setItem('user', JSON.stringify(newUserData));

      onUpdateUser(newUserData);
      setMessage({ type: 'success', text: 'Perfil actualizado correctamente' });
      setIsEditing(false);

      // Limpiar campos de contraseña
      setFormData(prev => ({
        ...prev,
        current_password: '',
        new_password: '',
        confirm_password: '',
      }));
    } catch (error) {
      setMessage({ type: 'error', text: error.message });
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    setIsEditing(false);
    setFormData({
      full_name: user.full_name || '',
      email: user.email || '',
      username: user.username || '',
      current_password: '',
      new_password: '',
      confirm_password: '',
    });
    setPreviewImage(user.profile_picture || null);
    setMessage({ type: '', text: '' });
  };

  return (
    <div className="profile-container">
      <div className="profile-header">
        <h2>Mi Perfil</h2>
        {!isEditing && (
          <button className="btn-edit" onClick={() => setIsEditing(true)}>
            Editar Perfil
          </button>
        )}
      </div>

      {message.text && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      <div className="profile-content">
        <div className="profile-sidebar-section">
          <div className="profile-avatar-section">
            <div className="profile-avatar-large">
              {previewImage ? (
                <img src={previewImage} alt="Avatar" />
              ) : (
                <div className="avatar-placeholder-large">
                  {(user.full_name || user.username).charAt(0).toUpperCase()}
                </div>
              )}
            </div>
            {isEditing && (
              <div className="avatar-upload">
                <label htmlFor="profile-picture" className="upload-label">
                  Cambiar foto
                </label>
                <input
                  id="profile-picture"
                  type="file"
                  accept="image/*"
                  onChange={handleImageChange}
                  style={{ display: 'none' }}
                />
                <p className="upload-hint">JPG, PNG o GIF. Max 5MB</p>
              </div>
            )}
          </div>

          <div className="profile-info-card">
            <h3>Información del Sistema</h3>
            <div className="info-item">
              <span className="info-label">Rol:</span>
              <span className="info-value role-badge-profile">{user.role}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Estado:</span>
              <span className="info-value status-active">
                {user.is_active ? 'Activo' : 'Inactivo'}
              </span>
            </div>
            <div className="info-item">
              <span className="info-label">Miembro desde:</span>
              <span className="info-value">
                {new Date(user.created_at).toLocaleDateString('es-ES')}
              </span>
            </div>
          </div>
        </div>

        <div className="profile-form-section">
          <form onSubmit={handleSubmit}>
            <div className="form-section">
              <h3>Información Personal</h3>

              <div className="form-group">
                <label htmlFor="full_name">Nombre Completo</label>
                <input
                  id="full_name"
                  name="full_name"
                  type="text"
                  value={formData.full_name}
                  onChange={handleInputChange}
                  disabled={!isEditing}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="username">Usuario</label>
                <input
                  id="username"
                  name="username"
                  type="text"
                  value={formData.username}
                  disabled
                  className="disabled-input"
                />
                <small>El nombre de usuario no se puede cambiar</small>
              </div>

              <div className="form-group">
                <label htmlFor="email">Correo Electrónico</label>
                <input
                  id="email"
                  name="email"
                  type="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  disabled={!isEditing}
                  required
                />
              </div>
            </div>

            {isEditing && (
              <div className="form-section">
                <h3>Cambiar Contraseña</h3>
                <p className="section-hint">Deja estos campos vacíos si no deseas cambiar tu contraseña</p>

                <div className="form-group">
                  <label htmlFor="new_password">Nueva Contraseña</label>
                  <input
                    id="new_password"
                    name="new_password"
                    type="password"
                    value={formData.new_password}
                    onChange={handleInputChange}
                    minLength="6"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="confirm_password">Confirmar Contraseña</label>
                  <input
                    id="confirm_password"
                    name="confirm_password"
                    type="password"
                    value={formData.confirm_password}
                    onChange={handleInputChange}
                    minLength="6"
                  />
                </div>
              </div>
            )}

            {isEditing && (
              <div className="form-actions">
                <button type="button" className="btn-cancel" onClick={handleCancel}>
                  Cancelar
                </button>
                <button type="submit" className="btn-save" disabled={loading}>
                  {loading ? 'Guardando...' : 'Guardar Cambios'}
                </button>
              </div>
            )}
          </form>
        </div>
      </div>
    </div>
  );
};

export default Profile;
