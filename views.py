from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout # <--- logout қосылды
from .models import Event, Registration
from .forms import EventForm, RegistrationForm

def event_list_view(request):
    """
    Басты бет: Барлық болашақ іс-шараларды көрсетеді.
    """
    events = Event.objects.filter(date__gte=timezone.now()).order_by('date')
    past_events = Event.objects.filter(date__lt=timezone.now()).order_by('-date')[:5]

    context = {
        'events': events,
        'past_events': past_events,
    }
    return render(request, 'event_list.html', context)

def event_detail_view(request, event_id):
    """
    Іс-шараның толық сипаттамасын көрсету.
    """
    event = get_object_or_404(Event, id=event_id)
    is_registered = False
    
    if request.user.is_authenticated:
        is_registered = Registration.objects.filter(
            user=request.user, 
            event=event
        ).exists()

    return render(request, 'event_detail.html', {
        'event': event,
        'is_registered': is_registered
    })

@login_required
def register_to_event_view(request, event_id):
    """
    Студентті іс-шараға тіркеу логикасы.
    """
    event = get_object_or_404(Event, id=event_id)
    
    existing_reg = Registration.objects.filter(user=request.user, event=event).first()
    
    if existing_reg:
        messages.warning(request, "Сіз бұл іс-шараға тіркеліп қойғансыз.")
    else:
        Registration.objects.create(user=request.user, event=event)
        messages.success(request, f"Құттықтаймыз! Сіз '{event.title}' іс-шарасына тіркелдіңіз.")
        
    return redirect('event_detail', event_id=event.id)

@login_required
def create_event_view(request):
    """
    Жаңа іс-шара қосу.
    """
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, "Іс-шара сәтті жарияланды!")
            return redirect('event_list')
    else:
        form = EventForm()
        
    return render(request, 'create_event.html', {'form': form})

@login_required
def my_registrations_view(request):
    registrations = Registration.objects.filter(user=request.user).select_related('event')
    return render(request, 'my_registrations.html', {'registrations': registrations})

def signup_view(request):
    """
    Студенттерді тіркеу парақшасы.
    """
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Сәтті тіркелдіңіз!")
            return redirect('event_list')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def logout_view(request):
    """
    Жүйеден шығу функциясы.
    """
    logout(request)
    return redirect('event_list')