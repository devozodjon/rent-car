from rest_framework import status
from rest_framework.generics import ListAPIView, GenericAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.cars.models import Car, Rental
from apps.cars.paginator import CustomPageNumberPagination, PageNumberPagination
from apps.cars.serializer import CarSerializer, CarRentCreateSerializer, RentalCreateSerializer, ProfileSerializer, \
    CarRetrieveSerializer, RentalListSerializer, ReturnCarSerializer


class CarListAPIView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CarSerializer
    pagination_class = CustomPageNumberPagination
    queryset = Car.objects.all()

    def get_queryset(self):
        cars = Car.objects.all()
        brand = self.request.query_params.get("brand")
        ordering = self.request.query_params.get("ordering")
        is_available = self.request.query_params.get("is_available")

        if brand:
            cars = cars.filter(brand__icontains=brand)

        if is_available is not None:
            if is_available.lower() == 'true':
                cars = cars.filter(is_available=True)
            elif is_available.lower() == 'false':
                cars = cars.filter(is_available=False)

        if ordering in ['price_per_day', '-price_per_day']:
            cars = cars.order_by(ordering)
        return cars

class CarRentCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CarRentCreateSerializer
    queryset = Rental.objects.all()

    def post(self, request, *args, **kwargs):
        car_id = self.kwargs.get("car_id")
        user = self.request.user

        try:
            car = Car.objects.get(id=car_id)
        except Car.DoesNotExist:
            return Response(data={"message": "Car not found"}, status=status.HTTP_404_NOT_FOUND)

        if not car.is_available:
            return Response(data={"message": "This car is not available"}, status=status.HTTP_400_BAD_REQUEST)

        if user.rentals.filter(is_returned=False).exists():
            return Response(data={"message": "You already have rented car"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        total_price = serializer.validated_data['days'] * car.price_per_day
        rental = Rental.objects.create(
            user=user, total_price=total_price, car=car, **serializer.validated_data
        )

        response_serializer = RentalCreateSerializer(rental)
        return Response(data=response_serializer.data, status=status.HTTP_201_CREATED)

class ProfileAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

class CarRetrieveAPIView(GenericAPIView):
    permission_classes = [AllowAny]
    queryset = Car.objects.all()
    serializer_class = CarRetrieveSerializer

    def get(self, request, pk):
        try:
            car = self.get_queryset().get(id=pk)
        except Car.DoesNotExist:
            return Response({"detail": "Car not found"}, status=status.HTTP_404_NOT_FOUND)

        if not car.is_available:
            return Response({"message": "This car is not available"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(car)
        return Response(serializer.data, status=status.HTTP_200_OK)




class RentalListAPIView(ListAPIView):
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    serializer_class = RentalListSerializer
    queryset = Rental.objects.all()

    def get_queryset(self):
        user = self.request.user
        queryset = user.rentals.all().order_by('-created_at')
        status_param = self.request.query_params.get('status')
        ordering = self.request.query_params.get('ordering')

        if status_param:
            if status_param.lower() == 'active':
                queryset = queryset.filter(is_returned=False)
            elif status_param.lower() == 'completed':
                queryset = queryset.filter(is_returned=True)

        if ordering in ['start_date', '-start_date']:
            queryset = queryset.order_by(ordering)

        return queryset

class RentalCancelAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ReturnCarSerializer


    def post(self,request,rent_id):
        try:
            rental = request.user.rentals.get(pk=rent_id)
        except Rental.DoesNotExist:
            return Response(data={"errors": "Rental not found"},status=status.HTTP_404_NOT_FOUND)

        if rental.status in ['completed','canceleed']:
            return Response(data={"error": "Can not cancel"},status=status.HTTP_400_BAD_REQUEST)

        rental.status = 'cancel'
        rental.save()

        rental.car.is_available = True
        rental.save()

        serializer = self.get_serializer(rental)
        return Response(data={"message": "Rental cancelled","rental": serializer.data},status=status.HTTP_200_OK)

