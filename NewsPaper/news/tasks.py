from celery import shared_task
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from NewsPaper.settings import SITE_DOMAIN, DEFAULT_FROM_EMAIL
from celery.schedules import crontab
from news.models import Post,User
from django.utils import timezone
from datetime import timedelta

@shared_task
def monday_meil():
        # 1. Получаем ВСЕХ уникальных подписчиков ВСЕХ категорий статьи # Для хранения username и email
    # current_site = Site.objects.get_current()
    # absolute_url = f'http://127.0.0.1:8000/{post.get_absolute_url()}'
    current_time = timezone.now()
    time_two_days_ago = current_time - timedelta(days=2)
    posts = Post.objects.filter(time_in__gte = time_two_days_ago)
    users = User.objects.all()
    posts_with_urls = []
    for post in posts:
        absolute_url = f'http://{SITE_DOMAIN}{post.get_absolute_url()}'
        posts_with_urls.append({
            'post': post,
            'url': absolute_url
        })
    for user in users:
        send_email_to_subscriber_monday(user, posts, posts_with_urls)

def send_email_to_subscriber_monday(user, posts, posts_with_urls):
    html_content = render_to_string(
            'sign/weekly_email.html',
            {
                'user': user,
                'posts_with_urls': posts_with_urls,
                'posts_count': posts.count(),
            }
        )
        
        # Текстовая версия письма
    text_content = f"""Здравствуйте, {user.username}!

За последнюю неделю (с {(timezone.now() - timedelta(weeks=1)).strftime('%d.%m.%Y')} по {timezone.now().strftime('%d.%m.%Y')}) 
в ваших подписках появилось {posts.count()} новых статей:

"""
    
    for post in posts:
        text_content += f"\n► {post.heading}\n"
        text_content += f"   {post.text[:100]}...\n"
        text_content += f"   Ссылка: http://{SITE_DOMAIN}{post.get_absolute_url()}\n"
    
    text_content += "\nПриятного чтения!\n"
    
    # Создаем письмо
    msg = EmailMultiAlternatives(
        subject=f'Новые статьи за неделю ({posts.count()})',
        body=text_content,
        from_email=DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    
    # Добавляем HTML версию
    msg.attach_alternative(html_content, "text/html")
    
    # Отправляем письмо
    msg.send()