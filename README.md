# liveatc-watch
Emails you when any LiveATC feed passes 40 listeners (checked every ~10 min via GitHub Actions).

Setup: repo Settings > Secrets and variables > Actions, add:
- SMTP_USER: your Gmail address
- SMTP_PASS: a Gmail App Password (Google Account > Security > App passwords)
- EMAIL_TO: where alerts go

Then Actions tab > "LiveATC watch" > Run workflow to test.
Change the threshold with THRESHOLD in monitor.py. Check LiveATC's Terms of Use first.
