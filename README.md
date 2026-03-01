# ProNotes

ProNotes is a notes management website with:

- User signup, login, logout
- Password reset (username + email verification flow)
- Per-user notes (add/search/delete)
- Account deletion (non-admin users)
- Admin panel with website usage stats

## Setup

1. Create a virtual environment and activate it.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python app.py
```

4. Open:

```text
http://127.0.0.1:5000
```

## Default Admin

On first run, an admin user is auto-created:

- Username: `admin`
- Email: `admin@pronotes.local`
- Password: `admin123`

Override with environment variables before running:

- `ADMIN_USERNAME`
- `ADMIN_EMAIL`
- `ADMIN_PASSWORD`


