# 🤖 Instagram Group Chat Bot

Auto-welcomes new users and replies to common messages in Instagram group chats.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure credentials** — already set in `.env` file. Never share this file!

3. **Find your group IDs:**
   ```bash
   python find_groups.py
   ```

4. **Add group IDs** — copy the Thread IDs from step 3 and paste them into `GROUP_IDS` in `bot.py`

5. **Run the bot:**
   ```bash
   python bot.py
   ```

## ⚠️ Important Notes

- **Rate limits**: Instagram may temporarily block your account if the bot sends too many messages. The random delays help avoid this.
- **Use at your own risk**: Automation violates Instagram's Terms of Service.
- **Never share your `.env` file** or commit it to GitHub.
