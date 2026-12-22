from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RegistrationForm, StatusLookupForm
from .models import Registration, Workshop


def workshop_list(request):
    """Display paginated workshop catalog with case-insensitive title/code search."""
    q = request.GET.get('q', '').strip()
    workshops = Workshop.objects.all()
    if q:
        workshops = workshops.filter(Q(title__icontains=q) | Q(code__icontains=q))

    paginator = Paginator(workshops, 3)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'workshops/workshop_list.html',
        {
            'page_obj': page_obj,
            'q': q,
        },
    )


def workshop_detail(request, pk):
    """Display full details for a single workshop."""
    workshop = get_object_or_404(Workshop, pk=pk)
    return render(
        request,
        'workshops/workshop_detail.html',
        {'workshop': workshop},
    )


def register(request):
    """Display and process the public workshop registration form."""
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.status = Registration.STATUS_PENDING
            registration.save()
            return redirect(
                'workshops:register_success',
                registration_id=registration.registration_id,
            )
    else:
        initial = {}
        workshop_id = request.GET.get('workshop')
        if workshop_id and Workshop.objects.filter(
            pk=workshop_id, registration_open=True
        ).exists():
            initial['workshop'] = workshop_id
        form = RegistrationForm(initial=initial)

    return render(request, 'workshops/register.html', {'form': form})


def register_success(request, registration_id):
    """Display confirmation for a submitted registration."""
    registration = get_object_or_404(
        Registration.objects.select_related('workshop'),
        registration_id=registration_id.upper(),
    )
    return render(
        request,
        'workshops/register_success.html',
        {'registration': registration},
    )


def registration_status(request):
    """Display and process the public registration status lookup."""
    registration = None
    not_found = False

    if request.method == 'POST':
        form = StatusLookupForm(request.POST)
        if form.is_valid():
            reg_id = form.cleaned_data['registration_id']
            registration = (
                Registration.objects.select_related('workshop')
                .filter(registration_id=reg_id)
                .first()
            )
            if registration is None:
                not_found = True
    else:
        form = StatusLookupForm()

    return render(
        request,
        'workshops/registration_status.html',
        {
            'form': form,
            'registration': registration,
            'not_found': not_found,
        },
    )
