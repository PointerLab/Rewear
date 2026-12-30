import axios from 'axios';
import { ClothingItem, SwapRequest, User, UserProfile } from '../types';
import { mockItems, mockUsers } from '../data/mockData';
import { auth } from '../firebase';
import { API_BASE_URL } from '../lib/config';

/** Sample data is only for when the backend cannot be reached, not for errors it returns. */
const isBackendUnreachable = (error: unknown) => axios.isAxiosError(error) && !error.response;

const isNotFound = (error: unknown) => axios.isAxiosError(error) && error.response?.status === 404;

// Real API service (for production with Django backend)
export class RealApiService {
  private api = axios.create({ baseURL: API_BASE_URL });

  constructor() {
    this.api.interceptors.request.use(async (config) => {
      await auth.authStateReady();
      const token = await auth.currentUser?.getIdToken();
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });
  }

  async getItems(type?: string): Promise<ClothingItem[]> {
    try {
      const params = type ? { type } : {};
      const response = await this.api.get('/items/', { params });
      return response.data;
    } catch (error) {
      console.error('Error fetching items:', error);
      if (!isBackendUnreachable(error)) throw error;
      return mockItems.filter(item => !type || item.type === type);
    }
  }

  async getItem(id: number): Promise<ClothingItem | null> {
    try {
      const response = await this.api.get(`/items/${id}/`);
      return response.data;
    } catch (error) {
      if (isNotFound(error)) return null;
      console.error('Error fetching item:', error);
      if (!isBackendUnreachable(error)) throw error;
      return mockItems.find(item => item.id === id) || null;
    }
  }

  async createItem(itemData: FormData | Partial<ClothingItem>): Promise<ClothingItem> {
    try {
      const response = await this.api.post('/items/', itemData);
      return response.data;
    } catch (error) {
      console.error('Error creating item:', error);
      throw error;
    }
  }

  async createSwapRequest(requestData: Partial<SwapRequest>): Promise<SwapRequest> {
    try {
      const response = await this.api.post('/swap-request/', requestData);
      return response.data;
    } catch (error) {
      console.error('Error creating swap request:', error);
      throw error;
    }
  }

  async getUserPoints(userId: number): Promise<number> {
    try {
      const response = await this.api.get(`/user/${userId}/points/`);
      return response.data.points;
    } catch (error) {
      console.error('Error fetching user points:', error);
      // Fallback to mock data if API fails
      const user = mockUsers.find(u => u.id === userId);
      return user?.points || 0;
    }
  }

  // User Profile methods
  async getMyProfile(): Promise<UserProfile> {
    const response = await this.api.get('/profiles/me/');
    return response.data;
  }

  async updateUserProfile(profileId: number, profileData: Partial<UserProfile>): Promise<UserProfile> {
    try {
      const response = await this.api.patch(`/profiles/${profileId}/`, profileData);
      return response.data;
    } catch (error) {
      console.error('Error updating user profile:', error);
      throw error;
    }
  }

  async uploadProfilePicture(profileId: number, imageFile: File): Promise<UserProfile> {
    try {
      const formData = new FormData();
      formData.append('profile_picture', imageFile);

      const response = await this.api.post(`/profiles/${profileId}/upload_profile_picture/`, formData);
      return response.data;
    } catch (error) {
      console.error('Error uploading profile picture:', error);
      throw error;
    }
  }

  async getUserItems(profileId: number): Promise<ClothingItem[]> {
    const response = await this.api.get(`/profiles/${profileId}/get_user_items/`);
    return response.data;
  }
}

// Use the real API service
export const apiService = new RealApiService();

// Keep the mock service for reference/testing
export class MockApiService {
  private items: ClothingItem[] = [...mockItems];
  private users: User[] = [...mockUsers];
  private swapRequests: SwapRequest[] = [];

  // Simulate network delay
  private delay(ms: number = 500) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  async getItems(type?: string): Promise<ClothingItem[]> {
    await this.delay();
    if (type) {
      return this.items.filter(item => item.type === type);
    }
    return this.items;
  }

  async getItem(id: number): Promise<ClothingItem | null> {
    await this.delay();
    return this.items.find(item => item.id === id) || null;
  }

  async createItem(itemData: Partial<ClothingItem>): Promise<ClothingItem> {
    await this.delay();
    const newItem: ClothingItem = {
      id: this.items.length + 1,
      name: itemData.name || 'New Item',
      description: itemData.description || '',
      image: itemData.image || '',
      category: itemData.category || 'other',
      type: itemData.type || 'unisex',
      size: itemData.size || 'M',
      condition: itemData.condition || 'used',
      tags: itemData.tags || '',
      status: itemData.status || 'available',
      is_featured: false,
      owner: null,
      created_at: new Date().toISOString(),
    };
    this.items.push(newItem);
    return newItem;
  }

  async createSwapRequest(requestData: Partial<SwapRequest>): Promise<SwapRequest> {
    await this.delay();
    const newRequest: SwapRequest = {
      id: Date.now(),
      requester: this.users[0], // Mock current user
      item_wanted: requestData.item_wanted!,
      item_offered: requestData.item_offered!,
      status: 'pending',
      created_at: new Date().toISOString(),
      message: requestData.message
    };
    this.swapRequests.push(newRequest);
    return newRequest;
  }

  async getUserPoints(userId: number): Promise<number> {
    await this.delay();
    const user = this.users.find(u => u.id === userId);
    return user?.points || 0;
  }
}