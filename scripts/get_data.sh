#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f household_power_consumption.txt ]; then
  echo "Dataset sudah tersedia."
  exit 0
fi
url="https://archive.ics.uci.edu/ml/machine-learning-databases/00235/household_power_consumption.zip"
wget -O household_power_consumption.zip "$url"
unzip -o household_power_consumption.zip household_power_consumption.txt
