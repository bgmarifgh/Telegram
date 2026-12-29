# bgmCloud · Telegram probe

Read-only test for one private Telegram channel using the Telegram account that already belongs to it.

## Safety
- Reads metadata for up to five recent messages only.
- Does not download, modify, delete, forward, or post media/messages.
- API hash, login code, and 2-step password are entered locally, not stored in source.
- The generated `bgmcloud_telegram_session.session` is a sensitive login credential. Never upload or share it.

## Run locally
Requires Python 3.10+.

```bash
pip install -r requirements.txt
python telegram_probe.py
```

Enter your API ID, API hash, and phone number when prompted. Enter the one-time Telegram login code only in the local terminal prompt. If enabled, enter your 2-step verification password at the hidden prompt.

Choose your private source channel from the list. The script prints five recent message IDs, dates, filenames, MIME types, and sizes. No media is downloaded.

## GitHub Actions
The included workflow only validates the code. It does not perform Telegram login because first-time Telegram authorization requires a private interactive step. Never put API hashes, login codes, passwords, or session files into workflow inputs or repository files.
