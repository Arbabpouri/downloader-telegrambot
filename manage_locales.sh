#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BOT_DIR="${SCRIPT_DIR}/bot"
LOCALES_DIR="${BOT_DIR}/locales"
POT_FILE="${LOCALES_DIR}/messages.pot"
BABEL_CFG="${BOT_DIR}/babel.cfg"
DOMAIN="messages"

if [ ! -d "$BOT_DIR" ]; then
    echo "Error: bot directory not found at $BOT_DIR"
    exit 1
fi

if [ ! -f "$BABEL_CFG" ]; then
    echo "Error: babel.cfg not found at $BABEL_CFG"
    exit 1
fi

extract() {
    echo "Extracting translatable strings..."
    cd "$BOT_DIR"
    pybabel extract \
        -F babel.cfg \
        -k _ \
        -k gettext \
        -k ngettext \
        -k lazy_gettext \
        -o locales/messages.pot \
        .
    if [ $? -eq 0 ]; then
        echo "✓ Successfully extracted strings to $POT_FILE"
    else
        echo "✗ Failed to extract strings"
        exit 1
    fi
}

update() {
    if [ ! -f "$POT_FILE" ]; then
        echo "Error: POT file not found. Run 'extract' first."
        exit 1
    fi
    
    echo "Updating locale files..."
    cd "$BOT_DIR"
    pybabel update \
        -d locales \
        -D "$DOMAIN" \
        -i locales/messages.pot
    
    if [ $? -eq 0 ]; then
        echo "✓ Successfully updated locale files"
    else
        echo "✗ Failed to update locale files"
        exit 1
    fi
}

compile() {
    echo "Compiling locale files..."
    cd "$BOT_DIR"
    pybabel compile \
        -d locales \
        -D "$DOMAIN"
    
    if [ $? -eq 0 ]; then
        echo "✓ Successfully compiled locale files"
        
        echo "Verifying compiled .mo files..."
        missing_mo=0
        for lang_dir in "$LOCALES_DIR"/*/; do
            if [ -d "$lang_dir/LC_MESSAGES" ]; then
                lang=$(basename "$lang_dir")
                mo_file="$lang_dir/LC_MESSAGES/${DOMAIN}.mo"
                if [ ! -f "$mo_file" ]; then
                    echo "⚠ Warning: Missing .mo file for language '$lang' at $mo_file"
                    missing_mo=1
                fi
            fi
        done
        
        if [ $missing_mo -eq 0 ]; then
            echo "✓ All .mo files are present"
        else
            echo "⚠ Some .mo files are missing. Translations may not work correctly."
        fi
    else
        echo "✗ Failed to compile locale files"
        exit 1
    fi
}

case "${1:-all}" in
    extract)
        extract
        ;;
    update)
        update
        ;;
    compile)
        compile
        ;;
    all)
        extract
        update
        compile
        echo ""
        echo "✓ All locale operations completed successfully"
        ;;
    *)
        echo "Usage: $0 [extract|update|compile|all]"
        echo ""
        echo "Commands:"
        echo "  extract  - Extract translatable strings from Python files"
        echo "  update   - Update all locale .po files with new strings"
        echo "  compile  - Compile all locale .po files to .mo files"
        echo "  all      - Run extract, update, and compile in sequence (default)"
        exit 1
        ;;
esac

