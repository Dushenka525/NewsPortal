from django.db.models.signals import post_save
from django.dispatch import receiver # импортируем нужный декоратор
from django.core.mail import mail_managers
from .models import Post
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.sites.models import Site
from NewsPaper.settings import SITE_DOMAIN



def send_notification_email(post):
    """Отправляет уведомление о создании новой статьи всем подписчикам категорий"""
    
    # 1. Получаем ВСЕХ уникальных подписчиков ВСЕХ категорий статьи
    subscribers_emails = []
    subscribers_info = []  # Для хранения username и email
    # current_site = Site.objects.get_current()
    # absolute_url = f'http://127.0.0.1:8000/{post.get_absolute_url()}'
    
    for category in post.category.all():
        
        subscribers = category.subscribers.all()
        
        for user in subscribers:
            if user.email not in subscribers_emails:
                subscribers_emails.append(user.email)
                subscribers_info.append({
                    'username': user.username,
                    'email': user.email,
                })
    
    
    for subscriber in subscribers_info:
        send_email_to_subscriber(subscriber, post)  
    

def send_email_to_subscriber(subscriber, post):
    """Отправляет письмо конкретному подписчику"""
    absolute_url = f'http://{SITE_DOMAIN}{post.get_absolute_url()}'
    # Генерируем HTML содержимое письма с именем подписчика
    html_content = render_to_string(
        'sign/email.html',
        {
            'post': post,
            'username': subscriber['username'],  # Передаем имя подписчика
            'absolute_url': absolute_url
        }
    )
    
    # Создаем письмо
    msg = EmailMultiAlternatives(
        subject=f'{post.heading}',  # В теме только заголовок
        body=f'Здравствуй, {subscriber["username"]}. Новая статья в твоём любимом разделе!\n\n'
                f'{post.heading}\n{post.text[:50]}...',
        from_email='ermackovewan@yandex.ru',
        to=[subscriber['email']],  # Отправляем конкретному подписчику
    )
    
    # Добавляем HTML версию
    msg.attach_alternative(html_content, "text/html")
    
    # Отправляем письмо
    msg.send()

@receiver(post_save, sender=Post)
def notify_managers_appointment(sender, instance, created, **kwargs):


    send_notification_email(instance)
    