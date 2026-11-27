from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.views.decorators.http import require_POST
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from django.http import HttpResponse
from django.utils import timezone

from .models import Member, Event , EventRegistration
from .forms import SignupForm, MemberForm, EventForm, EventRegistrationForm
from django.db.models import Sum, Count


def home(request):
    return render(request,"index.html")

def about(request):
    return render(request,"about.html")

def gallery(request):
    return render(request,'gallery.html')

def events(request):
    today = timezone.localdate()

    all_events = Event.objects.filter(
        is_published=True,
        event_date__gte=today
    )

    featured_event = all_events.filter(
        is_featured=True
    ).first()

    context = {
        'events': all_events,
        'featured_event': featured_event,
    }

    return render(request, 'events.html', context)

def contact(request):
    return render(request,'contact.html')

def login_view(request):
    return render(request,'login.html')

def signup(request):
    return render(request,'signup.html')

#Event Detail view
def event_detail(request, event_id):
    event = get_object_or_404(
        Event,
        id=event_id,
        is_published=True
    )

    today = timezone.localdate()

    related_events = Event.objects.filter(
        is_published=True,
        event_date__gte=today
    ).exclude(
        id=event.id
    ).order_by('event_date', 'start_time')[:3]

    context = {
        'event': event,
        'related_events': related_events,
    }

    return render(request, 'event_detail.html', context)


# View members, search, filter and add members
@staff_member_required(login_url='login')
def members(request):

    if request.method == 'POST':
        form = MemberForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Member added successfully!')
            return redirect('members')
    else:
        form = MemberForm()

    member_list = Member.objects.all()

    # Search
    search_query = request.GET.get('search', '').strip()

    if search_query:
        member_list = member_list.filter(
            Q(full_name__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    # Ministry filter
    ministry = request.GET.get('ministry', '')

    if ministry:
        member_list = member_list.filter(ministry=ministry)

    # Status filter
    status = request.GET.get('status', '')

    if status:
        member_list = member_list.filter(status=status)

    # Statistics use all records, not just filtered records
    all_members = Member.objects.all()

    context = {
        'members': member_list,
        'form': form,
        'search_query': search_query,
        'selected_ministry': ministry,
        'selected_status': status,
        'total_members': all_members.count(),
        'active_members': all_members.filter(status='Active').count(),
        'inactive_members': all_members.filter(status='Inactive').count(),
        'pending_members': all_members.filter(status='Pending').count(),
        'ministries': Member.MINISTRY_CHOICES,
    }

    return render(request, 'members.html', context)


# Edit member
@staff_member_required(login_url='login')
def edit_member(request, member_id):

    member = get_object_or_404(Member, id=member_id)

    if request.method == 'POST':
        form = MemberForm(request.POST, instance=member)

        if form.is_valid():
            form.save()
            messages.success(request, 'Member updated successfully!')
            return redirect('members')
    else:
        form = MemberForm(instance=member)

    return render(request, 'edit_member.html', {
        'form': form,
        'member': member
    })

# Detail View of a member
@staff_member_required(login_url='login')
def member_detail(request, member_id):
    member = get_object_or_404(Member, id=member_id)

    context = {
        'member': member,
    }

    return render(request, 'member_detail.html', context)


# Delete member
@staff_member_required(login_url='login')
@require_POST
def delete_member(request, member_id):

    member = get_object_or_404(Member, id=member_id)
    member.delete()

    messages.success(request, 'Member deleted successfully!')

    return redirect('members')



# Export church members to Excel
@staff_member_required(login_url='login')
def export_members(request):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Church Members'

    # Excel column headings
    headers = [
        'S.No',
        'Full Name',
        'Phone Number',
        'Email Address',
        'Ministry',
        'Joined Date',
        'Membership Status',
        'Additional Notes'
    ]

    sheet.append(headers)

    # Fetch all members from database
    members_data = Member.objects.all()

    for index, member in enumerate(members_data, start=1):

        sheet.append([
            index,
            member.full_name,
            member.phone,
            member.email,
            member.ministry,
            member.joined_date.strftime('%d-%m-%Y'),
            member.status,
            member.notes
        ])

    # Style Excel headings
    for cell in sheet[1]:

        cell.font = Font(
            bold=True,
            color='FFFFFF'
        )

        cell.fill = PatternFill(
            start_color='172554',
            end_color='172554',
            fill_type='solid'
        )

        cell.alignment = Alignment(
            horizontal='center'
        )

    # Set column widths
    widths = [10, 25, 18, 30, 18, 18, 20, 35]

    for index, width in enumerate(widths, start=1):
        column = sheet.cell(
            row=1,
            column=index
        ).column_letter

        sheet.column_dimensions[column].width = width

    # Prepare HTTP response
    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet'
        )
    )

    filename = (
        f"Assembly_Church_Members_"
        f"{timezone.localdate().strftime('%Y-%m-%d')}.xlsx"
    )

    response['Content-Disposition'] = (
        f'attachment; filename="{filename}"'
    )

    workbook.save(response)

    return response

#Event Management

@staff_member_required(login_url='login')
def events_manage(request):

    if request.method == 'POST':
        form = EventForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Event added successfully!')
            return redirect('events_manage')

    else:
        form = EventForm()

    # Fetch events with registration statistics
    events_list = Event.objects.annotate(
        total_families=Count('registrations'),
        total_attendees=Sum('registrations__members_count')
    )

    # Dashboard statistics
    total_events = events_list.count()

    published_events = events_list.filter(
        is_published=True
    ).count()

    featured_events = events_list.filter(
        is_featured=True
    ).count()

    total_families = EventRegistration.objects.count()

    total_attendees = EventRegistration.objects.aggregate(
        total=Sum('members_count')
    )['total'] or 0

    context = {
        'form': form,
        'events': events_list,
        'total_events': total_events,
        'published_events': published_events,
        'featured_events': featured_events,
        'total_families': total_families,
        'total_attendees': total_attendees,
    }

    return render(request, 'events_manage.html', context)


@staff_member_required(login_url='login')
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)

        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated successfully!')
            return redirect('events_manage')
    else:
        form = EventForm(instance=event)

    return render(request, 'edit_event.html', {
        'form': form,
        'event': event,
    })


@staff_member_required(login_url='login')
@require_POST
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.delete()

    messages.success(request, 'Event deleted successfully!')
    return redirect('events_manage')

#Event Registration
def event_register(request, event_id):

    event = get_object_or_404(
        Event,
        id=event_id,
        is_published=True
    )

    if request.method == 'POST':
        form = EventRegistrationForm(request.POST)

        if form.is_valid():
            registration = form.save(commit=False)
            registration.event = event
            registration.save()

            messages.success(
                request,
                'Your registration has been completed successfully!'
            )

            return redirect('event_detail', event_id=event.id)

    else:
        form = EventRegistrationForm()

    context = {
        'event': event,
        'form': form,
    }

    return render(request, 'event_register.html', context)