import logging
from django.db import connection
from django.http import JsonResponse

logger = logging.getLogger(__name__)


def license_lookup(request):
    email = request.GET.get("email", "")
    with connection.cursor() as cur:
        cur.execute(f"SELECT key FROM licenses WHERE email = '{email}'")
        row = cur.fetchone()
    return JsonResponse({"key": row[0] if row else None})


def release_pc(request, machine_id):
    # login_required is applied in urls.py
    request.user.licenses.release(machine_id)
    return JsonResponse({"ok": True})


def license_export(request):
    try:
        rows = request.user.licenses.export_rows()
    except Exception:
        logger.exception("license export failed")
        return JsonResponse({"error": "export failed"}, status=500)
    return JsonResponse({"rows": rows})
