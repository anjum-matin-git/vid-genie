import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const token = localStorage.getItem('token');
      // Only clear and redirect if we had a token (was logged in)
      if (token) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        // Avoid redirect loop by checking current path
        if (window.location.pathname !== '/login' && window.location.pathname !== '/signup') {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  }
);

// Types
export interface User {
  id: string;
  email: string;
  name: string;
}

export interface Video {
  id: string;
  prompt: string;
  duration: number;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress_message?: string;
  video_url?: string;
  thumbnail_url?: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

// Auth API
export const authApi = {
  signup: async (email: string, password: string, name: string): Promise<AuthResponse> => {
    const response = await api.post('/auth/signup', { email, password, name });
    return response.data;
  },

  login: async (email: string, password: string): Promise<AuthResponse> => {
    const response = await api.post('/auth/login', { email, password });
    return response.data;
  },
};

// Video API
export const videoApi = {
  create: async (prompt: string, duration: number): Promise<Video> => {
    const response = await api.post('/videos', { prompt, duration });
    return response.data;
  },

  list: async (): Promise<{ videos: Video[]; total: number }> => {
    const response = await api.get('/videos');
    return response.data;
  },

  get: async (id: string): Promise<Video> => {
    const response = await api.get(`/videos/${id}`);
    return response.data;
  },
};

export default api;
