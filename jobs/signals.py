from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Application
from django.core.mail import send_mail

@receiver(post_save, sender=Application)
def application_created(sender, instance, created, **kwargs):
    if created:
        send_mail(
            subject=f"New application for {instance.job.title}",
            message=f"{instance.applicant.username} has applied.",
            from_email=None,
            recipient_list=[instance.job.poster.email],
            fail_silently=True,
        )
