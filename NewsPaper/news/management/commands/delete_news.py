from django.core.management.base import BaseCommand, CommandError
from news.models import Post
 
class Command(BaseCommand):
    help = 'Подсказка вашей команды' # показывает подсказку при вводе "python manage.py <ваша команда> --help"
    requires_migrations_checks = True # напоминать ли о миграциях. Если true — то будет напоминание о том, что не сделаны все миграции (если такие есть)
 
    def handle(self, *args, **options):
        # здесь можете писать любой код, который выполнится при вызове вашей команды
        self.stdout.readable()
        self.stdout.write('Intput category!') # спрашиваем пользователя, действительно ли он хочет удалить все товары
        category_int = input()
        self.stdout.write('Do you really want to delete all posts? yes/no') # спрашиваем пользователя, действительно ли он хочет удалить все товары
        # category_int = input()
        answer =  input() # считываем подтверждение 
        
        posts = Post.objects.filter(category = category_int)
        if answer == 'yes': # в случае подтверждения действительно удаляем все товары
            posts.delete()
            self.stdout.write(self.style.SUCCESS('Succesfully wiped products!'))
            return 
 
        self.stdout.write(self.style.ERROR('Access denied')) # в случае неправильного подтверждения, говорим, что в доступе отказано