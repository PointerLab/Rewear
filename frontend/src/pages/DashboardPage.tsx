import React, { useState, useEffect } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { signOut } from 'firebase/auth';
import { auth } from '../firebase';
import { useAuth } from '../hooks/use-auth';
import { ClothingItem, UserProfile } from '../types';
import { Button } from '../components/ui/button';
import { LogOut, User, Mail, Star, Camera, Edit } from 'lucide-react';
import { getProfilePictureUrl } from '../lib/utils';
import { apiService } from '../services/api';

const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { user, loading } = useAuth();
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [items, setItems] = useState<ClothingItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [bioDraft, setBioDraft] = useState<string | null>(null);
  const [savingBio, setSavingBio] = useState(false);
  const uid = user?.uid;

  useEffect(() => {
    if (!uid) return;
    let cancelled = false;

    const fetchDashboard = async () => {
      try {
        const profile = await apiService.getMyProfile();
        if (cancelled) return;
        setUserProfile(profile);

        const ownItems = await apiService.getUserItems(profile.id);
        if (!cancelled) setItems(ownItems);
      } catch (error) {
        console.error('Error loading dashboard:', error);
        if (!cancelled) setError("We couldn't load your profile. Please try again later.");
      }
    };

    fetchDashboard();
    return () => {
      cancelled = true;
    };
  }, [uid]);

  const handleProfilePictureUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file || !userProfile) return;

    setUploading(true);
    setError(null);
    try {
      const updated = await apiService.uploadProfilePicture(userProfile.id, file);
      setUserProfile({ ...userProfile, profile_picture_url: updated.profile_picture_url });
    } catch {
      setError('Failed to upload profile picture. Use an image of 5 MB or less and try again.');
    } finally {
      setUploading(false);
    }
  };

  const handleBioSave = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!userProfile || bioDraft === null) return;

    setSavingBio(true);
    setError(null);
    try {
      const updated = await apiService.updateUserProfile(userProfile.id, { bio: bioDraft });
      setUserProfile({ ...userProfile, bio: updated.bio });
      setBioDraft(null);
    } catch {
      setError('Failed to save your bio. Please try again.');
    } finally {
      setSavingBio(false);
    }
  };

  const handleLogout = async () => {
    await signOut(auth);
    navigate('/login');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-eco-cream">
        <div className="text-eco-brown">Loading...</div>
      </div>
    );
  }

  if (!user) return <Navigate to="/login" replace />;

  const displayName = user.displayName || user.email || 'there';
  const profilePictureUrl = getProfilePictureUrl(userProfile?.profile_picture_url || user.photoURL);

  return (
    <div className="min-h-screen bg-eco-cream py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="relative">
                <img 
                  src={profilePictureUrl}
                  alt={displayName}
                  className="w-16 h-16 rounded-full object-cover"
                />
                <label className="absolute -bottom-1 -right-1 bg-eco-green-primary text-white rounded-full p-1 cursor-pointer hover:bg-eco-green-primary/90 transition-colors">
                  <Camera className="h-3 w-3" />
                  <input
                    type="file"
                    accept="image/*"
                    className="hidden"
                    onChange={handleProfilePictureUpload}
                    disabled={uploading || !userProfile}
                  />
                </label>
                {uploading && (
                  <div className="absolute inset-0 bg-black/50 rounded-full flex items-center justify-center">
                    <div className="text-white text-xs">Uploading...</div>
                  </div>
                )}
              </div>
              <div>
                <h1 className="text-2xl font-bold text-eco-brown">
                  Welcome back, {displayName}!
                </h1>
                <p className="text-gray-600">Manage your ReWear account</p>
              </div>
            </div>
            <Button 
              variant="outline" 
              onClick={handleLogout}
              className="flex items-center space-x-2"
            >
              <LogOut className="h-4 w-4" />
              <span>Logout</span>
            </Button>
          </div>
        </div>

        {error && (
          <p role="alert" className="mb-8 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
            {error}
          </p>
        )}

        {/* Dashboard Content */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Profile Info */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-eco-brown flex items-center">
                <User className="h-5 w-5 mr-2" />
                Profile Info
              </h3>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setBioDraft(bioDraft === null ? userProfile?.bio ?? '' : null)}
                disabled={!userProfile}
                className="flex items-center space-x-1"
              >
                <Edit className="h-4 w-4" />
                <span>{bioDraft === null ? 'Edit' : 'Cancel'}</span>
              </Button>
            </div>
            <div className="space-y-3">
              <div>
                <span className="text-sm text-gray-500">Name</span>
                <p className="font-medium">{user.displayName || 'Not provided'}</p>
              </div>
              <div>
                <span className="text-sm text-gray-500">Email</span>
                <p className="font-medium flex items-center">
                  <Mail className="h-4 w-4 mr-2" />
                  {user.email}
                </p>
              </div>
              <div>
                <span className="text-sm text-gray-500">User ID</span>
                <p className="font-mono text-sm text-gray-600">{user.uid}</p>
              </div>
              {userProfile && (
                <div>
                  <span className="text-sm text-gray-500">Bio</span>
                  {bioDraft === null ? (
                    <p className="text-sm text-gray-600">{userProfile.bio || 'No bio yet'}</p>
                  ) : (
                    <form onSubmit={handleBioSave} className="mt-1 space-y-2">
                      <textarea
                        aria-label="Bio"
                        rows={3}
                        maxLength={500}
                        value={bioDraft}
                        onChange={(e) => setBioDraft(e.target.value)}
                        className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-eco-green-primary focus:border-transparent"
                      />
                      <Button type="submit" size="sm" disabled={savingBio}>
                        {savingBio ? 'Saving...' : 'Save'}
                      </Button>
                    </form>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Points */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold text-eco-brown mb-4 flex items-center">
              <Star className="h-5 w-5 mr-2" />
              Points
            </h3>
            <div className="text-center">
              <div className="text-4xl font-bold text-eco-green-primary mb-2">
                {userProfile?.points ?? 0}
              </div>
              <p className="text-gray-600">Earn points by swapping items!</p>
            </div>
          </div>

          {/* Listings */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold text-eco-brown mb-4">Your Listings</h3>
            {items.length > 0 ? (
              <ul className="space-y-3">
                {items.slice(0, 5).map((item) => (
                  <li key={item.id} className="flex items-center justify-between gap-3 text-sm">
                    <Link to={`/item/${item.id}`} className="truncate text-eco-brown hover:underline">
                      {item.name}
                    </Link>
                    <span className="text-xs text-gray-400 capitalize">{item.status}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-gray-600">You haven't listed anything yet.</p>
            )}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="mt-8 bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-eco-brown mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Button 
              onClick={() => navigate('/list-item')}
              className="w-full"
            >
              List New Item
            </Button>
            <Button 
              variant="outline"
              onClick={() => navigate('/browse')}
              className="w-full"
            >
              Browse Items
            </Button>
            <Button 
              variant="outline"
              onClick={() => navigate('/help')}
              className="w-full"
            >
              Get Help
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage; 