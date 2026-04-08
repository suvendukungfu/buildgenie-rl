#!/bin/bash

# BuildGenie-RL: Winner-Level Submission Packager
# Author: Suvendu Kumar Sahoo
# Strategy: "Do not fail during submission"

PROJECT_NAME="BuildGenie-RL_Submission"
SUBMISSION_DIR="submission_package"

echo "🚀 Starting professional packaging for $PROJECT_NAME..."

# 1. Clean up old packages
rm -rf "$SUBMISSION_DIR"
rm -f "${PROJECT_NAME}.zip"

# 2. Create target structure
mkdir -p "$SUBMISSION_DIR"

# 3. Copy essential source files
echo "📦 Copying source files..."
cp environment.py "$SUBMISSION_DIR/"
cp models.py "$SUBMISSION_DIR/"
cp inference.py "$SUBMISSION_DIR/"
cp validate.py "$SUBMISSION_DIR/"
cp multi_agent_arena.py "$SUBMISSION_DIR/"
cp frontend.html "$SUBMISSION_DIR/"
cp requirement.txt "$SUBMISSION_DIR/"
cp README.md "$SUBMISSION_DIR/"
cp openenv.yaml "$SUBMISSION_DIR/"
cp Dockerfile "$SUBMISSION_DIR/"

# 4. Copy modular tasks
mkdir -p "$SUBMISSION_DIR/tasks"
cp tasks/__init__.py "$SUBMISSION_DIR/tasks/"
cp tasks/common.py "$SUBMISSION_DIR/tasks/"
cp tasks/easy.py "$SUBMISSION_DIR/tasks/"
cp tasks/medium.py "$SUBMISSION_DIR/tasks/"
cp tasks/hard.py "$SUBMISSION_DIR/tasks/"

# 5. Copy server logic
mkdir -p "$SUBMISSION_DIR/server"
cp server/__init__.py "$SUBMISSION_DIR/server/"
cp server/app.py "$SUBMISSION_DIR/server/"

# 6. Copy test suite
mkdir -p "$SUBMISSION_DIR/tests"
cp tests/conftest.py "$SUBMISSION_DIR/tests/"
cp tests/test_environment.py "$SUBMISSION_DIR/tests/"
cp tests/test_server.py "$SUBMISSION_DIR/tests/"

# 7. Verify contents
echo "🔍 Verifying submission contents..."
ls -R "$SUBMISSION_DIR"

# 7. Create final ZIP (Winner Format)
echo "💎 Bundling into ${PROJECT_NAME}.zip..."
zip -r "${PROJECT_NAME}.zip" "$SUBMISSION_DIR" -x "*.DS_Store*" "*__pycache__*" "*.pyc*" "venv/*" ".git/*"

echo "✅ Packaging complete! Your winner-level submission is ready: ${PROJECT_NAME}.zip"
