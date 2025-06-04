import axios from 'axios';

// Determine the base URL for the backend API
// In development, the backend runs on port 8000
// In production, this would be the deployed backend URL
// We can use environment variables for this in a real setup

// TODO: Replace with actual backend URL or use environment variables
// For now, using the temporary exposed URL (this will change!)
// const API_BASE_URL = 'https://8000-ioeklo3u52s31pdezrgjq-222646c0.manusvm.computer/api'; 
// Using relative path assuming frontend is served by a proxy or same domain in production
const API_BASE_URL = '/api'; // More robust for development proxy and production

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to add the Authorization token to requests
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken'); // Or get from context/secure storage
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// TODO: Add interceptor for handling token refresh on 401 errors

export default apiClient;

