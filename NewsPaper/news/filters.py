from django_filters import FilterSet, CharFilter, DateFilter, ModelMultipleChoiceFilter, ModelChoiceFilter
from django import forms

import django_filters
from .models import Post,Category

class PostFilter(FilterSet):
    author_username = CharFilter(field_name='author__author__username', lookup_expr='icontains')
    date_after = DateFilter(
        field_name='time_in',  # или 'created_at', в зависимости от названия поля в модели
        lookup_expr='gt',      # 'gt' значит greater than (больше чем) - после указанной даты
        label='После даты',
                widget=forms.DateInput(attrs={
            'type': 'date',
        })
    )
    category = ModelChoiceFilter(
    queryset=Category.objects.all(),
    field_name='category',
    lookup_expr='exact',  # или 'in' - но для ModelMultipleChoiceFilter обычно используется 'exact' (которое на самом деле дает __in для списка)
    label='Категория',
    widget=forms.Select(attrs={'class': 'form-control'})  # или другой виджет
)
    

    class Meta:
        model = Post
        fields = {
            'heading' : ['contains'],
            # 'author' : ['contains'],
            # 'time_in' : ['date']
        }

class NewsFilter(FilterSet):
        class Meta:
             fields = {
                  'topic':['NW']
             }
