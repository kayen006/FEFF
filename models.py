from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError

class Event(models.Model):
    """
    Іс-шара моделі.
    Университетте өтетін барлық іс-шараларды сипаттайды.
    """
    title = models.CharField(
        max_length=200, 
        verbose_name="Іс-шара атауы",
        help_text="Іс-шараның қысқаша әрі нақты атауы"
    )
    description = models.TextField(
        verbose_name="Сипаттама",
        help_text="Іс-шара туралы толық ақпарат"
    )
    location = models.CharField(
        max_length=200, 
        verbose_name="Өтетін орны",
        default="Бас ғимарат"
    )
    date = models.DateTimeField(
        verbose_name="Өтетін уақыты"
    )
    organizer = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='organized_events', 
        verbose_name="Ұйымдастырушы"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def is_upcoming(self):
        """Іс-шараның уақыты өтіп кетпегенін тексереді"""
        return self.date > timezone.now()

    class Meta:
        verbose_name = "Іс-шара"
        verbose_name_plural = "Іс-шаралар"
        ordering = ['-date']

class Registration(models.Model):
    """
    Тіркелу моделі.
    Студент (User) пен Іс-шара (Event) арасындағы байланыс.
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='registrations',
        verbose_name="Студент"
    )
    event = models.ForeignKey(
        Event, 
        on_delete=models.CASCADE, 
        related_name='registrations',
        verbose_name="Іс-шара"
    )
    registration_date = models.DateTimeField(
        default=timezone.now,
        verbose_name="Тіркелген уақыты"
    )
    is_confirmed = models.BooleanField(
        default=True,
        verbose_name="Расталды"
    )
    notes = models.TextField(
        blank=True, 
        null=True,
        verbose_name="Қосымша жазбалар"
    )

    class Meta:
        unique_together = ('user', 'event')
        verbose_name = "Тіркелу"
        verbose_name_plural = "Тіркелулер"

    def __str__(self):
        return f"{self.user.username} -> {self.event.title}"
    
    def clean(self):
        """Егер іс-шара өтіп кетсе, тіркелуге болмайды"""
        if self.event.date < timezone.now():
            raise ValidationError("Өтіп кеткен іс-шараға тіркелу мүмкін емес.")