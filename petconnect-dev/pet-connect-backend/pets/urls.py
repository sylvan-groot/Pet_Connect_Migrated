from django.urls import path, include
from rest_framework.routers import DefaultRouter

from pets.apiViews.shelterManageView import ShelterManageViewSet
from pets.apiViews.userView import UserDataViewSet
from pets.apiViews.chatView import ChatViewSet
from pets.apiViews.petView import PetViewSet
from pets.apiViews.shelterView import ShelterViewSet
from pets.apiViews.favoriteView import FavoritePetViewSet

router = DefaultRouter()
router.register(r'pets', PetViewSet)
router.register(r'userdata', UserDataViewSet, basename='userdata')
router.register(r'shelters', ShelterViewSet),
router.register(r'shelters/manage', ShelterManageViewSet, basename='shelter-manage'),
router.register(r'favorites', FavoritePetViewSet),
router.register(r'chat', ChatViewSet),

# Define URL patterns
urlpatterns = [
    path('', include(router.urls)),  # Include the URLs from the router
    path('api/', include(router.urls))
]
