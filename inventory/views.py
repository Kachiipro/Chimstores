from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from django.contrib.auth import get_user_model
from rest_framework.viewsets import ModelViewSet
from .serializers import CategorySerializer, GoodsSerializer
from .models import Category, Goods
from rest_framework import status, filters
from rest_framework.exceptions import NotFound 
from rest_framework.response import Response
from .permissions import IsAdminOrReadOnly
from django.http import Http404
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import MyTokenObtainPairSerializer
from rest_framework.pagination import PageNumberPagination


User = get_user_model()

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Goods, Category

User = get_user_model()




class GoodsPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
class NotificationPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100

class NotificationAPIView(APIView):
    permission_classes = [IsAuthenticated] 
    pagination_class = NotificationPagination
    def get(self, request):
        notifications = []

        # get recently updated prices (within the last week)

        one_week_ago = timezone.now() - timedelta(days=7)
        updated_prices = Goods.objects.filter(updated_at__gte= one_week_ago)
        for item in updated_prices:
            notifications.append({ 
                "type": "Price Update",
                "message": f"{item.name} had a price update recently.",
                "product_id": item.id,
                "product_price": item.selling_price
            })

        # goods expiring in 3months

        three_months_from_now = timezone.now().date() + timedelta(days=90)
        expiring_goods = Goods.objects.filter(expiry_date__lte=three_months_from_now)
        for item in expiring_goods:
            notifications.append({
                "type": "Expiry Alert",
                "message": f"{item.name} will expire on {item.expiry_date}.",
                "product_id": item.id,
            })
        return Response({"notifications": notifications}, status=status.HTTP_200_OK)

    def delete(self, request, product_id=None):
        if product_id:
            # remove one notification
            return Response(
                {"message": f"Notification for product {product_id} dismissed."},
                status=status.HTTP_200_OK,
            )

        # remove all
        return Response(
            {"message": "All notifications cleared."},
            status=status.HTTP_204_NO_CONTENT,
        )

class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


    def get_queryset(self):
        qs= Category.objects.all()
        if not qs.exists():
            return Category.objects.none()
        return qs
    
    def create(self, request, *args, **kwargs):
        data = request.data
        if Category.objects.filter(name=data.get('name')).exists():
            return Response({"error":"Category with this name already exists."},status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)   # validate input
        self.perform_create(serializer)             
        headers = self.get_success_headers(serializer.data)

        return Response({"message": "Category created successfully ✅", "data": serializer.data},status =status.HTTP_201_CREATED, headers =headers)

    def destroy(self,request,*args, **kwargs):
        try:
             instance = self.get_object()
        except Http404:
            raise NotFound("Category not found ❌")

        self.perform_destroy(instance)
        return Response({"message":"Category deleted successfully ✅"},status=status.HTTP_204_NO_CONTENT)

    def update(self,request,*args, **kwargs):
        try:
            instance = self.get_object()
        except Http404:
                raise NotFound("Category not found ❌")


        serializer = self.get_serializer(instance, data=request.data, partial = False)
        serializer.is_valid(raise_exception= True)
        self.perform_update(serializer)

        return Response({"message": "Category updated successfully ✅", "data": serializer.data},
            status=status.HTTP_200_OK)

        
class GoodsViewSet(ModelViewSet):
    queryset = Goods.objects.all()
    serializer_class = GoodsSerializer
    permission_classes = [IsAdminOrReadOnly,IsAuthenticated]
    pagination_class = GoodsPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "generic_name", "category__name"]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context
    
    def get_queryset(self):
        qs = Goods.objects.all()
        if not qs.exists():
            raise NotFound ("List empty!!!")
        return qs

    def create(self, request, *args, **kwargs):
        data = request.data
        if Goods.objects.filter(name = data.get('name')).exists():
            return Response ({"error":"Goods with name already exists."}, status= status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return Response({"message":"Goods Added successfully ✅", "data": serializer.data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
        except Http404:
            raise NotFound("product not found ❌")

        serializer = self.get_serializer(instance, data=request.data, partial = False)
        serializer.is_valid(raise_exception= True)
        self.perform_update(serializer)
        return Response({"message": "product updated successfully ✅", "data": serializer.data},status = status.HTTP_200_OK)

    def destroy(self,request, *args, **kwargs):
        try:
            instance = self.get_object()
        except Http404:
            raise NotFound("product not found ❌")
        
        self.perform_destroy(instance)
        return Response({"message":"product deleted successfully ✅"}, status=status.HTTP_204_NO_CONTENT)


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer

@api_view(["GET"])
@permission_classes([IsAuthenticated])  
def dashboard_stats(request):
    data = {
        "products": Goods.objects.count(),
        "categories": Category.objects.count(),
        "staff": User.objects.filter(is_staff=True).count(),
        
    }
    try:
        r = requests.get("http://127.0.0.1:8000/api/notifications/")
        if r.status_code == 200:
            notifications = r.json().get("notifications", [])
            data["notifications"] = len(notifications)
        else:
            data["notifications"] = 0
    except Exception:
        data["notifications"] = 0

    return Response(data)
    

