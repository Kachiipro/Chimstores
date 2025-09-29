from django.urls import include, path
from rest_framework import routers
from . import views
from .views import NotificationAPIView
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView,TokenRefreshView
from .views import MyTokenObtainPairView,dashboard_stats



router = routers.DefaultRouter()
router.register('category',views.CategoryViewSet)
router.register('goods',views.GoodsViewSet)



urlpatterns = [
    path('api/v1/', include(router.urls)),
    path("api/notifications/", NotificationAPIView.as_view(), name="notifications"),
    path("api/notifications/<int:product_id>/", NotificationAPIView.as_view(), name="notification-delete"),
    
    path("api/v1/token/", MyTokenObtainPairView.as_view(), name="token_obtain_pair"),
    # path("api/v1/user/me/", get_user, name="get_user"),
    path("api/v1/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/dashboard-stats/", dashboard_stats, name="dashboard-stats"),
]

