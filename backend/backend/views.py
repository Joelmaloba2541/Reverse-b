"""Serve the built React frontend from Django in the local simulation.

This lets a single `manage.py runserver` serve the full app at http://localhost:8000/
alongside the API, admin, and low-data pages. Vite's dev server on port 5173 remains
available for frontend development.
"""

import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

from sponsorship.documents_views import document_print

CONTENT_TYPES = {
    '.css': 'text/css; charset=utf-8',
    '.html': 'text/html; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.pdf': 'application/pdf',
    '.svg': 'image/svg+xml',
    '.txt': 'text/plain; charset=utf-8',
}


def _dist_file(dist_root: Path, relative_path: str):
    """Return a safe file inside the frontend build, or None."""
    if not relative_path:
        return None
    candidate = (dist_root / relative_path).resolve()
    if not candidate.is_relative_to(dist_root.resolve()) or not candidate.is_file():
        return None
    return candidate


def frontend_spa(request, path=''):
    """Serve a built frontend asset, falling back to index.html for SPA routes."""
    dist_root = Path(settings.FRONTEND_DIST_DIR).resolve()
    index = dist_root / 'index.html'
    if not index.is_file():
        raise Http404(
            'Frontend build not found. Run `npm run build` in the frontend/ directory first.'
        )

    file_path = _dist_file(dist_root, path)
    if file_path is None:
        # A missing hashed asset or PDF should fail cleanly instead of returning HTML.
        if path and '.' in Path(path).name:
            raise Http404('Frontend asset not found.')
        file_path = index

    content_type, _ = mimetypes.guess_type(file_path.name)
    content_type = CONTENT_TYPES.get(file_path.suffix.lower(), content_type or 'application/octet-stream')
    response = FileResponse(file_path.open('rb'), content_type=content_type)
    response['Cache-Control'] = 'no-cache'
    return response


def document_print_route(request, slug):
    """Print-ready single document with all collected signatures."""
    return document_print(request, slug)
