from django.urls import path

from . import views

urlpatterns = [
    path('analyze/', views.AnalyzeTripView.as_view(), name='analyze-trip'),
    path('<str:trip_id>/heatmap/', views.HeatmapView.as_view(), name='trip-heatmap'),
]
