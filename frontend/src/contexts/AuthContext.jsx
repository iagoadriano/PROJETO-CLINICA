import React, { createContext, useState, useContext, useEffect } from 'react';
import apiClient from '../services/api';
import jwt_decode from 'jwt-decode'; // Reverted to default import for v3.x

const AuthContext = createContext(null);

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [tenant, setTenant] = useState(null); // Store tenant info if needed
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [loading, setLoading] = useState(true); // To check initial auth status

    useEffect(() => {
        // Check for existing token on initial load
        const token = localStorage.getItem('accessToken');
        if (token) {
            try {
                const decoded = jwtDecode(token);
                // TODO: Check token expiry more robustly
                if (decoded.exp * 1000 > Date.now()) {
                    // Token is valid, fetch user details (or use decoded info)
                    // For simplicity, we might just set isAuthenticated
                    // A better approach fetches user details from /api/auth/me/
                    setIsAuthenticated(true);
                    // Optionally fetch user details here
                    // fetchUserDetails(); 
                } else {
                    // Token expired
                    logout();
                }
            } catch (error) {
                console.error("Error decoding token:", error);
                logout(); // Clear invalid token
            }
        }
        setLoading(false);
    }, []);

    const login = async (email, password) => {
        try {
            const response = await apiClient.post('/auth/login/', { email, password });
            const { access, refresh } = response.data;
            localStorage.setItem('accessToken', access);
            localStorage.setItem('refreshToken', refresh);
            setIsAuthenticated(true);
            // Optionally decode token to get user info or fetch from /api/auth/me/
            // const decoded = jwtDecode(access);
            // setUser({ id: decoded.user_id, /* other details */ });
            // setTenant({ id: decoded.tenant_id, /* other details */ });
            return true;
        } catch (error) {
            console.error('Login failed:', error);
            setIsAuthenticated(false);
            setUser(null);
            setTenant(null);
            localStorage.removeItem('accessToken');
            localStorage.removeItem('refreshToken');
            return false;
        }
    };

    const logout = () => {
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        setUser(null);
        setTenant(null);
        setIsAuthenticated(false);
        // Optionally call a backend logout endpoint if needed
    };

    // TODO: Implement fetchUserDetails function
    // const fetchUserDetails = async () => { ... };

    // TODO: Implement token refresh logic

    const value = {
        user,
        tenant,
        isAuthenticated,
        loading,
        login,
        logout,
    };

    return (
        <AuthContext.Provider value={value}>
            {!loading && children} {/* Render children only after initial auth check */}
        </AuthContext.Provider>
    );
};

