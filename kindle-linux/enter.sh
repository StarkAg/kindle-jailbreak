#!/bin/sh
# enter.sh - Bring the Debian environment up (if needed) and drop into a shell.
DIR=$(dirname "$0")
sh "$DIR/debian-up.sh"
exec chroot /var/tmp/debian /bin/bash -l
