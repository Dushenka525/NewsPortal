# with open('mydata.json', 'r', encoding='windows-1251') as file:
#     data = file.read()

# with open('mydata_fixed.json', 'w', encoding='utf-8') as file:
#     file.write(data)
# import json

# # Читаем UTF-16 файл
# with open('mydata.json', 'r', encoding='utf-16') as f:
#     data = json.load(f)

# # Сохраняем в UTF-8 (без BOM)
# with open('mydata_utf8.json', 'w', encoding='utf-8') as f:
#     json.dump(data, f, indent=2, ensure_ascii=False)

# print("Конвертировано в UTF-8: mydata_utf8.json")


# fix_encoding.py
import sys
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NewsPaper.settings')
import django
django.setup()

from news.models import Post

def fix_model(model, fields):
    for obj in model.objects.all():
        for field in fields:
            value = getattr(obj, field)
            if value:
                # Пробуем перекодировать из UTF-8 (как будто он на самом деле Windows-1251) в Unicode
                try:
                    # Если строка хранится в UTF-8, но на самом деле это Windows-1251
                    # то мы делаем: байты (которые считаются UTF-8) -> decode('windows-1251') -> строка
                    # а затем сохраняем как нормальную строку (которая будет сохранена в UTF-8)
                    original_bytes = value.encode('utf-8')
                    corrected = original_bytes.decode('windows-1251')
                    setattr(obj, field, corrected)
                except Exception as e:
                    print(f"Ошибка при обработке {model.__name__}.{field} (id={obj.id}): {e}")
        obj.save()

fix_model(Post, ['heading', 'text', 'topic'])