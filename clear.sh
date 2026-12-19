set -e

printf "Clearing Cached Files ...\n"
find . -type d -name "__pycache__" -exec rm -rf {} +
printf "Clear Completed!"
sleep 3

clear