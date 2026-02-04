# How to Create and Use an OpenAI API Key

**Note:** Your Analyst Copilot project is set up to use **free, local models only (Ollama)**—no API key required. Use an OpenAI key only if you want to switch this project to OpenAI models or use them elsewhere. **Using the API costs money** after the initial free credit.

---

## Step 1: Sign in to OpenAI

1. Go to **https://platform.openai.com**
2. Click **Sign in** (or **Log in**).
3. Sign in with:
   - Email + password, or
   - **Continue with Google**, or
   - **Continue with Microsoft**
4. If you don’t have an account, click **Sign up** and create one (same options).

---

## Step 2: Open the API keys page

1. On the OpenAI platform, click your **profile icon** (top-right).
2. Click **View API keys** (or go directly to **https://platform.openai.com/api-keys**).
3. You may be asked to verify your phone number or add a payment method before creating keys; follow the prompts.

---

## Step 3: Create a new API key

1. On the API keys page, click **Create new secret key**.
2. (Optional) Give the key a name (e.g. “Analyst Copilot” or “Local dev”).
3. Click **Create secret key**.
4. **Copy the key immediately.** It looks like: `sk-proj-...` or `sk-...`
5. **Store it somewhere safe.** After you close the popup, you **cannot** see this key again. If you lose it, you must create a new key.

---

## Step 4: Use the key in code (safely)

**Do not** put the key in your source code or commit it to Git.

### Option A: Environment variable (recommended)

**macOS / Linux (terminal):**

```bash
export OPENAI_API_KEY="sk-your-actual-key-here"
```

To make it permanent, add that line to `~/.zshrc` or `~/.bashrc`.

**Windows (Command Prompt):**

```cmd
set OPENAI_API_KEY=sk-your-actual-key-here
```

**Windows (PowerShell):**

```powershell
$env:OPENAI_API_KEY = "sk-your-actual-key-here"
```

**In Python:**

```python
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}],
)
```

### Option B: `.env` file (for local dev only)

1. In your project folder, create a file named `.env`.
2. Add one line:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
3. Add `.env` to `.gitignore` so it is never committed.
4. In Python, load it with `python-dotenv`:
   ```bash
   pip install python-dotenv
   ```
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   import os
   api_key = os.environ.get("OPENAI_API_KEY")
   ```

---

## Step 5: Billing and limits

- New accounts often get **free usage credit** (e.g. $5); check the platform for current offers.
- After that, usage is **charged** (per token/model). Set limits at: **https://platform.openai.com/settings/organization/billing/limits**
- Check usage: **https://platform.openai.com/usage**

---

## Security summary

- **Never** commit the key to GitHub or share it.
- **Never** put it in front-end code (browser, mobile app).
- Use **environment variables** or a secrets manager.
- Prefer **one key per environment/person** and revoke keys you no longer need.

---

## References

- [Where do I find my API key?](https://help.openai.com/en/articles/4936850-where-do-i-find-my-openai-api-key)
- [Best practices for API key safety](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety)
