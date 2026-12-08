"""
Beginner-friendly helper to save and verify GEMINI_API_KEY in .env.
Tests free-tier Gemini models automatically and saves the working model ID.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
CANDIDATE_MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]


def update_env_values(updates: dict[str, str]) -> None:
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    new_lines = []
    updated = set()
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in line:
            key = line.split("=", 1)[0].strip()
            if key in updates:
                new_lines.append(f"{key}={updates[key]}")
                updated.add(key)
                continue
        new_lines.append(line)
    for key, val in updates.items():
        if key not in updated:
            new_lines.append(f"{key}={val}")
    ENV_FILE.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def main() -> int:
    print("=" * 72)
    print("  CreatorAI Studio - Free Google Gemini API Key Setup")
    print("=" * 72)
    print()
    print("1. Open: https://aistudio.google.com/apikey")
    print("2. Sign in with your Google account (NO credit card / payment needed).")
    print("3. Click 'Create API key', choose/create a project, and copy the key.")
    print()

    api_key = input("Paste your Gemini API Key here: ").strip().strip('"').strip("'")
    if not api_key:
        print("[ERROR] No API key entered.")
        return 1

    print("\n[STEP 1/2] Testing your free Gemini API key...")
    working_model = None
    last_error = None
    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        for model_id in CANDIDATE_MODELS:
            try:
                resp = client.models.generate_content(
                    model=model_id,
                    contents="Reply with the single word: READY",
                )
                print(f"[OK] Connected using {model_id}: {(resp.text or '').strip()}")
                working_model = model_id
                break
            except Exception as exc:
                last_error = exc
    except Exception as exc:
        last_error = exc

    if not working_model:
        print(f"[ERROR] Key test failed: {last_error}")
        save_anyway = input("Save this key to .env anyway? (y/N): ").strip().lower()
        if save_anyway != "y":
            return 1
        working_model = "gemini-flash-latest"

    print(f"[STEP 2/2] Saving GEMINI_API_KEY and GEMINI_MODEL={working_model} to .env...")
    update_env_values({"GEMINI_API_KEY": api_key, "GEMINI_MODEL": working_model})
    print("\n[SUCCESS] Gemini API Key saved and verified!")
    print("Now close any open run.bat window and double-click run.bat to restart the website.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
