#!/bin/zsh
# Sauvegarder tes réglages de Steve dans un dépôt GitHub privé. Double-clique ce fichier, ou : zsh outils/sauvegarder.command
#
# La première fois, il crée le dépôt privé (JERVIS_SAUVEGARDE_DEPOT, « jervis-sauvegarde » par défaut) ; ensuite il
# n'envoie que ce qui a changé. Tes mots de passe, les cookies de son navigateur, tes documents et vos conversations
# restent sur le Mac. Il faut gh connecté à ton compte (gh auth login).
set -euo pipefail
cd "$(dirname "$0")/.."
.venv/bin/python -m jervis.sauvegarde "$@"
