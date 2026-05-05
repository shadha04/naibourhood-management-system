from rest_framework import serializers
from .models import Reg, VolunteerProfile, Request, Report


# =========================
# 🔹 USER / REGISTER
# =========================
class RegSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reg
        fields = [
            'id',
            'username',
            'password',
            'email',
            'phone',
            'address',
            'age',
            'location',
            'role',
            'is_active',
        ]
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = Reg(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def get_assigned_users(self, obj):
        users = obj.assigned_users.all()
        return [u.username for u in users]


# =========================
# 🔹 VOLUNTEER PROFILE
# =========================
class VolunteerSerializer(serializers.ModelSerializer):
    class Meta:
        model = VolunteerProfile
        fields = ['license']


# =========================
# 🔹 REQUEST
# =========================
class RequestSerializer(serializers.ModelSerializer):
    volunteer_name = serializers.CharField(
        source='volunteer.username',
        read_only=True
    )

    class Meta:
        model = Request
        fields = '__all__'


# =========================
# 🔹 REPORT (🔥 THIS FIXES YOUR ISSUE)
# =========================
class ReportSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(
        source='request.user.username',
        read_only=True
    )

    class Meta:
        model = Report
        fields = '__all__'