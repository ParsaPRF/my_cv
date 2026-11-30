from django import template

register = template.Library()

# Persian (Extended Arabic-Indic) digits, in code-point order 0..9.
PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


@register.filter(name='split')
def split_string(value, delimiter=','):
    """Split a string by delimiter and return a list."""
    if not value:
        return []
    return [item.strip() for item in value.split(delimiter) if item.strip()]


@register.filter(name='digits')
def digits(value, lang='en'):
    """Render numerals in the digits of `lang` (ASCII for en, Persian for fa)."""
    if value is None:
        return ''
    text = str(value)
    return text.translate(PERSIAN_DIGITS) if lang == 'fa' else text


@register.filter(name='percent')
def percent(value, lang='en'):
    """`80%` in English, `۸۰٪` in Persian."""
    text = digits(value, lang)
    return text + ('٪' if lang == 'fa' else '%')