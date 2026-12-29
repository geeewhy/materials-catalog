from functools import wraps

from django.http import JsonResponse


def handle_validation_errors(definitions):
    handled = tuple(definitions)

    def decorate(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            try:
                return view(request, *args, **kwargs)
            except handled as error:
                error_type = next(cls for cls in type(error).__mro__ if cls in definitions)
                return JsonResponse({"error": str(error), **definitions[error_type]}, status=400)

        return wrapped

    return decorate
