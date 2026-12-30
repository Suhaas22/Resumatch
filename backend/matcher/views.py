import logging

from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from matcher.services.match_service import process_match
from .serializers import MatchResponseSerializer

logger = logging.getLogger(__name__)
MAX_RESUME_BYTES = 5 * 1024 * 1024
MAX_JD_CHARS = 20_000


def error(message):
    return Response({"error": message}, status=400)


@api_view(["POST"])
@throttle_classes([AnonRateThrottle])
def match_resume(request):
    resume = request.FILES.get("resume")
    job_description = request.data.get("job_description", "").strip()

    if not resume:
        return error("Resume is required")
    if not job_description:
        return error("Job description is required")
    if resume.size > MAX_RESUME_BYTES:
        return error("Resume must be 5 MB or smaller")
    if len(job_description) > MAX_JD_CHARS:
        return error("Job description is too long")
    if resume.read(5) != b"%PDF-":
        return error("Resume must be a PDF file")
    resume.seek(0)

    try:
        result = process_match(resume, job_description)
    except Exception:
        logger.exception("Matching failed")
        return error("Could not read this resume. Try another PDF.")

    return Response(MatchResponseSerializer(result).data)
