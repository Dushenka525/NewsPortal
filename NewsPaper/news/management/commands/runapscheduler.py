import logging
 
from django.conf import settings
 
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.models import DjangoJobExecution
from news.models import Post, User
from django.utils import timezone
from datetime import timedelta
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from NewsPaper.settings import SITE_DOMAIN
logger = logging.getLogger(__name__)
 
 
# наша задача по выводу текста на экран
# def my_job():
#     #  Your job processing logic here..
#     current_time = timezone.now
#     time_week_ago = current_time - timedelta(weeks=1)
#     users = User.objects.all
#     for user in users:
#         list_news = []
#         subscribed_categories = user.subscribed_categories.all()
#         posts_count_last_week = Post.objects.filter(category= ,time_in__gte = time_week_ago)
#         for post in posts_count_last_week:

#     posts_count_last_week = Post.objects.filter(time_in__gte = time_week_ago)
#     for post in posts_count_last_week:
#         for category in post.category.all():
            
#             subscribers = category.subscribers.all()
            
#             for user in subscribers:
#                 if user.email not in subscribers_emails:
#                     subscribers_emails.append(user.email)
#                     subscribers_info.append({
#                         'username': user.username,
#                         'email': user.email,
#                     })
        
        
#         for subscriber in subscribers_info:
#             week_email(subscriber, post) 
logger = logging.getLogger(__name__)

def my_job():
    """Еженедельная рассылка новых статей подписчикам"""
    try:
        current_time = timezone.now()
        time_week_ago = current_time - timedelta(weeks=1)
        # time_week_ago = current_time - timedelta(days=1)

        logger.info(f"Запуск еженедельной рассылки. Поиск статей с {time_week_ago}")
        
        # Получаем всех активных пользователей
        users = User.objects.all()
        
        for user in users:
            try:
                # Пропускаем пользователей без email
                if not user.email:
                    continue
                
                # Получаем категории, на которые подписан пользователь
                # Предполагаем, что у вас есть поле subscribers в модели Category
                # Или связь через промежуточную модель
                subscribed_categories1 = user.subscribed_categories.all()  # или ваш способ получения подписок
                
                # Если пользователь не подписан ни на одну категорию, пропускаем
                if not subscribed_categories1.exists():
                    continue
                
                # Получаем все посты за неделю из категорий пользователя
                posts = Post.objects.filter(
                    category__in=subscribed_categories1,
                    time_in__gte=time_week_ago
                ).distinct()
                
                # Если нет новых постов, пропускаем
                if not posts.exists():
                    continue
                
                logger.info(f"Отправка пользователю {user.username}: {posts.count()} статей")
                
                # Отправляем письмо
                send_weekly_email(user, posts)
                
            except Exception as e:
                logger.error(f"Ошибка при обработке пользователя {user.username}: {e}")
        
        logger.info("Еженедельная рассылка завершена")
        
    except Exception as e:
        logger.error(f"Ошибка в my_job: {e}")

def send_weekly_email(user, posts):
    """Отправляет еженедельное письмо со всеми новыми статьями"""
    try:
        # Создаем список абсолютных URL для каждой статьи
        posts_with_urls = []
        for post in posts:
            absolute_url = f'http://{settings.SITE_DOMAIN}{post.get_absolute_url()}'
            posts_with_urls.append({
                'post': post,
                'url': absolute_url
            })
        
        # Генерируем HTML содержимое письма
        html_content = render_to_string(
            'sign/weekly_email.html',
            {
                'user': user,
                'posts_with_urls': posts_with_urls,
                'posts_count': posts.count(),
                'week_start': (timezone.now() - timedelta(weeks=1)).strftime('%d.%m.%Y'),
                'week_end': timezone.now().strftime('%d.%m.%Y'),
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
            text_content += f"   Ссылка: http://{settings.SITE_DOMAIN}{post.get_absolute_url()}\n"
        
        text_content += "\nПриятного чтения!\n"
        
        # Создаем письмо
        msg = EmailMultiAlternatives(
            subject=f'Новые статьи за неделю ({posts.count()})',
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
        )
        
        # Добавляем HTML версию
        msg.attach_alternative(html_content, "text/html")
        
        # Отправляем письмо
        msg.send()
        logger.info(f"Письмо отправлено пользователю {user.username} ({user.email})")
        
    except Exception as e:
        logger.error(f"Ошибка отправки письма пользователю {user.username}: {e}")




 
# функция, которая будет удалять неактуальные задачи
def delete_old_job_executions(max_age=604_800):
    """This job deletes all apscheduler job executions older than `max_age` from the database."""
    DjangoJobExecution.objects.delete_old_job_executions(max_age)
 
 
class Command(BaseCommand):
    help = "Runs apscheduler."
 
    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), "default")
        
        # добавляем работу нашему задачнику
        scheduler.add_job(
            my_job,
            trigger=CronTrigger(second="*/10"),  # То же, что и интервал, но задача тригера таким образом более понятна django
            id="my_job",  # уникальный айди
            max_instances=1,
            replace_existing=True,
        )
        logger.info("Added job 'my_job'.")
 
        scheduler.add_job(
            delete_old_job_executions,
            trigger=CronTrigger(
                day_of_week="mon", hour="00", minute="00"
            ),  # Каждую неделю будут удаляться старые задачи, которые либо не удалось выполнить, либо уже выполнять не надо.
            id="delete_old_job_executions",
            max_instances=1,
            replace_existing=True,
        )
        logger.info(
            "Added weekly job: 'delete_old_job_executions'."
        )
 
        try:
            logger.info("Starting scheduler...")
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Stopping scheduler...")
            scheduler.shutdown()
            logger.info("Scheduler shut down successfully!")