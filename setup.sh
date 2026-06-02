#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# Executive Meeting Summarizer — setup script
# -----------------------------------------------------------------------------
# Idempotent: safe to re-run.
# - Creates a Python virtual environment in ./venv/
# - Activates it
# - Upgrades pip
# - Installs requirements from requirements.txt
# - Downloads the spaCy English model
# - Checks for the `ollama` CLI; prints install instructions if missing
#   (and runs `ollama pull llama3` when present)
# - Creates data/ subdirectories (raw, processed, summaries)
# - Creates an empty logs/app.log
# - Prints a success message with next steps
# -----------------------------------------------------------------------------

set -euo pipefail
IFS=$'\n\t'

# Resolve project root (the directory this script lives in), even when sourced
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
cd "${SCRIPT_DIR}"

# --- Configurable knobs (override via env vars, e.g. PYTHON_BIN=python3.11) --
PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR="${VENV_DIR:-venv}"
OLLAMA_MODEL="${OLLAMA_MODEL:-llama3}"
SPACY_MODEL="${SPACY_MODEL:-en_core_web_sm}"

# --- Pretty logging helpers -------------------------------------------------
step()   { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
ok()     { printf '\033[1;32m  ✓ %s\033[0m\n' "$*"; }
warn()   { printf '\033[1;33m  ! %s\033[0m\n' "$*"; }
fail()   { printf '\033[1;31m  ✗ %s\033[0m\n' "$*" >&2; }

# --- Sanity: Python ----------------------------------------------------------
step "Checking Python (${PYTHON_BIN})"
if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  fail "Python interpreter '${PYTHON_BIN}' not found on PATH."
  echo "    Install Python 3.10+ or set PYTHON_BIN=/path/to/python and re-run."
  exit 1
fi
PY_VERSION="$("${PYTHON_BIN}" -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])')"
ok "Found Python ${PY_VERSION}"

# --- 1. Create venv ---------------------------------------------------------
step "Creating virtual environment at ./${VENV_DIR}"
if [[ -d "${VENV_DIR}" ]]; then
  ok "Already exists — skipping creation"
else
  "${PYTHON_BIN}" -m venv "${VENV_DIR}"
  ok "Created ${VENV_DIR}/"
fi

# --- 2. Activate venv --------------------------------------------------------
# When this script is *sourced* (recommended), `activate` mutates the parent
# shell. When *executed* (`bash setup.sh`), the activation only affects the
# subshell — pip steps still work because we invoke `python -m pip` with the
# venv's interpreter explicitly below.
# shellcheck disable=SC1091
if [[ -f "${VENV_DIR}/bin/activate" ]]; then
  source "${VENV_DIR}/bin/activate"
elif [[ -f "${VENV_DIR}/Scripts/activate" ]]; then
  source "${VENV_DIR}/Scripts/activate"
else
  fail "Could not locate venv activate script under ${VENV_DIR}/"
  exit 1
fi
ok "Activated ${VENV_DIR}"

# Use the venv's python explicitly from here on
VENV_PY="${VENV_DIR}/bin/python"
[[ -x "${VENV_PY}" ]] || VENV_PY="${VENV_DIR}/Scripts/python.exe"
[[ -x "${VENV_PY}" ]] || { fail "Could not find python inside ${VENV_DIR}"; exit 1; }

# --- 3. Upgrade pip ----------------------------------------------------------
step "Upgrading pip"
"${VENV_PY}" -m pip install --upgrade pip wheel setuptools >/dev/null
ok "pip $( "${VENV_PY}" -m pip --version | awk '{print $2}' )"

# --- 4. Install requirements ------------------------------------------------
if [[ -s requirements.txt ]]; then
  step "Installing requirements from requirements.txt"
  "${VENV_PY}" -m pip install -r requirements.txt
  ok "Requirements installed"
else
  warn "requirements.txt is empty — nothing to install"
fi

# --- 5. spaCy English model -------------------------------------------------
step "Downloading spaCy model (${SPACY_MODEL})"
if "${VENV_PY}" -c "import spacy, importlib.util; sys.exit(0 if importlib.util.find_spec('spacy') else 1)" 2>/dev/null; then
  if "${VENV_PY}" -m spacy info "${SPACY_MODEL}" >/dev/null 2>&1; then
    ok "spaCy model '${SPACY_MODEL}' already present"
  else
    if "${VENV_PY}" -m spacy download "${SPACY_MODEL}"; then
      ok "spaCy model '${SPACY_MODEL}' installed"
    else
      warn "spaCy model download failed. Re-run later: ${VENV_PY} -m spacy download ${SPACY_MODEL}"
    fi
  fi
else
  warn "spacy is not installed — skipping model download"
fi

# --- 6. Ollama check & pull -------------------------------------------------
step "Checking for ollama CLI"
if command -v ollama >/dev/null 2>&1; then
  OLLAMA_VERSION="$(ollama --version 2>/dev/null || echo 'unknown')"
  ok "ollama found (${OLLAMA_VERSION})"

  step "Pulling ollama model '${OLLAMA_MODEL}' (this may take a while)"
  if ollama pull "${OLLAMA_MODEL}"; then
    ok "ollama model '${OLLAMA_MODEL}' ready"
  else
    warn "ollama pull failed. Re-run later: ollama pull ${OLLAMA_MODEL}"
  fi
else
  warn "ollama CLI not found on PATH — skipping model pull."
  echo "    Install instructions:"
  echo "      • macOS   : brew install ollama   (then: brew services start ollama)"
  echo "      • Linux   : curl -fsSL https://ollama.com/install.sh | sh"
  echo "      • Windows : https://ollama.com/download/windows"
  echo "    After installing, run:  ollama pull ${OLLAMA_MODEL}"
fi

# --- 7. data/ subdirectories ------------------------------------------------
step "Creating data/ subdirectories"
for sub in raw processed summaries; do
  mkdir -p "data/${sub}"
  ok "data/${sub}/"
done

# --- 8. logs/app.log ---------------------------------------------------------
step "Creating logs/app.log"
mkdir -p logs
: > logs/app.log   # truncate / create empty file
ok "logs/app.log"

# --- 9. .env (optional convenience) -----------------------------------------
if [[ ! -f .env && -f .env.example ]]; then
  cp .env.example .env
  ok "Created .env from .env.example (edit it with your local values)"
fi

# --- Done --------------------------------------------------------------------
cat <<EOF

\033[1;32m
============================================================
  ✅  Setup complete
============================================================\033[0m

  Virtual env : ./${VENV_DIR}
  Python      : ${PY_VERSION}
  Ollama model: ${OLLAMA_MODEL} (if installed)

  Next steps:
    1. Activate the venv in your shell:
         source ${VENV_DIR}/bin/activate        # macOS / Linux
         source ${VENV_DIR}/Scripts/activate    # Windows (Git Bash)
    2. Make sure the Ollama server is running:
         ollama serve
    3. Launch the app (placeholder for now):
         python main.py

EOF
