from django.shortcuts import render
# Create your views here.
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .filters import PostFilter
from .models import Post
from .forms import PostForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin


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
    paginate_by = 10
    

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
    paginate_by = 10
    
    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = PostFilter(self.request.GET, queryset)
        return self.filterset.qs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # context['time_now'] = datetime.utcnow()
        context['filterset'] = self.filterset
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
        return super().form_valid(form)



class ArticleCreateView(PermissionRequiredMixin, CreateView):
    permission_required = ('news.add_post', )

    model = Post
    template_name = 'post_edit.html'
    form_class = PostForm

    def form_valid(self, form):
        post = form.save(commit=False)
        post.topic = 'AR'
        return super().form_valid(form)
    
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
