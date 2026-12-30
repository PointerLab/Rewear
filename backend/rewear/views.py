from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import ClothingItem, UserProfile
from .permissions import IsOwnerOrReadOnly
from .serializers import ClothingItemSerializer, OwnProfileSerializer, UserProfileSerializer


def get_own_profile(user):
    # Accounts made in the Django admin may not have a profile yet.
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


class ClothingItemViewSet(viewsets.ModelViewSet):
    queryset = ClothingItem.objects.select_related('owner__user').order_by('-id')
    serializer_class = ClothingItemSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        filters = {
            field: self.request.query_params[field]
            for field in ('category', 'type')
            if self.request.query_params.get(field)
        }
        return super().get_queryset().filter(**filters)

    def perform_create(self, serializer):
        serializer.save(owner=get_own_profile(self.request.user))


class UserProfileViewSet(mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = UserProfile.objects.select_related('user')
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        profile = get_own_profile(request.user)
        return Response(OwnProfileSerializer(profile, context=self.get_serializer_context()).data)

    @action(detail=True, methods=['post'])
    def upload_profile_picture(self, request, pk=None):
        profile = self.get_object()
        if 'profile_picture' not in request.FILES:
            return Response({'error': 'No profile picture provided'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.get_serializer(
            profile, data={'profile_picture': request.FILES['profile_picture']}, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def get_user_items(self, request, pk=None):
        items = ClothingItem.objects.filter(owner=self.get_object()).select_related('owner__user').order_by('-id')
        return Response(ClothingItemSerializer(items, many=True, context=self.get_serializer_context()).data)
