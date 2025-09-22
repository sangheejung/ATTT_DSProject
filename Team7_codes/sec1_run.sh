#!/bin/bash

# Declare the array of strings
declare -a strings=("nips" "iccv" "icml" "iclr" "cvpr" "emnlp")

for str in "${strings[@]}"; do
    log_file="logs/logs_${str}_0_50.txt"
    # Run the python script with nohup and send the output to /dev/null
    nohup python abs.py --year 0 --venue "$str" --cite 50 > "$log_file" 2>&1 &
done

# Wait for all background jobs to finish
wait
