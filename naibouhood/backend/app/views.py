from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.response import Response
from .serializers import RegSerializer,RequestSerializer,EmergencyContactSerializer
from .models import VolunteerProfile, Reg,Request,Report,EmergencyContact
from django.contrib.auth import authenticate
import random


@api_view(['POST'])
def reg(request):
    serializer = RegSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()

        # ✅ FORCE ROLE SAFETY
        if not user.role:
            user.role = 'user'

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

    return Response({
        "role": user.role,
        "user_id": user.id,
        "is_admin": user.is_superuser,
        "is_active": user.is_active,
        "username": user.username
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
    users = Reg.objects.filter(role='user')

    data = []
    for u in users:
        data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "age": u.age,
            "phone": u.phone,
            "location": u.location,
            "is_active": u.is_active,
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
        user.is_active = False
        user.save()

        return Response({"detail": "Volunteer deactivated"}, status=200)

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

    emergency_contacts = EmergencyContact.objects.count()  # ✅ ADD THIS

    return Response({
        "total": total,
        "pending": pending,
        "assigned": assigned,
        "completed": completed,
        "emergency_contacts": emergency_contacts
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
    "phone": r.user.phone,   # ✅ ADD THIS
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


@api_view(['GET'])
def get_profile(request, user_id):

    try:
        user = Reg.objects.get(id=user_id)

        # ================= USER + VOLUNTEER =================
        if user.role in ['user', 'volunteer']:

            profile_data = {

                "id": user.id,

                "username": user.username,

                "email": user.email,

                "phone": user.phone,

                "role": user.role,

                "age": user.age,

                "address": user.address,

                "location": user.location,
            }

        # ================= EMERGENCY CONTACT =================
        elif user.role == 'emergency contact':

            try:

                emergency = EmergencyContact.objects.get(
                    login_account=user
                )

                profile_data = {

                    "id": user.id,

                    # LOGIN DETAILS
                    "username": user.username,

                    "email": emergency.email,

                    "phone": emergency.phone,

                    "role": user.role,

                    # EMERGENCY CONTACT DETAILS
                    "name": emergency.name,

                    "age": emergency.age,

                    "address": emergency.address,

                    "relationship": emergency.relationship,

                    "location": emergency.location,

                    # LINKED USER
                    "contact_for": emergency.user.username,
                }

            except EmergencyContact.DoesNotExist:

                profile_data = {

                    "id": user.id,

                    "username": user.username,

                    "email": user.email,

                    "phone": user.phone,

                    "role": user.role
                }

        # ================= OTHER =================
        else:

            profile_data = {

                "id": user.id,

                "username": user.username,

                "email": user.email,

                "phone": user.phone,

                "role": user.role
            }

        return Response(profile_data)

    except Reg.DoesNotExist:

        return Response(
            {"error": "User not found"},
            status=404
        )


@api_view(['PUT'])
def update_profile(request, user_id):

    try:

        user = Reg.objects.get(id=user_id)

        # ================= COMMON FIELDS =================
        user.username = request.data.get(
            'username',
            user.username
        )

        user.email = request.data.get(
            'email',
            user.email
        )

        user.phone = request.data.get(
            'phone',
            user.phone
        )

        user.age = request.data.get(
            'age',
            user.age
        )

        user.address = request.data.get(
            'address',
            user.address
        )

        user.location = request.data.get(
            'location',
            user.location
        )

        # ================= PASSWORD =================
        new_password = request.data.get('password')

        if new_password and new_password.strip() != "":
            user.set_password(new_password)

        user.save()

        # ================= EMERGENCY CONTACT =================
        if user.role == 'emergency contact':

            try:

                emergency = EmergencyContact.objects.get(
                    login_account=user
                )

                emergency.name = request.data.get(
                    'contact_name',
                    emergency.name
                )

                emergency.email = request.data.get(
                    'email',
                    emergency.email
                )

                emergency.phone = request.data.get(
                    'phone',
                    emergency.phone
                )

                emergency.age = request.data.get(
                    'age',
                    emergency.age
                )

                emergency.address = request.data.get(
                    'address',
                    emergency.address
                )

                emergency.location = request.data.get(
                    'location',
                    emergency.location
                )

                # ✅ RELATIONSHIP
                emergency.relationship = request.data.get(
                    'relationship',
                    emergency.relationship
                )

                emergency.save()

            except EmergencyContact.DoesNotExist:
                pass

        return Response(
            {"message": "Profile updated"},
            status=200
        )

    except Reg.DoesNotExist:

        return Response(
            {"error": "User not found"},
            status=404
        )
    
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

# =========================
# EMERGENCY CONTACT
# =========================

@api_view(['POST'])
def add_emergency_contact(request):

    user_id = request.data.get('user')

    if EmergencyContact.objects.filter(user_id=user_id).exists():
        return Response({"error": "Already exists"}, status=400)

    try:
        main_user = Reg.objects.get(id=user_id)

        password = "EM" + str(random.randint(1000, 9999))
        email = request.data.get('email')

        # create login account
        em_user = Reg.objects.create_user(
            username=email,
            email=email,
            password=password,
            role='emergency contact',
            is_active=True
        )

        # create emergency contact
        contact = EmergencyContact.objects.create(
            user=main_user,
            login_account=em_user,
            name=request.data.get('name'),
            email=email,
            phone=request.data.get('phone'),
            age=request.data.get('age'),
            address=request.data.get('address'),
            location=request.data.get('location'),
            relationship=request.data.get('relationship')
        )

        return Response({
            "message": "Created",
            "email": email,
            "password": password
        }, status=201)

    except Exception as e:
        return Response({"error": str(e)}, status=400)
        
@api_view(['DELETE'])
def delete_emergency_contact(request, user_id):

    try:
        contact = EmergencyContact.objects.get(user_id=user_id)

        contact.delete()

        return Response(
            {"message": "Emergency contact deleted"},
            status=200
        )

    except EmergencyContact.DoesNotExist:

        return Response(
            {"error": "Contact not found"},
            status=404
        )
        
@api_view(['GET'])
def all_emergency_contacts(request):

    contacts = EmergencyContact.objects.select_related('user')

    data = []

    for c in contacts:

        data.append({

            "id": c.id,

            # USER DETAILS
            "user_id": c.user.id,
            "username": c.user.username,
            "user_email": c.user.email,
            "user_phone": c.user.phone,
            "user_location": c.user.location,

            # EMERGENCY CONTACT DETAILS
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "age": c.age,
            "address": c.address,
            "location": c.location,
            "relationship": c.relationship

        })

    return Response(data)


@api_view(['PUT'])
def update_emergency_contact(request, user_id):

    try:

        contact = EmergencyContact.objects.get(user_id=user_id)

        # ✅ UPDATE DETAILS
        contact.name = request.data.get('name')
        contact.email = request.data.get('email')
        contact.phone = request.data.get('phone')
        contact.age = request.data.get('age')
        contact.address = request.data.get('address')
        contact.location = request.data.get('location')
        contact.relationship = request.data.get('relationship')

        # ✅ BLOCK / UNBLOCK LOGIN
        is_active = request.data.get('is_active')

        if is_active is not None:

            contact.login_account.is_active = is_active
            contact.login_account.save()

        contact.save()

        serializer = EmergencyContactSerializer(contact)

        return Response({

            "message": "Updated",

            "is_active": contact.login_account.is_active,

            "data": serializer.data

        })

    except EmergencyContact.DoesNotExist:

        return Response(
            {"error": "Contact not found"},
            status=404
        )
        
@api_view(['GET'])
def get_emergency_contact(request, user_id):

    try:
        contact = EmergencyContact.objects.get(user_id=user_id)

        serializer = EmergencyContactSerializer(contact)

        data = serializer.data

        # ✅ SEND BLOCK STATUS
        data['is_active'] = contact.login_account.is_active

        return Response(data)

    except EmergencyContact.DoesNotExist:

        return Response(
            {"error": "No emergency contact"},
            status=404
        )
        
@api_view(['GET'])
def emergency_alerts(request, user_id):

    try:

        # logged in emergency account
        em_user = Reg.objects.get(id=user_id)

        # linked main user
        emergency = EmergencyContact.objects.get(
            login_account=em_user
        )

        # ONLY PENDING + ASSIGNED
        requests = Request.objects.filter(
            user=emergency.user
        ).exclude(
            status='completed'
        ).order_by('-id')

        data = []

        for r in requests:

            data.append({

    "id": r.id,

    # ✅ ADD USER
    "user": r.user.username,

    "type": r.type,

    "description": r.description,

    "location": r.location,

    "status": r.status,

    "volunteer": r.volunteer.username if r.volunteer else "Not Assigned"

})

        return Response(data)

    except Exception as e:

        return Response(
            {"error": str(e)},
            status=400
        )
        
@api_view(['GET'])
def emergency_completed_requests(request, user_id):

    try:

        emergency = EmergencyContact.objects.get(
            login_account_id=user_id
        )

        requests = Request.objects.filter(
            user=emergency.user,
            status='completed'
        ).order_by('-id')

        data = []

        for r in requests:

            # ✅ GET REPORT
            report = Report.objects.filter(
                request=r
            ).first()

            data.append({

                "id": r.id,

                "user": r.user.username,

                "type": r.type,

                "description": r.description,

                "location": r.location,

                # ✅ STATUS
                "status": r.status,

                # ✅ REPORT
                "report": report.description if report else "No Report",

                # ✅ DATE
                "completed_at": report.created_at if report else None

            })

        return Response(data)

    except EmergencyContact.DoesNotExist:

        return Response(
            {"error": "Emergency contact not found"},
            status=404
        )
        
@api_view(['GET'])
def user_dashboard_stats(request):

    user_id = request.GET.get('user_id')

    total = Request.objects.filter(
        user_id=user_id
    ).count()

    pending = Request.objects.filter(
        user_id=user_id
    ).exclude(
        status='completed'
    ).count()

    completed = Request.objects.filter(
        user_id=user_id,
        status='completed'
    ).count()

    return Response({
        "total": total,
        "pending": pending,
        "completed": completed
    })
    
@api_view(['GET'])
def emergency_dashboard_stats(request):

    user_id = request.GET.get('user_id')

    try:

        # logged in emergency account
        em_user = Reg.objects.get(id=user_id)

        # linked main user
        emergency = EmergencyContact.objects.get(
            login_account=em_user
        )

        main_user = emergency.user

        # TOTAL REQUESTS
        total_requests = Request.objects.filter(
            user=main_user
        ).count()

        # ACTIVE ALERTS
        active_alerts = Request.objects.filter(
            user=main_user
        ).exclude(
            status='completed'
        ).count()

        # COMPLETED
        completed_requests = Request.objects.filter(
            user=main_user,
            status='completed'
        ).count()

        # ASSIGNED
        assigned_requests = Request.objects.filter(
            user=main_user,
            status='assigned'
        ).count()

        # PENDING
        pending_requests = Request.objects.filter(
            user=main_user,
            status='pending'
        ).count()

        return Response({

            "total_requests": total_requests,

            "active_alerts": active_alerts,

            "completed_requests": completed_requests,

            "assigned_requests": assigned_requests,

            "pending_requests": pending_requests,

            "contact_name": emergency.name,

            "main_user": main_user.username

        })

    except Exception as e:

        return Response(
            {"error": str(e)},
            status=400
        )