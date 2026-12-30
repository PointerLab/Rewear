export interface User {
  id: number;
  username: string;
  /** Only returned for your own profile. */
  email?: string;
  points?: number;
  created_at?: string;
}

export interface UserProfile {
  id: number;
  user: User;
  profile_picture_url: string | null;
  bio: string;
  points: number;
  created_at: string;
}

export interface ClothingItem {
  id: number;
  name: string;
  description: string;
  image?: string | null;
  category: 'top' | 'bottom' | 'footwear' | 'accessory' | 'other';
  type: 'men' | 'women' | 'kids' | 'unisex';
  size: string;
  condition: 'new' | 'like_new' | 'used' | 'worn_out';
  tags: string;
  status: 'available' | 'swapped' | 'reserved';
  is_featured: boolean;
  owner: UserProfile | null;
  created_at?: string;
}

export interface SwapRequest {
  id: number;
  requester: User;
  item_wanted: ClothingItem;
  item_offered: ClothingItem;
  status: 'pending' | 'accepted' | 'declined' | 'completed';
  created_at: string;
  message?: string;
}

export interface Category {
  name: string;
  slug: string;
  image: string;
  count: number;
}