import os
import uuid
from django.conf import settings
from rest_framework.exceptions import ValidationError


ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}
MAGIC_SIGNATURES = {
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".webp": [b"RIFF"],
    ".pdf": [b"%PDF-"],
}


def validate_uploaded_file(uploaded_file, allowed_mimes=None):
    """Validate file size, extension, MIME type, and magic bytes, and return a randomized safe filename."""
    max_size = getattr(settings, "MAX_UPLOAD_SIZE_BYTES", 10 * 1024 * 1024)
    if uploaded_file.size > max_size:
        raise ValidationError(f"File exceeds maximum allowed size of {max_size // (1024 * 1024)} MB.")

    _, ext = os.path.splitext(uploaded_file.name.lower())
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f"Unsupported file extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}.")

    allowed_mimes = allowed_mimes or getattr(
        settings,
        "ALLOWED_RECEIPT_MIME_TYPES",
        {"image/jpeg", "image/png", "image/webp", "application/pdf"},
    )
    content_type = getattr(uploaded_file, "content_type", "")
    if content_type and content_type not in allowed_mimes:
        raise ValidationError(f"Disallowed MIME type '{content_type}'.")

    # Magic bytes inspection to prevent extension spoofing
    pos = uploaded_file.tell() if hasattr(uploaded_file, "tell") else 0
    header = uploaded_file.read(16)
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(pos)

    expected_sigs = MAGIC_SIGNATURES.get(ext, [])
    if expected_sigs and not any(header.startswith(sig) for sig in expected_sigs):
        raise ValidationError("File content does not match its declared extension.")

    safe_name = f"{uuid.uuid4().hex}{ext}"
    return safe_name
