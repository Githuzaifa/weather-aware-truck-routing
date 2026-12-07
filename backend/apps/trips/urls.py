from django.urls import path

from . import views

urlpatterns = [
    path('analyze/', views.AnalyzeTripView.as_view(), name='analyze-trip'),
]
