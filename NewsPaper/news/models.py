from django.db import models
from .resource import *
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from django.core.cache import cache


# Create your models here.
class Author(models.Model):
    author = models.OneToOneField(User, on_delete=models.CASCADE)
    rating_user = models.IntegerField(default=0)
    def update_rating(self):
        total_comments_post = 0.0
        posts = self.posts.all()
        total_rating_post = sum(post.rating_topic for post in posts) # Полный рейтинг к статьям автора
        total_rating_post *= 3 # суммарный рейтинг каждой статьи автора умножается на 3;
        print([comment.rating_comment for comment in post.comment_set.all()] for post in posts)
        for post in posts:
            for comment in post.comment_set.all():
                total_comments_post += comment.rating_comment
        # all_comments_authors_post = sum([comment.rating_comment for comment in post.comment_set.all()] for post in posts) # суммарный рейтинг всех комментариев к статьям автора.
        all_comments_authors_post = total_comments_post
        ratings_author = self.author.comment_set.all()
        total_ratings_author = sum(comment_auth.rating_comment for comment_auth in ratings_author)
        #суммарный рейтинг всех комментариев автора;
        self.rating_user = total_rating_post + all_comments_authors_post + total_ratings_author
        self.save()



class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    subscribers = models.ManyToManyField(User, through='Subscription', related_name='subscribed_categories', blank=True)
    
    def __str__(self):
        return self.name

class Subscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'category']

class Post(models.Model):
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='posts')
    topic = models.CharField(choices=all_topics)
    time_in = models.DateTimeField(auto_now_add=True)
    category = models.ManyToManyField(Category, through='PostCategory')
    heading = models.TextField()
    text = models.TextField()
    rating_topic = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(5)],
default=0
)
    def like(self):
        if self.rating_topic < 5:
            self.rating_topic += 1
            self.save()
    def dislike(self):
        if self.rating_topic > 0:
            self.rating_topic -= 1
            self.save()
    def preview(self):
        return self.text[:124] + '...'
    
    def __str__(self):
        return f'{self.heading}: {self.text[:20]}'

    def get_absolute_url(self):
        return reverse('post_detail', kwargs={"pk": self.pk})

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs) # сначала вызываем метод родителя, чтобы объект сохранился
        cache.delete(f'post-{self.pk}') # затем удаляем его из кэша, чтобы сбросить его


class PostCategory(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)



class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    rating_comment = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(5)],
default=0)
    
    def like(self):
        if self.rating_comment < 5:
            self.rating_comment += 1
            self.save()
    def dislike(self):
        if self.rating_comment > 0:
            self.rating_comment -= 1
            self.save()

