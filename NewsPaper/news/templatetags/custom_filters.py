from django import template


register = template.Library()


# Регистрируем наш фильтр под именем currency, чтоб Django понимал,
# что это именно фильтр для шаблонов, а не простая функция.

@register.filter()
def censor(text):
    words = ['резня', 'косинусов', 'кодекса']
    arr = text.split()
    for ind in range(len(arr)):
        word = arr[ind]
        if word and word[0].lower() + word[1:] in words:
            arr[ind] = word[0] + '*' * len(word[1:])
    return ' '.join(arr)   

# arr = 'Легендарная «Техасская резня бензопилой» была снята поколением молодых и независимых, произведя революцию в жанре. Тошнотворная эстетика фильма поражает и поныне:'
# print(censor(arr))