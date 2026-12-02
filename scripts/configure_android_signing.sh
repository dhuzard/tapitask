#!/usr/bin/env bash
# Run locally from the machine that owns the existing release keystore.
# The secrets travel over stdin to GitHub CLI, never as command arguments.
set -euo pipefail
if [[ "$#" != 3 ]]; then
    echo "Usage: bash scripts/configure_android_signing.sh KEYSTORE KEY_PROPERTIES PREVIOUS_SIGNED_APK" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
repo=dhuzard/tapitask
[[ -s "$1" && -s "$2" && -s "$3" ]] || { echo "All three files must exist and be nonempty." >&2; exit 1; }
command -v gh >/dev/null || { echo "Install GitHub CLI and run gh auth login first." >&2; exit 1; }
gh auth status
# Pin the certificate from a previously distributed, verified release APK;
# the CI build must match it exactly before any APK is published.
cert=$(bash "$root/scripts/android_ci_signing.sh" fingerprint "$3")
base64 -w0 -- "$1" | gh secret set TAPITASK_KEYSTORE_B64 --repo "$repo"
gh secret set TAPITASK_KEY_PROPERTIES --repo "$repo" < "$2"
gh variable set TAPITASK_SIGNING_CERT_SHA256 --repo "$repo" --body "$cert"
printf 'Signing inputs configured for %s.\nExpected certificate: %s\n' "$repo" "$cert"
echo "The existing key was not modified. Keep its backup; run the signed Android test workflow after merge."
