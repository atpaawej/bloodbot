#!/bin/sh
set -eu

REPO="atpaawej/bloodbot"
DEFAULT_VERSION="v0.0.1-alpha"
INSTALL_DIR="${BLOODBOT_INSTALL_DIR:-$HOME/.local/bin}"

err() {
    printf 'error: %s\n' "$*" >&2
    exit 1
}

need_cmd() {
    command -v "$1" >/dev/null 2>&1 || err "required command not found: $1"
}

detect_asset_suffix() {
    os="$(uname -s)"
    arch="$(uname -m)"

    case "$os/$arch" in
        Linux/x86_64 | Linux/amd64)
            printf 'linux-x86_64'
            ;;
        Darwin/arm64)
            printf 'darwin-arm64'
            ;;
        *)
            err "unsupported platform: $os ($arch). Prebuilt binaries are published for Linux x86_64 and macOS arm64. Windows users can use WSL; others can build from source: https://github.com/${REPO}#build-and-verify"
            ;;
    esac
}

resolve_version() {
    if [ -n "${BLOODBOT_VERSION:-}" ]; then
        printf '%s' "$BLOODBOT_VERSION"
        return
    fi

    tag="$(
        curl -fsSL "https://api.github.com/repos/${REPO}/releases?per_page=1" 2>/dev/null \
            | sed -n 's/.*"tag_name"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
            | head -n 1 \
            || true
    )"

    if [ -n "$tag" ]; then
        printf '%s' "$tag"
    else
        printf '%s' "$DEFAULT_VERSION"
    fi
}

compute_sha256() {
    file="$1"
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$file" | awk '{print $1}'
    elif command -v shasum >/dev/null 2>&1; then
        shasum -a 256 "$file" | awk '{print $1}'
    else
        err "required checksum tool not found: install sha256sum or shasum"
    fi
}

lookup_checksum() {
    sums_file="$1"
    target="$2"

    awk -v target="$target" '
        NF >= 2 {
            name = $2
            sub(/^\*/, "", name)
            sub(/^\.\//, "", name)
            if (name == target) {
                print $1
                exit
            }
        }
    ' "$sums_file"
}

main() {
    need_cmd curl
    need_cmd tar

    suffix="$(detect_asset_suffix)"
    version="$(resolve_version)"
    asset="bloodbot-${version}-${suffix}.tar.gz"
    base_url="https://github.com/${REPO}/releases/download/${version}"

    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT INT TERM

    printf 'Downloading bloodbot %s (%s)...\n' "$version" "$suffix"
    curl -fsSL "${base_url}/${asset}" -o "$tmp/$asset" \
        || err "failed to download ${base_url}/${asset}"
    curl -fsSL "${base_url}/SHA256SUMS" -o "$tmp/SHA256SUMS" \
        || err "failed to download ${base_url}/SHA256SUMS"

    expected="$(lookup_checksum "$tmp/SHA256SUMS" "$asset")"
    [ -n "$expected" ] || err "checksum entry for ${asset} not found in SHA256SUMS"

    actual="$(compute_sha256 "$tmp/$asset")"
    [ "$actual" = "$expected" ] || err "SHA-256 checksum mismatch for ${asset} (expected ${expected}, got ${actual})"

    tar -xzf "$tmp/$asset" -C "$tmp"
    [ -f "$tmp/bloodbot" ] || err "archive ${asset} did not contain expected binary 'bloodbot'"

    mkdir -p "$INSTALL_DIR"
    cp "$tmp/bloodbot" "$INSTALL_DIR/bloodbot.tmp"
    chmod 0755 "$INSTALL_DIR/bloodbot.tmp"
    mv -f "$INSTALL_DIR/bloodbot.tmp" "$INSTALL_DIR/bloodbot"

    printf 'Installed bloodbot %s to %s/bloodbot\n' "$version" "$INSTALL_DIR"

    if [ -d "$tmp/skills" ]; then
        SKILLS_DIR="${BLOODBOT_BUNDLED_SKILLS_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/bloodbot/skills}"
        mkdir -p "$(dirname "$SKILLS_DIR")"
        rm -rf "$SKILLS_DIR.new" "$SKILLS_DIR.old"
        cp -a "$tmp/skills" "$SKILLS_DIR.new"
        if [ -e "$SKILLS_DIR" ]; then
            mv "$SKILLS_DIR" "$SKILLS_DIR.old"
        fi
        mv "$SKILLS_DIR.new" "$SKILLS_DIR"
        rm -rf "$SKILLS_DIR.old"
        printf 'Installed bundled skills to %s\n' "$SKILLS_DIR"
    fi

    if [ -d "$tmp/plugins" ]; then
        PLUGINS_DIR="${BLOODBOT_BUNDLED_PLUGINS_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/bloodbot/plugins}"
        mkdir -p "$(dirname "$PLUGINS_DIR")"
        rm -rf "$PLUGINS_DIR.new" "$PLUGINS_DIR.old"
        cp -a "$tmp/plugins" "$PLUGINS_DIR.new"
        if [ -e "$PLUGINS_DIR" ]; then
            mv "$PLUGINS_DIR" "$PLUGINS_DIR.old"
        fi
        mv "$PLUGINS_DIR.new" "$PLUGINS_DIR"
        rm -rf "$PLUGINS_DIR.old"
        printf 'Installed bundled plugins to %s\n' "$PLUGINS_DIR"
    fi

    case ":${PATH:-}:" in
        *":${INSTALL_DIR}:"*)
            ;;
        *)
            printf '\nNote: %s is not in your PATH.\n' "$INSTALL_DIR"
            printf 'Add it with:\n'
            printf '  export PATH="%s:$PATH"\n' "$INSTALL_DIR"
            ;;
    esac

    printf '\nRun: bloodbot\n'
}

main "$@"
