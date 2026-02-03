from django.shortcuts import render
# Create your views here.
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from .filters import PostFilter
from .models import Post, Category
from .forms import PostForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from datetime import datetime

class PostsList(ListView):
    # Указываем модель, объекты которой мы будем выводить
    model = Post
    # Поле, которое будет использоваться для сортировки объектов
    ordering = 'time_in'
    # queryset = Post.objects.filter(
    #     topic = 'NW'
    # )
    # Указываем имя шаблона, в котором будут все инструкции о том,
    # как именно пользователю должны быть показаны наши объекты
    template_name = 'posts.html'
    # Это имя списка, в котором будут лежать все объекты.
    # Его надо указать, чтобы обратиться к списку объектов в html-шаблоне.
    context_object_name = 'posts'
    paginate_by = 2
    

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # context['time_now'] = datetime.utcnow()
        context['next_sale'] = "Распродажа в среду!"
        return context


class PostDetail(DetailView):
    model = Post
    # queryset = Post.objects.filter(topic='NW')
    template_name = 'post.html'
    context_object_name = 'post'



class Post_Search_List(ListView):
    # Указываем модель, объекты которой мы будем выводить
    model = Post
    # Поле, которое будет использоваться для сортировки объектов
    ordering = 'time_in'

    template_name = 'posts_search.html'

    context_object_name = 'posts'
    paginate_by = 2
    
    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = PostFilter(self.request.GET, queryset)
        return self.filterset.qs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # context['time_now'] = datetime.utcnow()
        context['filterset'] = self.filterset
        category_id = self.request.GET.get('category')
        if category_id:
            selected_category = Category.objects.get(id = category_id)
            context['selected_category'] = selected_category
            # is_subscribed = selected_category.subscribers.filter(id=self.request.user.id).exists()
            context['is_not_category'] = not selected_category.subscribers.filter(id = self.request.user.id).exists()
        return context


class NewsCreateView(PermissionRequiredMixin,CreateView):
    permission_required = ('news.add_post', )

    model = Post
    template_name = 'post_edit.html'
    form_class = PostForm
    success_url = ''

    def form_valid(self, form):
        post = form.save(commit=False)
        post.topic = 'NW'
        post.save()
        form.save_m2m()
        # self.send_notification_email(post)
        return super().form_valid(form)

    # def check_time(self, post):
    #     author1 = post.author
    #     posts = Post.objects.filter(author = author1)
    #     order_posts = posts.order_by('-time_in')
    #     need_post = order_posts.values('time_in')[1]
    #     time_a = need_post['time_in']
    #     time_b = post.time_in
    #     diff = (time_b - time_a).total_seconds()/60/60
    #     if diff > 24:
    #         return True
    #     else:
    #         return False

    # def send_notification_email(self, post):
    #     """Отправляет уведомление о создании новой статьи всем подписчикам категорий"""
        
    #     # 1. Получаем ВСЕХ уникальных подписчиков ВСЕХ категорий статьи
    #     subscribers_emails = []
    #     subscribers_info = []  # Для хранения username и email
        
    #     for category in post.category.all():
    #         # Получаем всех подписчиков этой категории
    #         # Предполагаем, что у вас есть связь subscribers в модели Category
    #         # Если нет - нужно добавить: subscribers = models.ManyToManyField(User, ...)
    #         subscribers = category.subscribers.all()
            
    #         for user in subscribers:
    #             if user.email not in subscribers_emails:
    #                 subscribers_emails.append(user.email)
    #                 subscribers_info.append({
    #                     'username': user.username,
    #                     'email': user.email
    #                 })
        
    #     # 2. Отправляем письмо каждому подписчику индивидуально
    #     for subscriber in subscribers_info:
    #         self.send_email_to_subscriber(subscriber, post)
    
    # def send_notification_email(self, post):
    # # """Тестовая отправка на ваш email"""
    #     print("=== НАЧАЛО ОТПРАВКИ ПИСЬМА ===")
        
    #     # Отправляем на ваш email для теста
    #     test_email = 'hzbid473@mail.ru'  # Ваш email
        
    #     try:
    #         html_content = render_to_string(
    #             'sign/email.html',
    #             {
    #                 'post': post,
    #                 'username': 'ТестовыйПользователь',
    #             }
    #         )
        
    #         msg = EmailMultiAlternatives(
    #             subject=f'ТЕСТ: {post.heading}',
    #             body=f'ТЕСТ: {post.heading}\n\n{post.text[:50]}...',
    #             from_email='ermackovewan@yandex.ru',
    #             to=[test_email],
    #         )
    #         msg.attach_alternative(html_content, "text/html")
            
    #         # Для отладки
    #         print(f"Отправка письма на {test_email}")
    #         print(f"Тема: {post.heading}")
    #         print(f"HTML содержимое: {html_content[:100]}...")
            
    #         msg.send()
    #         print("=== ПИСЬМО ОТПРАВЛЕНО ===")
        
    #     except Exception as e:
    #         print(f"=== ОШИБКА: {e} ===")
    #         import traceback
    #         traceback.print_exc()

    # def send_email_to_subscriber(self, subscriber, post):
    #     """Отправляет письмо конкретному подписчику"""

    #     # Генерируем HTML содержимое письма с именем подписчика
    #     html_content = render_to_string(
    #         'sign/email.html',
    #         {
    #             'post': post,
    #             'username': subscriber['username'],  # Передаем имя подписчика
    #         }
    #     )
        
    #     # Создаем письмо
    #     msg = EmailMultiAlternatives(
    #         subject=f'{post.heading}',  # В теме только заголовок
    #         body=f'Здравствуй, {subscriber["username"]}. Новая статья в твоём любимом разделе!\n\n'
    #                 f'{post.heading}\n{post.text[:50]}...',
    #         from_email='ermackovewan@yandex.ru',
    #         to=[subscriber['email']],  # Отправляем конкретному подписчику
    #     )
        
    #     # Добавляем HTML версию
    #     msg.attach_alternative(html_content, "text/html")
        
    #     # Отправляем письмо
    #     msg.send()



