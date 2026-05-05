from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.response import Response
from .serializers import RegSerializer, VolunteerSerializer,RequestSerializer
from .models import VolunteerProfile, Reg,Request,Report
from django.contrib.auth import authenticate

@api_view(['POST'])
def reg(request):
    serializer = RegSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()

        if user.role == 'volunteer':
            license_file = request.FILES.get('license')
            VolunteerProfile.objects.create(user=user, license=license_file)
            user.is_active = False

        else:
            user.is_active = True

        user.save()

        return Response({"message": "Registered successfully"}, status=201)

    return Response(serializer.errors, status=400)



@api_view(['POST'])
def log(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user is None:
        return Response({"error": "Invalid credentials"}, status=400)

    if not user.is_active:
        return Response({"error": "Account not approved"}, status=403)

    return Response({
        "role": user.role,
        "user_id": user.id,
        "is_admin": user.is_superuser
    })


@api_view(['GET'])
def volview(request):
    # ✅ ONLY pending volunteers (NOT approved)
    volunteers = VolunteerProfile.objects.select_related('user').filter(user__is_active=False)

    data = []
    for v in volunteers:
        data.append({
            "id": v.user.id,
            "username": v.user.username,
            "email": v.user.email,
            "phone": v.user.phone,
            "location": v.user.location,
            "is_active": v.user.is_active,
            "license": v.license.url if v.license else None
        })

    return Response(data, status=200)

@api_view(['POST'])
def approve_volunteer(request, user_id):
    try:
        user = Reg.objects.get(id=user_id, role='volunteer')
        user.is_active = True
        user.save()
        return Response({"message": "Volunteer approved"})
    except Reg.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

@api_view(['GET'])
def approved_volunteers(request):
    volunteers = VolunteerProfile.objects.select_related('user').filter(user__is_active=True)

    data = []
    for v in volunteers:
        data.append({
            "id": v.user.id,
            "username": v.user.username,
            "email": v.user.email,
            "phone": v.user.phone,
            "location": v.user.location,
            "license": v.license.url if v.license else None
        })

    return Response(data)

from django.contrib.auth import get_user_model

User = get_user_model()

# views.py

@api_view(['GET'])
def all_users(request):
    users = User.objects.filter(role='user')
    data = []
    for u in users:
        data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "age": u.age,
            "phone": getattr(u, 'phone', ''),
            "location": getattr(u, 'location', ''),
            "is_active": u.is_active, # Added this
        })
    return Response(data)

@api_view(['POST'])
def toggle_user_status(request, user_id):
    try:
        user = Reg.objects.get(id=user_id, role='user')
        user.is_active = not user.is_active
        user.save()
        return Response({"is_active": user.is_active}, status=200)
    except Reg.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

@api_view(['DELETE'])
def delete_user(request, id):
    try:
        user = User.objects.get(id=id)
        user.delete()
        return Response({"detail": "User deleted"})
    except User.DoesNotExist:
        return Response({"detail": "User not found"}, status=404)
    


@api_view(['DELETE'])
def delete_volunteer(request, user_id):
    try:
        user = Reg.objects.get(id=user_id, role='volunteer')
        user.delete()
        return Response({"detail": "Volunteer deleted"}, status=200)
    except Reg.DoesNotExist:
        return Response({"detail": "Volunteer not found"}, status=404)
    




from django.db.models import Q


@api_view(['GET'])
def search_users(request):
    query = request.GET.get('q', '')  # get search query from URL
    users = Reg.objects.filter(role='user')  # filter only normal users

    if query:
        # Filter using Q objects for OR condition
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(location__icontains=query)
        )

    # Prepare response
    data = []
    for u in users:
        data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "phone": u.phone,
            "location": u.location,
            "is_active": u.is_active,
        })
    return Response(data)

@api_view(['GET'])
def search_volunteers(request):
    query = request.GET.get('q', '')
    volunteers = VolunteerProfile.objects.select_related('user').filter(user__is_active=True)

    if query:
        volunteers = volunteers.filter(
            user__username__icontains=query
        ) | volunteers.filter(
            user__email__icontains=query
        ) | volunteers.filter(
            user__location__icontains=query
        )

    data = []
    for v in volunteers:
        data.append({
            "id": v.user.id,
            "username": v.user.username,
            "email": v.user.email,
            "phone": v.user.phone,
            "location": v.user.location,
            "license": v.license.url if v.license else None
        })

    return Response(data)


