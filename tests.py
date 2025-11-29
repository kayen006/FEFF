from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse
from .models import Event, Registration
import datetime

class EventModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.event = Event.objects.create(
            title="Test Event",
            description="Description here",
            location="Room 101",
            date=timezone.now() + datetime.timedelta(days=1),
            organizer=self.user
        )

    def test_event_creation(self):
        """Іс-шара дұрыс құрылды ма?"""
        self.assertEqual(self.event.title, "Test Event")
        self.assertTrue(self.event.is_upcoming())

    def test_string_representation(self):
        """__str__ әдісі дұрыс жұмыс істей ме?"""
        self.assertEqual(str(self.event), "Test Event")

class RegistrationModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student', password='password')
        self.organizer = User.objects.create_user(username='organizer', password='password')
        self.event = Event.objects.create(
            title="Seminar",
            description="Deep Dive",
            location="Online",
            date=timezone.now() + datetime.timedelta(days=5),
            organizer=self.organizer
        )

    def test_registration(self):
        """Тіркелу процесі"""
        reg = Registration.objects.create(user=self.user, event=self.event)
        self.assertEqual(Registration.objects.count(), 1)
        self.assertTrue(reg.is_confirmed)

class EventViewTest(TestCase):
    def setUp(self):
        self.client.login(username='student', password='password')
        self.user = User.objects.create_user(username='student', password='password')
        self.organizer = User.objects.create_user(username='organizer', password='password')
        self.event = Event.objects.create(
            title="Public Event",
            description="Open for all",
            location="Hall A",
            date=timezone.now() + datetime.timedelta(days=1),
            organizer=self.organizer
        )

    def test_event_list_view(self):
        """Тізім беті ашыла ма?"""
        response = self.client.get(reverse('event_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Public Event")

    def test_event_detail_view(self):
        """Детальді бет ашыла ма?"""
        response = self.client.get(reverse('event_detail', args=[self.event.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Open for all")

    def test_registration_view_requires_login(self):
        """Логинсіз тіркелуге болмайды"""
        # Logout first
        self.client.logout()
        response = self.client.get(reverse('register_event', args=[self.event.id]))
        # Should redirect to login
        self.assertEqual(response.status_code, 302)