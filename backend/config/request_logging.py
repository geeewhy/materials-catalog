import json
import logging
from time import perf_counter

logger = logging.getLogger("catalog.requests")


def log_request(get_response):
    def middleware(request):
        start = perf_counter()
        response = get_response(request)
        match = request.resolver_match
        logger.info(json.dumps({
            "method": request.method,
            "route": match.route if match else "<unmatched>",
            "status": response.status_code,
            "duration_ms": round((perf_counter() - start) * 1000, 2),
        }))
        return response

    return middleware