@api_view(['GET'])
def search_volunteers_all(request):
    query = request.GET.get('q', '')

    # ✅ ONLY pending volunteers
    volunteers = VolunteerProfile.objects.select_related('user').filter(user__is_active=False)

    if query:
        volunteers = volunteers.filter(
            Q(user__username__icontains=query) |
            Q(user__email__icontains=query) |
            Q(user__location__icontains=query)
        )

    data = []
    for v in volunteers:
        data.append({
            "id": v.user.id,
            "username": v.user.username,
            "email": v.user.email,
            "phone": v.user.phone,
            "location": v.user.location,
            "is_active": v.user.is_active,
            "license": v.license.url if v.license else None
        })

    return Response(data)

@api_view(['POST'])
def create_request(request):
    serializer = RequestSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(status='pending')
        return Response(serializer.data, status=201)

    return Response(serializer.errors, status=400)



@api_view(['GET'])
def all_requests(request):
    requests = Request.objects.select_related('user', 'volunteer')

    data = []
    for r in requests:
        data.append({
            "id": r.id,
            "user": r.user.username,
            "type": r.type,
            "description": r.description,
            "location": r.location,
            "status": r.status,
            "volunteer_id": r.volunteer.id if r.volunteer else None,
            "volunteer_name": r.volunteer.username if r.volunteer else None
        })

    return Response(data)

@api_view(['POST'])
def assign_volunteer(request, request_id):
    try:
        req = Request.objects.get(id=request_id)
        volunteer_id = request.data.get('volunteer_id')

        volunteer = Reg.objects.get(id=volunteer_id, role='volunteer')

        req.volunteer = volunteer
        req.status = 'assigned'
        req.save()

        return Response({"message": "Volunteer assigned"})
    except Exception as e:
        return Response({"error": str(e)}, status=400)
    
@api_view(['POST'])
def update_request_status(request, request_id):
    try:
        req = Request.objects.get(id=request_id)
        status_val = request.data.get('status')

        req.status = status_val
        req.save()

        return Response({"message": "Status updated"})
    
    except Exception as e:
        return Response({"error": str(e)}, status=400)



@api_view(['GET'])
def request_stats(request):
    total = Request.objects.count()
    pending = Request.objects.filter(status='pending').count()
    assigned = Request.objects.filter(status='assigned').count()
    completed = Request.objects.filter(status='completed').count()

    return Response({
        "total": total,
        "pending": pending,
        "assigned": assigned,
        "completed": completed
    })

@api_view(['POST'])
def create_report(request):
    req_id = request.data.get('request_id')
    volunteer_id = request.data.get('volunteer_id')
    description = request.data.get('description')

    try:
        req = Request.objects.get(id=req_id)
        vol = Reg.objects.get(id=volunteer_id)

        # ✅ prevent duplicate report
        if Report.objects.filter(request=req, volunteer=vol).exists():
            return Response({"error": "Report already submitted"}, status=400)

        Report.objects.create(
            request=req,
            volunteer=vol,
            description=description
        )

        return Response({"message": "Report submitted"})
    except Exception as e:
        return Response({"error": str(e)}, status=400)
    
@api_view(['GET'])
def get_reports(request):
    reports = Report.objects.select_related('request__user', 'volunteer')

    data = []
    for r in reports:
        data.append({
            "id": r.id,
            "user": r.request.user.username,
            "volunteer": r.volunteer.username,
            "description": r.description,
            "created_at": r.created_at
        })

    return Response(data)

@api_view(['GET'])
def my_requests(request):
    user_id = request.GET.get('user_id')

    if not user_id:
        return Response({"error": "User ID required"}, status=400)

    requests = Request.objects.filter(
        volunteer_id=user_id,
        status='assigned'   # ✅ ONLY ASSIGNED
    )

    data = []
    for r in requests:
        data.append({
            "id": r.id,
            "user": r.user.username,
            "description": r.description,
            "location": r.location,
            "status": r.status
        })

    return Response(data)

# views.py
@api_view(['GET'])
def volunteer_dashboard_stats(request):
    user_id = request.GET.get('user_id')  # logged-in volunteer id

    total_assigned = Request.objects.filter(volunteer_id=user_id).count()
    pending = Request.objects.filter(volunteer_id=user_id, status='pending').count()
    completed = Request.objects.filter(volunteer_id=user_id, status='completed').count()

    total_users = Reg.objects.filter(role='user').count()
    total_volunteers = Reg.objects.filter(role='volunteer', is_active=True).count()

    return Response({
        "total_assigned": total_assigned,
        "pending": pending,
        "completed": completed,
        "total_users": total_users,
        "total_volunteers": total_volunteers
    })


# views.py
@api_view(['GET'])
def get_profile(request, user_id):
    try:
        user = Reg.objects.get(id=user_id)

        profile_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "location": user.location,
            "role": user.role,
            "license": None,  # default
        }

        # ✅ Add volunteer fields if role is volunteer
        if user.role == 'volunteer':
            try:
                v_profile = VolunteerProfile.objects.get(user=user)
                profile_data["license"] = v_profile.license.url if v_profile.license else None
                # Add any other VolunteerProfile fields here
            except VolunteerProfile.DoesNotExist:
                pass

        return Response(profile_data)
    except Reg.DoesNotExist:
        return Response({"error": "User not found"}, status=404)


