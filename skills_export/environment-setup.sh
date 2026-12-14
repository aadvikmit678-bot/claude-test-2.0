# Setup script for a Claude Code cloud environment (claude.ai/code → environment settings → Setup script).
# It runs as root each time a session's container is built, before Claude starts. Everything it installs
# disappears with the container, which is why it runs every time.
# Everything above the "NEW: earshot" block is the "Default" environment's script as of 14 Dec 2026.
# Also set the non-secret environment variable HYPERFRAMES_BROWSER_PATH=/usr/local/bin/hyperframes-chrome.

# Remotion agent skills, installed globally for Claude Code at the start of every session.
export NODE_USE_ENV_PROXY=1
npx -y skills@latest add remotion-dev/skills -g -a claude-code -y || echo "Remotion skills install failed; run: npx -y skills@latest add remotion-dev/skills -g -y"

# Media tools for video edits (FFmpeg already ships in the image).
# yt-dlp nightly with its YouTube challenge solver, and Deno as its JavaScript runtime.
python3 -m pip install -q -U --pre "yt-dlp[default,curl-cffi]" || echo "yt-dlp install failed"
command -v deno >/dev/null || { curl -fsSL https://deno.land/install.sh | DENO_INSTALL=/usr/local sh; } || echo "Deno install failed"
# OpenAI Whisper on CPU-only PyTorch (no GPU here; skips ~3 GB of CUDA wheels).
{ python3 -m pip install -q torch --index-url https://download.pytorch.org/whl/cpu && python3 -m pip install -q -U openai-whisper; } || echo "Whisper install failed"
# HyperFrames CLI, and its pinned Chrome Headless Shell at a stable path (system Chrome if the download fails).
npm install -g hyperframes@latest || echo "HyperFrames CLI install failed"
env -u PUPPETEER_EXECUTABLE_PATH -u CHROME_PATH -u CHROME_BIN hyperframes browser ensure >/dev/null 2>&1 || echo "HyperFrames browser download failed"
P=$(env -u PUPPETEER_EXECUTABLE_PATH -u CHROME_PATH -u CHROME_BIN hyperframes browser path 2>/dev/null)
if [ -x "$P" ]; then ln -sfn "$P" /usr/local/bin/hyperframes-chrome; else ln -sfn /usr/bin/google-chrome /usr/local/bin/hyperframes-chrome; fi

# Tesseract CLI (pinned to the skills' cli-version 0.8.0), checksum-verified, plus Mesa lavapipe for CPU Vulkan rendering.
TV=0.8.0; TZ=tesseract-$TV-linux-x86_64; TD=$(mktemp -d)
TU="https://github.com/mirage-hq/tesseract/releases/download/v$TV"
if ! "${XDG_DATA_HOME:-$HOME/.local/share}/Tesseract/bin/tsrct" --version 2>/dev/null | grep -q " $TV "; then
  (cd "$TD" && curl -fsSLO "$TU/$TZ.zip" && curl -fsSLO "$TU/$TZ.zip.sha256" \
    && sha256sum -c "$TZ.zip.sha256" && unzip -q "$TZ.zip" -d x \
    && bash "x/$TZ/install.sh" >/dev/null) || echo "Tesseract install failed"
fi
rm -rf "$TD"
{ apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq mesa-vulkan-drivers; } >/dev/null 2>&1 \
  || echo "Mesa lavapipe install failed"

# Video-editing agent skills, copied into ~/.claude/skills for every session. No repository is changed.
npx -y hyperframes@latest skills >/dev/null 2>&1 || echo "HyperFrames skills install failed"
SK="$HOME/.claude/skills"; SD=$(mktemp -d); mkdir -p "$SK"
gc() { git clone -q --depth 1 "https://github.com/$1" "$SD/${1#*/}" || echo "Skill clone failed: $1"; }
sk() { [ -f "$1/SKILL.md" ] && rm -rf "$SK/$2" && cp -r "$1" "$SK/$2" && rm -rf "$SK/$2/.git"; }
for r in kajisho5/ffmpeg-skill ychoi-kr/claude-ffmpeg-skill kurbaitaev/ghost-editor agricidaniel/claude-shorts \
  cloudai-x/threejs-skills Impertio-Studio/Three.js-Claude-Skill-Package Barty-Bart/motion-graphics \
  mattypark/Motion-graphics-skill; do gc "$r"; done
for p in ad-video b-roll data-animation ecommerce-video explainer-video freelance-motion generative-illustration \
  javascript-animation kinetic-typography lower-thirds manim map-animation motion-design talking-head \
  text-message-video tiktok-video web-animation webgl-animation youtube-video; do gc "iart-ai/$p-skills"; done
# kajisho5/ffmpeg-skill: only the skill's own files (the repo also holds ~100 MB of demos and docs).
F="$SD/ffmpeg-skill"; mkdir -p "$SD/ffm"
[ -d "$F" ] && (cd "$F" && cp -r SKILL.md LICENSE scripts references templates assets bin "$SD/ffm/") && sk "$SD/ffm" ffmpeg-skill
sk "$SD/claude-ffmpeg-skill" ffmpeg-usage; sk "$SD/ghost-editor" ghost-editor; sk "$SD/claude-shorts" shorts
# Two iart packs both ship "lower-thirds": keep the TikTok one as tiktok-lower-thirds.
T="$SD/tiktok-video-skills/skills"
[ -d "$T/lower-thirds" ] && mv "$T/lower-thirds" "$T/tiktok-lower-thirds" \
  && sed -i '0,/^name: lower-thirds/s//name: tiktok-lower-thirds/' "$T/tiktok-lower-thirds/SKILL.md"
for d in "$SD"/threejs-skills/skills/*/ "$SD"/Three.js-Claude-Skill-Package/skills/source/*/*/ \
  "$SD"/motion-graphics/skills/*/ "$SD"/Motion-graphics-skill/skills/*/ "$SD"/*-video-skills/skills/*/ \
  "$SD"/*-motion-skills/skills/*/ "$SD"/*-animation-skills/skills/*/ "$SD"/*-illustration-skills/skills/*/ \
  "$SD"/*-typography-skills/skills/*/ "$SD"/*-thirds-skills/skills/*/ "$SD"/manim-skills/skills/*/ \
  "$SD"/motion-design-skills/skills/*/ "$SD"/b-roll-skills/skills/*/ "$SD"/talking-head-skills/skills/*/; do
  sk "${d%/}" "$(basename "$d")"
done
rm -rf "$SD"

# NEW: earshot — makes sound effects from words, and listens to audio (github.com/Leonxlnx/earshot).
# Install the tool from GitHub: the name "earshot" on PyPI belongs to another project.
python3 -m pip install -q "earshot @ git+https://github.com/Leonxlnx/earshot" || echo "earshot install failed"
npx -y skills@latest add Leonxlnx/earshot -g -a claude-code -y >/dev/null 2>&1 || echo "earshot skills install failed"
true
