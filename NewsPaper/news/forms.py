from django.forms import ModelForm
from .models import Post
from django.core.exceptions import ValidationError
from datetime import datetime
from django.utils import timezone
from datetime import timedelta


class PostForm(ModelForm):
    class Meta:
        model = Post
        fields = [
            'heading',
            'author',
            'topic',
            'text',
            'rating_topic',
            'category',
        ]
    
    # def clean(self):
    #     cleaned_data = super().clean()
    #     author = cleaned_data.get("author")
        

    #     if not author:
    #         return cleaned_data
        

    #     if not self.instance.pk:  
    #         current_time = timezone.now()
    #         time_24_hours_ago = current_time - timedelta(hours=24)
            
    #         # Считаем количество постов автора за последние 24 часа
    #         post_count_last_24h = Post.objects.filter(
    #             author=author,
    #             time_in__gte=time_24_hours_ago
    #         ).count()
            
    #         # Проверяем лимит (не более 3 постов)
    #         if post_count_last_24h >= 3:
    #             # Получаем время создания самого старого поста из последних 3
    #             last_three_posts = Post.objects.filter(
    #                 author=author
    #             ).order_by('-time_in')[:3]
                
    #             if len(last_three_posts) == 3:
    #                 oldest_post_time = last_three_posts[2].time_in
    #                 next_allowed_time = oldest_post_time + timedelta(hours=24)
    #                 hours_to_wait = (next_allowed_time - current_time).total_seconds() / 3600
                    
    #                 raise ValidationError({
    #                     'author': [
    #                         f'Вы не можете создать более 3 постов за 24 часа.',
    #                         f'У вас уже {post_count_last_24h} постов за последние 24 часа.',
    #                         f'Следующий пост можно будет создать через {hours_to_wait:.1f} часов.'
    #                     ]
    #                 })
    #             else:
    #                 raise ValidationError({
    #                     'author': [
    #                         f'Вы не можете создать более 3 постов за 24 часа.',
    #                         f'У вас уже {post_count_last_24h} постов за последние 24 часа.'
    #                     ]
    #                 })
        
    #     return cleaned_data


