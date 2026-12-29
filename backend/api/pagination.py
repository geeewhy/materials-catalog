from django.core.paginator import Paginator


class InvalidPageNumber(ValueError):
    pass


def paginate(items, raw_page):
    if not raw_page.isascii() or not raw_page.isdecimal() or len(raw_page) > 19 or int(raw_page) < 1:
        raise InvalidPageNumber("Page must be a positive integer.")
    return Paginator(items, 20).get_page(int(raw_page))
