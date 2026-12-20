#!/usr/bin/env python3
import os
import sys
import json
import time
import mnemonic
import requests
import pykomodefi
import subprocess
import argparse
from const import (
    ACTIVE_TASKS,
    USERPASS_FILE,
    PRICE_URLS,
    ERROR_EVENTS,
    BOT_PARAMS_FILE,
    BOT_SETTINGS_FILE,
    ACTIVATE_COMMANDS,
    MM2_LOG_FILE,
    MM2BIN,
    MM2_JSON_FILE,
    COINS_LIST
)
from helpers import (
    color_input,
    success_print,
    status_print,
    table_print,
    error_print,
    sleep_message,
    preexec,
    get_mm2,
    get_price,
    get_order_count,
    get_valid_input,
    sec_to_hms,
    generate_rpc_pass,
    get_prices
)

def main(args):
    original_subprocess_run = subprocess.run
    original_print = print

    def place_command_enabled(command):
        if not isinstance(command, str):
            return True

        fields = command.split("|", 1)[0].split()
        if len(fields) < 3 or not fields[0].startswith("./place_"):
            return True

        pair_coins = {
            fields[1].removesuffix("-BEP20"),
            fields[2].removesuffix("-BEP20"),
        }
        selected_pair_coins = pair_coins.intersection({"NENG", "CHTA"})
        if not selected_pair_coins:
            return True
        if args.coin == "both":
            return True
        if selected_pair_coins == {"NENG", "CHTA"}:
            return False
        return args.coin in selected_pair_coins

    def filtered_subprocess_run(command, *popenargs, **kwargs):
        if isinstance(command, str) and command.startswith("./place_"):
            if not place_command_enabled(command):
                return subprocess.CompletedProcess(command, 0)
        return original_subprocess_run(command, *popenargs, **kwargs)

    def filtered_print(*values, **kwargs):
        if values and isinstance(values[0], str) and values[0].startswith("./place_"):
            if not place_command_enabled(values[0]):
                return
        original_print(*values, **kwargs)

    subprocess.run = filtered_subprocess_run
    print = filtered_print

    current_prices = get_prices()
    USD_unit = args.usd_unit
    base_spread = args.base_spread
    
    # trading pair min_usd = $0.05
    NENG_unit = round ((USD_unit / float(current_prices["NENG"]["last_price"])), 4)
    CHTA_unit = round ((USD_unit / float(current_prices["CHTA"]["last_price"])), 4)
    
    print ("/root/mmtools/cancel_all_orders")
    result = subprocess.run("/root/mmtools/cancel_all_orders", shell=True)

    ## start ARRR/DGB/KMD pair on new MM2 scripts, mmtool not used
    os.chdir('/root/atomicDEX-API/target/debug')
    print("path changed to /root/atomicDEX-API/target/debug")

    # Private Chain FIRO pair
    NENG_FIRO_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["FIRO"]["last_price"])
    FIRO_NENG_price = float(current_prices["FIRO"]["last_price"]) / float(current_prices["NENG"]["last_price"])
    print(" NENG/FIRO mkt price: {}\t FIRO/NENG mkt price: {}".format(str(NENG_FIRO_price), str(FIRO_NENG_price)))
    CHTA_FIRO_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["FIRO"]["last_price"])
    FIRO_CHTA_price = float(current_prices["FIRO"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
    print(" CHTA/FIRO mkt price: {}\t FIRO/CHTA mkt price: {}".format(str(CHTA_FIRO_price), str(FIRO_CHTA_price)))
    FIRO_unit = round((USD_unit / float(current_prices["FIRO"]["last_price"])), 8)
    # main coin pair FIRO with CHTA NENG
    for i in range(1, 4):
        spread = base_spread * i
        print("./place_fastbuy.sh CHTA FIRO {} {} | jq '.'".format((CHTA_FIRO_price / (1 + spread)), (CHTA_unit * i)))
        result = subprocess.run("./place_fastbuy.sh CHTA FIRO {} {} | jq '.'".format((CHTA_FIRO_price / (1 + spread)), (CHTA_unit * i)), shell=True)
        print("./place_fastsell.sh CHTA FIRO {} {} | jq '.'".format((CHTA_FIRO_price * (1 + spread)), (CHTA_unit * i)))
        result = subprocess.run("./place_fastsell.sh CHTA FIRO {} {} | jq '.'".format((CHTA_FIRO_price * (1 + spread)), (CHTA_unit * i)), shell=True)

        print("./place_fastbuy.sh NENG FIRO {} {} | jq '.'".format((NENG_FIRO_price / (1 + spread)), (NENG_unit * i)))
        result = subprocess.run("./place_fastbuy.sh NENG FIRO {} {} | jq '.'".format((NENG_FIRO_price / (1 + spread)), (NENG_unit * i)), shell=True)
        print("./place_fastsell.sh NENG FIRO {} {} | jq '.'".format((NENG_FIRO_price * (1 + spread)), (NENG_unit * i)))
        result = subprocess.run("./place_fastsell.sh NENG FIRO {} {} | jq '.'".format((NENG_FIRO_price * (1 + spread)), (NENG_unit * i)), shell=True)


  
    # Private Chain ARRR pair
    if args.ARRR:
        NENG_ARRR_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["ARRR"]["last_price"])
        ARRR_NENG_price = float(current_prices["ARRR"]["last_price"]) / float(current_prices["NENG"]["last_price"])
        print(" NENG/ARRR mkt price: {}\t ARRR/NENG mkt price: {}".format(str(NENG_ARRR_price), str(ARRR_NENG_price)))
        CHTA_ARRR_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["ARRR"]["last_price"])
        ARRR_CHTA_price = float(current_prices["ARRR"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
        print(" CHTA/ARRR mkt price: {}\t ARRR/CHTA mkt price: {}".format(str(CHTA_ARRR_price), str(ARRR_CHTA_price)))
        ARRR_unit = round((USD_unit / float(current_prices["ARRR"]["last_price"])), 8)
        # main coin pair ARRR with CHTA NENG
        for i in range(1, 2):
            spread = base_spread * i
            print("./place_fastorder.sh CHTA ARRR {} {} | jq '.'".format((CHTA_ARRR_price * (1 + spread)), CHTA_unit))
            result = subprocess.run("./place_fastorder.sh CHTA ARRR {} {} | jq '.'".format((CHTA_ARRR_price * (1 + spread)), CHTA_unit), shell=True)
            print("./place_fastorder.sh ARRR CHTA {} {} | jq '.'".format((ARRR_CHTA_price * (1 + spread)), ARRR_unit))
            result = subprocess.run("./place_fastorder.sh ARRR CHTA {} {} | jq '.'".format((ARRR_CHTA_price * (1 + spread)), ARRR_unit), shell=True)

            print("./place_fastorder.sh NENG ARRR {} {} | jq '.'".format((NENG_ARRR_price * (1 + spread)), NENG_unit))
            result = subprocess.run("./place_fastorder.sh NENG ARRR {} {} | jq '.'".format((NENG_ARRR_price * (1 + spread)), NENG_unit), shell=True)
            print("./place_fastorder.sh ARRR NENG {} {} | jq '.'".format((ARRR_NENG_price * (1 + spread)), ARRR_unit))
            result = subprocess.run("./place_fastorder.sh ARRR NENG {} {} | jq '.'".format((ARRR_NENG_price * (1 + spread)), ARRR_unit), shell=True)
    
   
    # rest of pairs with CHTA NENG
    NENG_KMD_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["KMD"]["last_price"])
    KMD_NENG_price = float(current_prices["KMD"]["last_price"]) / float(current_prices["NENG"]["last_price"])
    CHTA_KMD_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["KMD"]["last_price"])
    KMD_CHTA_price = float(current_prices["KMD"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
    print (" NENG/KMD mkt price: {}\t CHTA/KMD mkt price: {}".format(str(NENG_KMD_price), str(CHTA_KMD_price)))
    KMD_unit =  round ((USD_unit / float(current_prices["KMD"]["last_price"])), 8)
        
    NENG_DGB_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["DGB"]["last_price"])
    DGB_NENG_price = float(current_prices["DGB"]["last_price"]) / float(current_prices["NENG"]["last_price"])
    print (" NENG/DGB mkt price: {}\t DGB/NENG mkt price: {}".format(str(NENG_DGB_price), str(DGB_NENG_price)))
    CHTA_DGB_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["DGB"]["last_price"])
    DGB_CHTA_price = float(current_prices["DGB"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
    print (" CHTA/DGB mkt price: {}\t DGB/CHTA mkt price: {}".format(str(CHTA_DGB_price), str(DGB_CHTA_price)))
           
    ## trading pair min_usd = $0.05, NENG_unit CHTA_unit unchanged
    DGB_unit =  round ((USD_unit / float(current_prices["DGB"]["last_price"])), 8)
    
    ## add LTC-segwit pair
    CHTA_LTC_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["LTC"]["last_price"])
    LTC_CHTA_price = float(current_prices["LTC"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
    print (" CHTA/LTC mkt price: {}\t LTC/CHTA mkt price: {}".format(str(CHTA_LTC_price), str(LTC_CHTA_price)))
    NENG_LTC_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["LTC"]["last_price"])
    LTC_NENG_price = float(current_prices["LTC"]["last_price"]) / float(current_prices["NENG"]["last_price"])
    print (" NENG/LTC mkt price: {}\t LTC/NENG mkt price: {}".format(str(NENG_LTC_price), str(LTC_NENG_price)))
    LTC_unit =  round ((USD_unit / float(current_prices["LTC"]["last_price"])), 8)
        
    if args.USDT_POOL:
        # USDT pair in nonKYC exchange is less liquid. Use Doge pair converted price instead as below
        NENG_USDT_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["USDT"]["last_price"])
        USDT_NENG_price = float(current_prices["USDT"]["last_price"]) / float(current_prices["NENG"]["last_price"])
        print (" NENG/USDT mkt price: {}\t USDT/NENG mkt price: {}".format(str(NENG_USDT_price), str(USDT_NENG_price)))
        CHTA_USDT_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["USDT"]["last_price"])
        USDT_CHTA_price = float(current_prices["USDT"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
        print (" CHTA/USDT mkt price: {}\t USDT/CHTA mkt price: {}".format(str(CHTA_USDT_price), str(USDT_CHTA_price)))
        USDT_unit = USD_unit

    if args.NENGCHTA_POOL:
        NENG_CHTA_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
        CHTA_NENG_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["NENG"]["last_price"])
        print (" NENG/CHTA mkt price: {}\t CHTA/NENG mkt price: {}".format(str(NENG_CHTA_price), str(CHTA_NENG_price)))

    ## use new komododif scripts to support DGB-segwit
    ## the setprice will overwrite old order, one order pair only
    ## setprice in place_order.sh is sell always
    for j in range(1, 2):
        spread = base_spread * j
 
        print("./place_order.sh CHTA LTC-segwit {} {} | jq '.'".format((CHTA_LTC_price * (1 + spread)), CHTA_unit))
        result = subprocess.run("./place_order.sh CHTA LTC-segwit {} {} | jq '.'".format((CHTA_LTC_price * (1 + spread)), CHTA_unit), shell=True)
        print("./place_order.sh LTC-segwit CHTA {} {} | jq '.'".format((LTC_CHTA_price * (1 + spread)), LTC_unit))
        result = subprocess.run("./place_order.sh LTC-segwit CHTA {} {} | jq '.'".format((LTC_CHTA_price * (1 + spread)), LTC_unit), shell=True)

        print("./place_order.sh NENG LTC-segwit {} {} | jq '.'".format((NENG_LTC_price * (1 + spread)), NENG_unit))
        result = subprocess.run("./place_order.sh NENG LTC-segwit {} {} | jq '.'".format((NENG_LTC_price * (1 + spread)), NENG_unit), shell=True)
        print("./place_order.sh LTC-segwit NENG {} {} | jq '.'".format((LTC_NENG_price * (1 + spread)), LTC_unit))
        result = subprocess.run("./place_order.sh LTC-segwit NENG {} {} | jq '.'".format((LTC_NENG_price * (1 + spread)), LTC_unit), shell=True)

        print("./place_order.sh CHTA DGB-segwit {} {} | jq '.'".format((CHTA_DGB_price * (1 + spread)), CHTA_unit))
        result = subprocess.run("./place_order.sh CHTA DGB-segwit {} {} | jq '.'".format((CHTA_DGB_price * (1 + spread)), CHTA_unit), shell=True)
        print("./place_order.sh DGB-segwit CHTA {} {} | jq '.'".format((DGB_CHTA_price * (1 + spread)), DGB_unit))
        result = subprocess.run("./place_order.sh DGB-segwit CHTA {} {} | jq '.'".format((DGB_CHTA_price * (1 + spread)), DGB_unit), shell=True)

        print("./place_order.sh NENG DGB-segwit {} {} | jq '.'".format((NENG_DGB_price * (1 + spread)), NENG_unit))
        result = subprocess.run("./place_order.sh NENG DGB-segwit {} {} | jq '.'".format((NENG_DGB_price * (1 + spread)), NENG_unit), shell=True)
        print("./place_order.sh DGB-segwit NENG {} {} | jq '.'".format((DGB_NENG_price * (1 + spread)), DGB_unit))
        result = subprocess.run("./place_order.sh DGB-segwit NENG {} {} | jq '.'".format((DGB_NENG_price * (1 + spread)), DGB_unit), shell=True)

        print("./place_fastorder.sh CHTA KMD {} {} | jq '.'".format((CHTA_KMD_price * (1 + spread)), CHTA_unit))
        result = subprocess.run("./place_fastorder.sh CHTA KMD {} {} | jq '.'".format((CHTA_KMD_price * (1 + spread)), CHTA_unit), shell=True)
        print("./place_fastorder.sh KMD CHTA {} {} | jq '.'".format((KMD_CHTA_price * (1 + spread)), KMD_unit))
        result = subprocess.run("./place_fastorder.sh KMD CHTA {} {} | jq '.'".format((KMD_CHTA_price * (1 + spread)), KMD_unit), shell=True)

        print("./place_fastorder.sh NENG KMD {} {} | jq '.'".format((NENG_KMD_price * (1 + spread)), NENG_unit))
        result = subprocess.run("./place_fastorder.sh NENG KMD {} {} | jq '.'".format((NENG_KMD_price * (1 + spread)), NENG_unit), shell=True)
        print("./place_fastorder.sh KMD NENG {} {} | jq '.'".format((KMD_NENG_price * (1 + spread)), KMD_unit))
        result = subprocess.run("./place_fastorder.sh KMD NENG {} {} | jq '.'".format((KMD_NENG_price * (1 + spread)), KMD_unit), shell=True)

        if args.USDT_POOL:
            print("./place_order.sh CHTA USDT-PLG20 {} {} | jq '.'".format((CHTA_USDT_price * (1 + spread)), (CHTA_unit * 3)))
            result = subprocess.run("./place_order.sh CHTA USDT-PLG20 {} {} | jq '.'".format((CHTA_USDT_price * (1 + spread)), (CHTA_unit * 3)), shell=True)
            print("./place_order.sh USDT-PLG20 CHTA {} {} | jq '.'".format((USDT_CHTA_price * (1 + spread)), (USDT_unit * 3)))
            result = subprocess.run("./place_order.sh USDT-PLG20 CHTA {} {} | jq '.'".format((USDT_CHTA_price * (1 + spread)), (USDT_unit * 3)), shell=True)

            ## to avoid identical buy / sell price on NENG/USDT on -+1% spread, additional +0.5% spread added, making the total bid/ask spread 2.5% 
            print("./place_order.sh NENG USDT-PLG20 {} {} | jq '.'".format((NENG_USDT_price * (1 + spread + 0.005)), (NENG_unit * 3)))
            result = subprocess.run("./place_order.sh NENG USDT-PLG20 {} {} | jq '.'".format((NENG_USDT_price * (1 + spread + 0.005)), (NENG_unit * 3)), shell=True)
            print("./place_order.sh USDT-PLG20 NENG {} {} | jq '.'".format((USDT_NENG_price * (1 + spread)), (USDT_unit * 3)))
            result = subprocess.run("./place_order.sh USDT-PLG20 NENG {} {} | jq '.'".format((USDT_NENG_price * (1 + spread)), (USDT_unit * 3)), shell=True)
        
        if args.NENGCHTA_POOL:
            # NENG/CHTA pool use default $1 USD size and 0.05% spread
            # this block of placing order must be at last block of code due to the size/spread change.
            ncUSD_unit = args.ncusd_unit
            ncspread = 0.0005
            ncNENG_unit = round ((ncUSD_unit / float(current_prices["NENG"]["last_price"])), 4)
            ncCHTA_unit = round ((ncUSD_unit / float(current_prices["CHTA"]["last_price"])), 4)
            print("./place_order.sh NENG CHTA {} {} | jq '.'".format((NENG_CHTA_price * (1 + ncspread)), ncNENG_unit))
            result = subprocess.run("./place_order.sh NENG CHTA {} {} | jq '.'".format((NENG_CHTA_price * (1 + ncspread)), ncNENG_unit), shell=True)
            print("./place_order.sh CHTA NENG {} {} | jq '.'".format((CHTA_NENG_price * (1 + ncspread)), ncCHTA_unit))
            result = subprocess.run("./place_order.sh CHTA NENG {} {} | jq '.'".format((CHTA_NENG_price * (1 + ncspread)), ncCHTA_unit), shell=True)

    # Private coin DASH pair
    if args.DASH:
        NENG_DASH_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["DASH"]["last_price"])
        DASH_NENG_price = float(current_prices["DASH"]["last_price"]) / float(current_prices["NENG"]["last_price"])
        print(" NENG/DASH mkt price: {}\t DASH/NENG mkt price: {}".format(str(NENG_DASH_price), str(DASH_NENG_price)))
        CHTA_DASH_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["DASH"]["last_price"])
        DASH_CHTA_price = float(current_prices["DASH"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
        print(" CHTA/DASH mkt price: {}\t DASH/CHTA mkt price: {}".format(str(CHTA_DASH_price), str(DASH_CHTA_price)))
        DASH_unit = round((USD_unit / float(current_prices["DASH"]["last_price"])), 8)
        # main coin pair DASH with CHTA NENG
        for i in range(1, 2):
            spread = base_spread * i
            print("./place_order.sh CHTA DASH {} {} | jq '.'".format((CHTA_DASH_price * (1 + spread)), CHTA_unit))
            result = subprocess.run("./place_order.sh CHTA DASH {} {} | jq '.'".format((CHTA_DASH_price * (1 + spread)), CHTA_unit), shell=True)
            print("./place_order.sh DASH CHTA {} {} | jq '.'".format((DASH_CHTA_price * (1 + spread)), DASH_unit))
            result = subprocess.run("./place_order.sh DASH CHTA {} {} | jq '.'".format((DASH_CHTA_price * (1 + spread)), DASH_unit), shell=True)

            print("./place_order.sh NENG DASH {} {} | jq '.'".format((NENG_DASH_price * (1 + spread)), NENG_unit))
            result = subprocess.run("./place_order.sh NENG DASH {} {} | jq '.'".format((NENG_DASH_price * (1 + spread)), NENG_unit), shell=True)
            print("./place_order.sh DASH NENG {} {} | jq '.'".format((DASH_NENG_price * (1 + spread)), DASH_unit))
            result = subprocess.run("./place_order.sh DASH NENG {} {} | jq '.'".format((DASH_NENG_price * (1 + spread)), DASH_unit), shell=True)

    # Private coin PIVX pair
    if args.PIVX:
        NENG_PIVX_price = float(current_prices["NENG"]["last_price"]) / float(current_prices["PIVX"]["last_price"])
        PIVX_NENG_price = float(current_prices["PIVX"]["last_price"]) / float(current_prices["NENG"]["last_price"])
        print(" NENG/PIVX mkt price: {}\t PIVX/NENG mkt price: {}".format(str(NENG_PIVX_price), str(PIVX_NENG_price)))
        CHTA_PIVX_price = float(current_prices["CHTA"]["last_price"]) / float(current_prices["PIVX"]["last_price"])
        PIVX_CHTA_price = float(current_prices["PIVX"]["last_price"]) / float(current_prices["CHTA"]["last_price"])
        print(" CHTA/PIVX mkt price: {}\t PIVX/CHTA mkt price: {}".format(str(CHTA_PIVX_price), str(PIVX_CHTA_price)))
        PIVX_unit = round((USD_unit / float(current_prices["PIVX"]["last_price"])), 8)
        # main coin pair PIVX with CHTA NENG
        for i in range(1, 2):
            spread = base_spread * i
            print("./place_order.sh CHTA PIVX {} {} | jq '.'".format((CHTA_PIVX_price * (1 + spread)), CHTA_unit))
            result = subprocess.run("./place_order.sh CHTA PIVX {} {} | jq '.'".format((CHTA_PIVX_price * (1 + spread)), CHTA_unit), shell=True)
            print("./place_order.sh PIVX CHTA {} {} | jq '.'".format((PIVX_CHTA_price * (1 + spread)), PIVX_unit))
            result = subprocess.run("./place_order.sh PIVX CHTA {} {} | jq '.'".format((PIVX_CHTA_price * (1 + spread)), PIVX_unit), shell=True)

            print("./place_order.sh NENG PIVX {} {} | jq '.'".format((NENG_PIVX_price * (1 + spread)), NENG_unit))
            result = subprocess.run("./place_order.sh NENG PIVX {} {} | jq '.'".format((NENG_PIVX_price * (1 + spread)), NENG_unit), shell=True)
            print("./place_order.sh PIVX NENG {} {} | jq '.'".format((PIVX_NENG_price * (1 + spread)), PIVX_unit))
            result = subprocess.run("./place_order.sh PIVX NENG {} {} | jq '.'".format((PIVX_NENG_price * (1 + spread)), PIVX_unit), shell=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--coin', choices=('NENG', 'CHTA', 'both'), default='both',
                        help='coin pairs to run [choices: NENG, CHTA, both; default: both]')
    parser.add_argument('--usd_unit', type=float, nargs='?', default=0.05 , 
                        help='USD_unit - trading amount on USD worth, [default: 0.05]')
    parser.add_argument('--ncusd_unit', type=float, nargs='?', default=1.0 ,
                        help='ncUSD_unit - trading amount on USD worth for NENG/CHTA pair, [default: 1.0]')
    parser.add_argument('--base_spread', nargs='?', type=float, default=0.01 ,
                        help='base spread in fraction from mkt price [default: 0.01]')
    parser.add_argument('--USDT_POOL', nargs='?', type=bool, default=False ,
                        help='enable USDT-PLG20 pool [default: False]')
    parser.add_argument('--NENGCHTA_POOL', nargs='?', type=bool, default=False ,
                        help='enable NENG-CHTA pool [default: False]')
    parser.add_argument('--ARRR', nargs='?', type=bool, default=False,
                        help='enable Pirate Chain (ARRR) [default: False]')
    parser.add_argument('--DASH', nargs='?', type=bool, default=False,
                        help='enable DASH [default: False]')
    parser.add_argument('--PIVX', nargs='?', type=bool, default=False,
                        help='enable PIVX [default: False]')
    
    args = parser.parse_args()
    # running main function
    main(args)
