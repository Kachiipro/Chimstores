from rest_framework import serializers
from inventory.models import Goods,Category
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate


user = get_user_model()


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = user.EMAIL_FIELD  # 👈 tells JWT to use email

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        # Authenticate with email
        user = authenticate(
            request=self.context.get("request"),
            email=email,
            password=password
        )

        if not user:
            raise serializers.ValidationError("Invalid email or password")

        data = super().validate(attrs)

        # Add extra info to token response
        data.update({
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
        })
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["is_staff"] = user.is_staff
        token["is_superuser"] = user.is_superuser
        token["username"] = user.username
        return token

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class GoodsSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    class Meta:
        model = Goods
        fields = fields = ["id", "name", "category","category_name","generic_name","pkt_price","quantity", "selling_price", "cost_price", "expiry_date"]
    def get_category_name(self, obj):
        return obj.category.name if obj.category else None
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        user = self.context['request'].user

        if user.is_staff and not user.is_superuser:
            representation.pop('cost_price',None)
        return representation

    def validate(self, data):
        """ Prevent staff from editing cost_price """
        user = self.context['request'].user
        if user.is_staff and not user.is_superuser:
            data.pop('cost_price', None)  # Ignore staff input
        return data


    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("Quantity cannot be negative.")
        return value
    
    def validate_cost_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Cost price cannot be negative.")
        return value

    def validate_selling_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Selling price cannot be negative.")
        return value
    
    def validate(self, data):
        if data['pkt_price'] < data['cost_price']:
            raise serializers.ValidationError("Selling price cannot be less than cost price.")
        return data
    
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token["email"] = user.email
        token["is_staff"] = user.is_staff
        token["is_superuser"] = user.is_superuser
        token["username"] = user.username
        return token