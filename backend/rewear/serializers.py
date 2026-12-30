from django.contrib.auth.models import User
from rest_framework import serializers

from .models import ClothingItem, UserProfile

MAX_IMAGE_SIZE = 5 * 1024 * 1024


def validate_image_size(image):
    if image and image.size > MAX_IMAGE_SIZE:
        raise serializers.ValidationError('Images must be 5 MB or smaller.')
    return image


class PublicUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


class PrivateUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class UserProfileSerializer(serializers.ModelSerializer):
    """Profile as shown to other people. It must not expose contact details."""

    user = PublicUserSerializer(read_only=True)
    profile_picture_url = serializers.ImageField(source='profile_picture', read_only=True)

    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'profile_picture', 'profile_picture_url', 'bio', 'points', 'created_at']
        read_only_fields = ['points']
        extra_kwargs = {'profile_picture': {'write_only': True}}

    def validate_profile_picture(self, image):
        return validate_image_size(image)


class OwnProfileSerializer(UserProfileSerializer):
    user = PrivateUserSerializer(read_only=True)


class ClothingItemSerializer(serializers.ModelSerializer):
    owner = UserProfileSerializer(read_only=True)

    class Meta:
        model = ClothingItem
        fields = [
            'id', 'name', 'description', 'image', 'category', 'type', 'size',
            'condition', 'tags', 'status', 'is_featured', 'owner',
        ]
        read_only_fields = ['is_featured']

    def validate_image(self, image):
        return validate_image_size(image)
