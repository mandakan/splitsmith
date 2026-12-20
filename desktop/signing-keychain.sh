#!/usr/bin/env bash
# Sourced by release.sh: choose the signing keychain, unlock it, and prove it
# signs before a long build starts.
#
# The Developer ID identity lives in a keychain of its own,
# $SPLITSMITH_SIGNING_KEYCHAIN (default
# ~/.appstoreconnect/signing/splitsmith/splitsmith-signing.keychain), with its
# generated password in keychain.password beside it. A locked keychain still
# lists its identities, so find-identity alone passes and codesign then fails
# with errSecInternalComponent, or asks for a password nobody has.
#
# Without that file the identity is looked up on the search list, as before.
# Exports CSC_KEYCHAIN, which electron-builder hands to codesign.

prepare_signing_keychain() {
  local keychain="${SPLITSMITH_SIGNING_KEYCHAIN:-$HOME/.appstoreconnect/signing/splitsmith/splitsmith-signing.keychain}"
  local password_file identity probe out
  local scope=()
  if [ -f "$keychain" ]; then
    password_file="$(dirname "$keychain")/keychain.password"
    [ -f "$password_file" ] || { echo "no keychain.password beside $keychain" >&2; return 1; }
    # codesign builds the certificate chain from the search list only.
    security list-keychains -d user | grep -qF "\"$keychain\"" \
      || { echo "$keychain is not on the keychain search list (security list-keychains -d user)" >&2; return 1; }
    # An unlocked keychain accepts any password, so lock it first: a stale
    # password file then shows here and not on the next login.
    security lock-keychain "$keychain" || return 1
    security unlock-keychain -p "$(tr -d '[:space:]' < "$password_file")" "$keychain" \
      || { echo "$password_file does not open $keychain" >&2; return 1; }
    export CSC_KEYCHAIN="$keychain"
    scope=("$keychain")
  elif [ -n "${SPLITSMITH_SIGNING_KEYCHAIN:-}" ]; then
    echo "SPLITSMITH_SIGNING_KEYCHAIN points at a missing file: $keychain" >&2
    return 1
  fi

  # ${a[@]+...}: macOS ships bash 3.2, where an empty array is unset under -u.
  identity="$(security find-identity -v -p codesigning ${scope[@]+"${scope[@]}"} \
    | awk '/Developer ID Application/ { print $2; exit }')"
  [ -n "$identity" ] || { echo "no Developer ID Application identity in ${scope[0]:-the keychain}" >&2; return 1; }

  probe="$(mktemp "${TMPDIR:-/tmp}/splitsmith-sign-probe.XXXXXX")" || return 1
  cp /bin/echo "$probe"
  if ! out="$(codesign --force ${scope[@]+--keychain "${scope[@]}"} --sign "$identity" "$probe" 2>&1)"; then
    rm -f "$probe"
    echo "the Developer ID key cannot sign from this session: $out" >&2
    return 1
  fi
  rm -f "$probe"
}
