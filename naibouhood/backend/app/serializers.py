from rest_framework import serializers
from .models import Reg, VolunteerProfile, Request, Report, EmergencyContact

# =========================
# 🔹 USER / REGISTER
# =========================
from rest_framework import serializers
from .models import Reg, VolunteerProfile, Request, Report, EmergencyContact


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
            'password': {
                'write_only': True
            }
        }

    # =========================
    # USERNAME
    # =========================
    def validate_username(self, value):

        if not value:
            raise serializers.ValidationError(
                "Username is required"
            )

        if len(value) < 3:
            raise serializers.ValidationError(
                "Username must be at least 3 characters"
            )

        if Reg.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "Username already exists"
            )

        return value

    # =========================
    # PASSWORD
    # =========================
    def validate_password(self, value):

        if not value:
            raise serializers.ValidationError(
                "Password is required"
            )

        if len(value) < 6:
            raise serializers.ValidationError(
                "Password must be at least 6 characters"
            )

        return value

    # =========================
    # EMAIL
    # =========================
    def validate_email(self, value):

        if not value:
            raise serializers.ValidationError(
                "Email is required"
            )

        if Reg.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "Email already exists"
            )

        return value

    # =========================
    # PHONE
    # =========================
    def validate_phone(self, value):

        if not value:
            raise serializers.ValidationError(
                "Phone is required"
            )

        if not value.isdigit():
            raise serializers.ValidationError(
                "Phone must contain numbers only"
            )

        if len(value) != 10:
            raise serializers.ValidationError(
                "Phone must be 10 digits"
            )

        return value

    # =========================
    # ADDRESS
    # =========================
    def validate_address(self, value):

        if not value:
            raise serializers.ValidationError(
                "Address is required"
            )

        if len(value.strip()) < 5:
            raise serializers.ValidationError(
                "Enter valid address"
            )

        return value

    # =========================
    # AGE
    # =========================
    def validate_age(self, value):

        if not value:
            raise serializers.ValidationError(
                "Age is required"
            )

        if int(value) < 18:
            raise serializers.ValidationError(
                "Age must be above 18"
            )

        return value

    # =========================
    # LOCATION
    # =========================
    def validate_location(self, value):

        if not value:
            raise serializers.ValidationError(
                "Location is required"
            )

        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                "Enter valid location"
            )

        return value

    # =========================
    # ROLE
    # =========================
    def validate_role(self, value):

        if not value:
            raise serializers.ValidationError(
                "Role is required"
            )

        if value not in ['user', 'volunteer']:
            raise serializers.ValidationError(
                "Invalid role selected"
            )

        return value

    # =========================
    # CREATE USER
    # =========================
    def create(self, validated_data):

        password = validated_data.pop('password')

        user = Reg(**validated_data)

        user.set_password(password)

        user.save()

        return user

    # OPTIONAL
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
# 🔹 REPORT
# =========================
class ReportSerializer(serializers.ModelSerializer):

    user_name = serializers.CharField(
        source='request.user.username',
        read_only=True
    )

    class Meta:

        model = Report

        fields = '__all__'


# =========================
# 🔹 EMERGENCY CONTACT
# =========================
class EmergencyContactSerializer(serializers.ModelSerializer):

    class Meta:

        model = EmergencyContact

        fields = '__all__'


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
        
class EmergencyContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyContact
        fields = '__all__'