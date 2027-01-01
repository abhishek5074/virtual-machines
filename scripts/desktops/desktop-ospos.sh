#!/bin/bash

mkdir -p /home/laboratory/Desktop
cd /home/laboratory/Desktop

touch ospos-auto-login.desktop
desktop-file-edit \
    --set-name="Open Cashier Session" \
    --set-key="Type" --set-value="Application" \
    --set-key="Exec" --set-value="/home/laboratory/auto_login" \
    --set-key="Icon" --set-value="firefox-esr" \
    ospos-auto-login.desktop
chmod +x ospos-auto-login.desktop