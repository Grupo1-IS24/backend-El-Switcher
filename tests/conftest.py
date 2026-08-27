import os

# Keep the deployment configuration (.env) from leaking into the test
# suite. If FRONTEND_DIR is set, app.main registers the SPA catch-all
# route and the API-only expectations of these tests break. Pinned here
# (conftest is imported before any test module) so tests stay hermetic
# no matter what the developer's .env contains.
os.environ["FRONTEND_DIR"] = ""