class ArticleCreateView(PermissionRequiredMixin, CreateView):
    permission_required = ('news.add_post', )

    model = Post
    template_name = 'post_edit.html'
    form_class = PostForm
    

    def form_valid(self, form):
        post = form.save(commit=False)
        post.topic = 'AR'   
        post.save()
        # self.send_notification_email(post)
        form.save_m2m()
        return super().form_valid(form)

    def send_notification_email(self, post):
        """Отправляет уведомление о создании новой статьи всем подписчикам категорий"""
        
        # 1. Получаем ВСЕХ уникальных подписчиков ВСЕХ категорий статьи
        subscribers_emails = []
        subscribers_info = []  # Для хранения username и email
        
        for category in post.category.all():
            # Получаем всех подписчиков этой категории
            # Предполагаем, что у вас есть связь subscribers в модели Category
            # Если нет - нужно добавить: subscribers = models.ManyToManyField(User, ...)
            subscribers = category.subscribers.all()
            
            for user in subscribers:
                if user.email not in subscribers_emails:
                    subscribers_emails.append(user.email)
                    subscribers_info.append({
                        'username': user.username,
                        'email': user.email
                    })
        
        # 2. Отправляем письмо каждому подписчику индивидуально
        for subscriber in subscribers_info:
            self.send_email_to_subscriber(subscriber, post)
    
    def send_email_to_subscriber(self, subscriber, post):
        """Отправляет письмо конкретному подписчику"""

        # Генерируем HTML содержимое письма с именем подписчика
        html_content = render_to_string(
            'sign/email.html',
            {
                'post': post,
                'username': subscriber['username'],  # Передаем имя подписчика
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
    
class ArticleUpdateView(LoginRequiredMixin,PermissionRequiredMixin, UpdateView):
    permission_required = ('news.change_post', )
    model = Post
    template_name = 'post_edit.html'
    form_class = PostForm

    # login_url = ''
    def get_queryset(self):
        # Фильтруем по типу
        return super().get_queryset().filter(topic='AR')
    
class NewsUpdateView(LoginRequiredMixin,PermissionRequiredMixin, UpdateView):
    permission_required = ('news.change_post', )
    model = Post
    template_name = 'post_edit.html'

    form_class = PostForm
    def get_queryset(self):
        # Фильтруем по типу
        return super().get_queryset().filter(topic='NW')


class NewsDeleteView(DeleteView):
    model = Post
    template_name = 'post_delete.html'
    success_url = reverse_lazy('post_list')
    def get_queryset(self):
        # Фильтруем по типу
        return super().get_queryset().filter(topic='NW')

class ArticleDeleteView(DeleteView):
    model = Post
    template_name = 'post_delete.html'
    success_url = reverse_lazy('post_list')
    def get_queryset(self):
        # Фильтруем по типу
        return super().get_queryset().filter(topic='AR')
    
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect,get_object_or_404
from django.contrib import messages
@login_required
def subscribe(request, category_id):
    user = request.user
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        if not category.subscribers.filter(id=user.id).exists():
            category.subscribers.add(user)
            messages.success(request, f'Вы подписались на категорию {category.name}')
        else:
            messages.info(request, f'Вы уже подписаны на категорию {category.name}')
    
    # Перенаправляем на ту же страницу, откуда пришел запрос, или на страницу категории
    next_url = request.POST.get('next')
    return redirect(next_url) 
    # return redirect(request.path)

    