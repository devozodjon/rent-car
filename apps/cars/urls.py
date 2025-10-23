from django.urls import path

from apps.cars.views import CarListAPIView, CarRentCreateAPIView, ProfileAPIView, CarRetrieveAPIView, RentalListAPIView, \
    RentalCancelAPIView

app_name = 'cars'

urlpatterns = [
    path('cars/',CarListAPIView.as_view()),
    path('profile/',ProfileAPIView.as_view()),
    path('<int:car_id>/rent/',CarRentCreateAPIView.as_view()),
    path('car/<int:pk>/',CarRetrieveAPIView.as_view()),
    path('rentals/',RentalListAPIView.as_view()),
    path('cancel/<int:rent_id>/',RentalCancelAPIView.as_view()),
]