#!/bin/bash

# Path to your autorun script
AUTORUN="$PWD/autorun.sh"

# First, test if autorun.sh runs without errors
echo "Testing autorun.sh..."
bash "$AUTORUN"
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "autorun.sh ran successfully. Copying to .bashrc and .profile...
    chmod +x autorun.sh
    # Backup existing files
    cp ~/.bashrc ~/.bashrc.bak
    cp ~/.profile ~/.profile.bak

    # Append autorun.sh call if not already present
    grep -qxF "$AUTORUN" ~/.bashrc || echo "$AUTORUN" >> ~/.bashrc
    grep -qxF "$AUTORUN" ~/.profile || echo "$AUTORUN" >> ~/.profile

    echo "autorun.sh added to startup scripts successfully."
else
    echo "autorun.sh encountered errors (exit code $EXIT_CODE). Not copying."
fi