@api_view(['PUT'])
def update_profile(request, user_id):
    try:
        user = Reg.objects.get(id=user_id)

        # Update user fields
        user.username = request.data.get('username', user.username)
        user.email = request.data.get('email', user.email)
        user.phone = request.data.get('phone', user.phone)
        user.location = request.data.get('location', user.location)
        user.save()

        # If you want to allow updating license
        if 'license' in request.FILES:
            vol_profile = VolunteerProfile.objects.get(user=user)
            vol_profile.license = request.FILES['license']
            vol_profile.save()

        serializer = RegSerializer(user)
        return Response(serializer.data, status=200)

    except Reg.DoesNotExist:
        return Response({"error": "User not found"}, status=404)
    
@api_view(['GET'])
def completed_requests(request):
    user_id = request.GET.get('user_id')

    if not user_id:
        return Response({"error": "User ID required"}, status=400)

    requests = Request.objects.filter(
        volunteer_id=user_id,
        status='completed'   # ✅ ONLY COMPLETED
    )

    data = []
    for r in requests:
        data.append({
            "id": r.id,
            "user": r.user.username,
            "description": r.description,
            "location": r.location
        })
    return Response(data)


@api_view(['POST'])
def update_status(request):
    req_id = request.data.get('id')
    status_val = request.data.get('status')

    if not req_id or not status_val:
        return Response({"error": "Missing data"}, status=400)

    try:
        req = Request.objects.get(id=req_id)
        req.status = status_val   # ✅ change to completed
        req.save()

        return Response({"message": "Status updated"})
    except Request.DoesNotExist:
        return Response({"error": "Request not found"}, status=404)


@api_view(['GET'])
def my_reports(request, volunteer_id):
    """
    Get all reports submitted by a specific volunteer
    """
    try:
        volunteer = Reg.objects.get(id=volunteer_id, role='volunteer')
    except Reg.DoesNotExist:
        return Response({"error": "Volunteer not found"}, status=404)

    reports = Report.objects.filter(volunteer=volunteer).select_related('request__user')

    data = []
    for r in reports:
        data.append({
            "id": r.id,
            "request_id": r.request.id,
            "user_name": r.request.user.username,
            "request_description": r.request.description,
            "request_location": r.request.location,
            "description": r.description,
            "created_at": r.created_at
        })

    return Response(data)


@api_view(['GET'])
def get_user_requests(request, user_id):
    reqs = Request.objects.filter(user_id=user_id).order_by('-id')

    serializer = RequestSerializer(reqs, many=True)
    return Response(serializer.data)




@api_view(['POST'])
def add_family(request):
    data = request.data

    user = Reg.objects.create_user(
        username=data.get('username'),
        password=data.get('password'),
        email=data.get('email'),
        phone=data.get('phone'),
        role='family',
        is_active=True
    )

    return Response({"message": "Family member created"})


# =========================
# GET ALL FAMILY MEMBERS
# =========================
@api_view(['GET'])
def family_users(request):
    users = Reg.objects.filter(role='family')

    data = []
    for u in users:
        data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "phone": u.phone,
            "is_active": u.is_active,

            # ⭐ IMPORTANT FIX
            "assigned_users": [
                {
                    "id": user.id,
                    "username": user.username
                }
                for user in u.assigned_users.all()
            ]
        })

    return Response(data)


@api_view(['POST'])
def assign_family(request):
    user_id = request.data.get('user_id')
    family_id = request.data.get('family_id')

    try:
        user = Reg.objects.get(id=user_id, role='user')
        family = Reg.objects.get(id=family_id, role='family')

        # ⭐ assign family to user
        user.family_member = family
        user.save()

        return Response({"message": "Family assigned successfully"})

    except Exception as e:
        return Response({"error": str(e)}, status=400)
# =========================
# BLOCK / UNBLOCK FAMILY
# =========================
@api_view(['POST'])
def toggle_family_status(request, user_id):
    try:
        user = Reg.objects.get(id=user_id, role='family')
        user.is_active = not user.is_active
        user.save()

        return Response({
            "message": "Updated",
            "is_active": user.is_active
        })
    except Reg.DoesNotExist:
        return Response({"error": "Not found"}, status=404)


# =========================
# DELETE FAMILY MEMBER
# =========================
@api_view(['DELETE'])
def delete_family(request, user_id):
    try:
        user = Reg.objects.get(id=user_id, role='family')
        user.delete()
        return Response({"message": "Deleted"})
    except Reg.DoesNotExist:
        return Response({"error": "Not found"}, status=404)





    
