#!/bin/bash
# Alpha Skills Installation Script

set -e

echo "Installing Alpha Skills..."

# Determine installation location
if [ -z "$ALPHA_SKILLS_HOME" ]; then
    # Default to ~/alpha-skills
    TARGET_DIR="$HOME/alpha-skills"
else
    TARGET_DIR="$ALPHA_SKILLS_HOME"
fi

echo "Installing to: $TARGET_DIR"

# Check if directory exists
if [ -d "$TARGET_DIR" ]; then
    echo "Warning: $TARGET_DIR already exists"
    read -p "Update existing installation? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Installation cancelled"
        exit 1
    fi
fi

# Clone or update repo
if [ -d "$TARGET_DIR/.git" ]; then
    echo "Updating existing installation..."
    cd "$TARGET_DIR"
    git pull
else
    echo "Cloning alpha-skills..."
    git clone https://github.com/quant-lab/alpha-skills.git "$TARGET_DIR"
fi

# Create OpenCode config directory
OPENCODE_CONFIG_DIR="$HOME/.config/opencode"
mkdir -p "$OPENCODE_CONFIG_DIR"

# Backup existing config
CONFIG_FILE="$OPENCODE_CONFIG_DIR/opencode.json"
if [ -f "$CONFIG_FILE" ]; then
    echo "Backing up existing config..."
    cp "$CONFIG_FILE" "$CONFIG_FILE.bak"
fi

# Add instruction path to config
echo "Updating OpenCode configuration..."

# Check if instructions already includes alpha-skills
if grep -q "alpha-skills" "$CONFIG_FILE" 2>/dev/null; then
    echo "Alpha Skills already configured"
else
    # Create new config with alpha-skills
    cat > "$CONFIG_FILE" << 'EOF'
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    "~/alpha-skills/.opencode/instructions/alpha-skills.md"
  ]
}
EOF
    echo "Config updated"
fi

echo ""
echo "Alpha Skills installed successfully!"
echo ""
echo "To use:"
echo "1. Restart OpenCode"
echo "2. Ask questions about Alpha Lab, factors, Polars, etc."
echo ""
echo "Example questions:"
echo "- 'How to calculate 20-day momentum factor?'"
echo "- 'Why are there so many NaNs in my factor?'"
echo "- 'How to do industry neutralization?'"
echo "- 'How to use Rack to load data?'"