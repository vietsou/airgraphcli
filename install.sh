#!/usr/bin/env bash
# airgraphCLI installer.
# Installs the airgraphCLI command into ~/.local/bin.
#
# Local install (from a cloned repo):
#   ./install.sh
#
# One-liner (download + install):
#   curl -fsSL https://raw.githubusercontent.com/vietsou/airgraphcli/main/install.sh | bash
set -euo pipefail

RAW_URL="https://raw.githubusercontent.com/vietsou/airgraphcli/main/airgraphcli.py"
BIN_DIR="${HOME}/.local/bin"
TARGET="${BIN_DIR}/airgraphCLI"

# Need python3.
if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 is required but not found." >&2
    exit 1
fi

mkdir -p "${BIN_DIR}"

# Prefer the local script (cloned repo); otherwise download it.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -n "${SCRIPT_DIR}" ] && [ -f "${SCRIPT_DIR}/airgraphcli.py" ]; then
    cp "${SCRIPT_DIR}/airgraphcli.py" "${TARGET}"
    echo "Installed from local file."
else
    echo "Downloading airgraphCLI..."
    curl -fsSL "${RAW_URL}" -o "${TARGET}"
fi

chmod +x "${TARGET}"
echo "Installed: ${TARGET}"

# Warn if ~/.local/bin is not on PATH.
case ":${PATH}:" in
    *":${BIN_DIR}:"*) ;;
    *)
        echo
        echo "NOTE: ${BIN_DIR} is not on your PATH. Add this to your ~/.bashrc:"
        echo "    export PATH=\"\$HOME/.local/bin:\$PATH\""
        echo "Then run:  source ~/.bashrc"
        ;;
esac

echo
echo "Done. Try:  airgraphCLI --help"
