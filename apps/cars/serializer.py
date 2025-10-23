from rest_framework import serializers

from apps.cars.models import Car, Rental, User


class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = ['id', 'brand', 'model', 'year', 'price_per_day']


class CarRentCreateSerializer(serializers.ModelSerializer):
    cars = CarSerializer(read_only=True)

    class Meta:
        model = Rental
        fields = ['cars', 'start_date', 'days', 'payment_method']


class RentalCreateSerializer(serializers.ModelSerializer):
    cars = CarSerializer(read_only=True)

    class Meta:
        model = Rental
        fields = '__all__'


class ProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    rentals_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id','email','username','full_name','rentals_count']

    @staticmethod
    def get_full_name(obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    @staticmethod
    def get_rentals_count(obj):
        return obj.rentals.count()

class CarRetrieveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = "__all__"


class RentalListSerializer(serializers.ModelSerializer):
    cars = CarSerializer(read_only=True)

    class Meta:
        model = Rental
        fields = ['id', 'cars', 'start_date', 'end_date', 'total_price', 'is_returned', 'created_at']

class ReturnCarSerializer(serializers.ModelSerializer):
    cars = CarSerializer(read_only=True)

    class Meta:
        model = Rental
        fields = ['id', 'cars', 'start_date', 'end_date', 'total_price', 'status', 'is_returned']
        read_only_fields = ['id', 'cars', 'start_date', 'end_date', 'total_price', 'is_returned']