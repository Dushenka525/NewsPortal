from django.urls import path
# Импортируем созданное нами представление
from .views import PostsList, PostDetail,Post_Search_List, subscribe
from . import views
from django.views.decorators.cache import cache_page


#    # path — означает путь.
#    # В данном случае путь ко всем товарам у нас останется пустым,
#    # чуть позже станет ясно почему.
#    # Т.к. наше объявленное представление является классом,
#    # а Django ожидает функцию, нам надо представить этот класс в виде view.
#    # Для этого вызываем метод as_view.

urlpatterns = [
    path('', cache_page(60)(PostsList.as_view()), name = 'post_list'),
    path('<int:pk>/', PostDetail.as_view(), name = 'post_detail'),
    path('search/', Post_Search_List.as_view(), name = 'post_search_list'),
    # Новости
    path('news/create/', views.NewsCreateView.as_view(), name='news_create'),
    path('news/<int:pk>/edit/', views.NewsUpdateView.as_view(), name='news_edit'),
    path('news/<int:pk>/delete/', views.NewsDeleteView.as_view(), name='news_delete'),
    
    # Статьи
    path('articles/create/', views.ArticleCreateView.as_view(), name='article_create'),
    path('articles/<int:pk>/edit/', views.ArticleUpdateView.as_view(), name='article_edit'),
    path('articles/<int:pk>/delete/', views.ArticleDeleteView.as_view(), name='article_delete'),

    # path('search/subscribe/',views.subscribe, name = 'subscribe')
    path('category/<int:category_id>/subscribe/', subscribe, name='subscribe'),
]       