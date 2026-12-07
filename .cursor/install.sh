#!/usr/bin/env bash
set -euo pipefail

if ! command -v python3 >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y python3
fi

export NLC_REF=v0.8.0
export NLC_INSTALL_SCOPE=global
export CI=1
curl -fsSL https://raw.githubusercontent.com/Zygotic-AI/Natural-Language-Compiler/v0.8.0/scripts/install.sh | bash -s -- --global
sudo ln -sfn "${HOME}/.local/bin/nlc" /usr/local/bin/nlc
