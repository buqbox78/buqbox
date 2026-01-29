// API client service
// Handles all backend API calls

import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  verify2FA: (data) => api.post('/auth/verify-2fa', data),
  getMe: () => api.get('/auth/me'),
  enable2FA: () => api.post('/auth/enable-2fa'),
};

export const productsAPI = {
  getAll: (params) => api.get('/products', { params }),
  getOne: (id) => api.get(`/products/${id}`),
  create: (data) => api.post('/admin/products', data),
  update: (id, data) => api.put(`/admin/products/${id}`, data),
  getFeatured: () => api.get('/homepage/featured'),
  getTopRated: () => api.get('/homepage/top-rated'),
  getNewReleases: () => api.get('/homepage/new-releases'),
  getMostFavorited: () => api.get('/homepage/most-favorited'),
  getCategoryProducts: (categoryId) => api.get(`/homepage/category/${categoryId}`),
  checkOwnership: (productId) => api.get(`/products/${productId}/ownership`),
};

export const adminAPI = {
  getSettings: () => api.get('/admin/settings'),
  updateSettings: (data) => api.put('/admin/settings', data),
  getAllProducts: (params) => api.get('/admin/products/all', { params }),
  createManualReview: (data) => api.post('/admin/reviews/manual', data),
  deleteReview: (reviewId) => api.delete(`/admin/reviews/${reviewId}`),
};

export const categoriesAPI = {
  getAll: () => api.get('/categories'),
  create: (data) => api.post('/admin/categories', data),
};

export const licensesAPI = {
  getAll: () => api.get('/licenses'),
  create: (data) => api.post('/admin/licenses', data),
};

export const ordersAPI = {
  create: (data) => api.post('/orders', data),
  checkout: (data) => api.post('/checkout', data),
  checkStatus: (sessionId) => api.get(`/checkout/status/${sessionId}`),
};

export const downloadsAPI = {
  getAll: () => api.get('/downloads'),
  getToken: (productId, fileIndex) => api.get(`/download/${productId}/${fileIndex}/token`),
  download: (token) => `${API_BASE_URL}/api/download/file/${token}`,
};

export const favoritesAPI = {
  add: (productId) => api.post(`/favorites/${productId}`),
  remove: (productId) => api.delete(`/favorites/${productId}`),
};

export const reviewsAPI = {
  create: (data) => api.post('/reviews', data),
};

export default api;
