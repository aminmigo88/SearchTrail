"""Keep the original Chromium build command available."""
from build_webextension import build


if __name__ == "__main__":
    build("chromium")
