from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Post, Category, Author, Comment


class PostAdmin(admin.ModelAdmin):
    list_display = ('author','heading', 'topic', 'time_in', 'rating_topic')
    list_filter = ('heading', 'topic', 'time_in', 'rating_topic')
    
    search_fields = ('heading', 'rating_topic') # тут всё очень похоже на фильтры из запросов в базу
    def get_search_results(self, request, queryset, search_term):
        try:
            num = float(search_term)
            # Если это число, то применяем фильтр по rating_topic
            queryset = self.model.objects.filter(rating_topic__gte=num)
            use_distinct = False
        except ValueError:
            # Иначе используем стандартный поиск по heading
            queryset, use_distinct = super().get_search_results(request, queryset, search_term)
        return queryset, use_distinct
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    list_filter = ('name',)


class CommentAdmin(admin.ModelAdmin):
    list_display = ('user','text', 'date','rating_comment')
    list_filter = ('text','rating_comment')
    search_fields = ('text','rating_comment')

class AuthorAdmin(admin.ModelAdmin):
    list_display = ('author__user')


admin.site.register(Post, PostAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Comment, CommentAdmin)
admin.site.register(Author)