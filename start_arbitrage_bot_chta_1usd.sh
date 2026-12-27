#! /bin/bash

while true
do
   ## allow CEX nonkyc trade to finish in 30 minutes to avoid duplicate trades, enabled all pairs except ARRR
   timeout 1800 python3 /opt/adex_microbot/arbitrage.py --coin CHTA --usd_unit 1.0 --min_cex_usd_unit 1.4  --WCHTA True --DASH True --PIVX True 2>&1 >> /root/arb.log &
   sleep 180
done
