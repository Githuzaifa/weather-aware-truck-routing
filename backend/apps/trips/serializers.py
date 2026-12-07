from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

MAX_DAYS_AHEAD = 14
GRACE_HOURS = 2


class AnalyzeTripSerializer(serializers.Serializer):
    origin = serializers.CharField(max_length=200)
    destination = serializers.CharField(max_length=200)
    departure = serializers.DateTimeField()
    weight_lbs = serializers.IntegerField(min_value=1, max_value=150000)
    spacing_miles = serializers.ChoiceField(choices=[10, 25, 50], default=25)

    def validate_departure(self, value):
        now = timezone.now()
        if value < now - timedelta(hours=GRACE_HOURS):
            raise serializers.ValidationError('Departure time is in the past.')
        if value > now + timedelta(days=MAX_DAYS_AHEAD):
            raise serializers.ValidationError(f'Forecasts only reach {MAX_DAYS_AHEAD} days ahead.')
        return value

    def validate(self, attrs):
        if attrs['origin'].strip().lower() == attrs['destination'].strip().lower():
            raise serializers.ValidationError('Origin and destination need to be different places.')
        return attrs
