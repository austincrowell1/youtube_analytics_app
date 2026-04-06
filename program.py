from datetime import date, datetime, timedelta
from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import os.path
import json
import logging
import pandas as pd
import sys

from utils import snowflake_client, ytanalytics_client, gsheets_client

# globals
curr_date = date.today()
curr_dttm = datetime.now()
fn_run_datetime = curr_dttm.strftime("%Y-%m-%d-%H-%M-%S")
run_date = curr_dttm.strftime("%Y-%m-%d")

def main(kwargs):
    """
    what to do:
        add setup functionality
    """
    # setup config vars
    setup = kwargs["setup"]
    update_videos = kwargs["update_videos"]
    update_metrics = kwargs["update_metrics"]
    update_gsheets = kwargs["update_gsheets"]
    metrics_delta = kwargs["metrics_delta"]
    conn_params = kwargs["conn_params"]
    yt_scope = kwargs["yt_scope"]
    yt_token = kwargs["yt_token"]
    google_creds = kwargs["google_creds"]
    gsheets_creds = kwargs["gsheets_creds"]
    services = kwargs["services"]
    yta_params = services["ytanalytics"]
    ytd_params = services["ytdata"]
    upsert_proc = kwargs["upsert_proc"]
    upd_vid_params = kwargs["update_videos_params"]
    vid_final_table = upd_vid_params["final_table"]
    api_queries = kwargs["api_queries"]
    gsheets_scope = kwargs["gsheets_scope"]


    # set up snowflake connection
    sc = snowflake_client(logger, conn_params)

    if setup:
        setup_dir = kwargs["setup_dir"]
        setup_scripts = kwargs["setup_scripts"]
        setup_order = ["tables","procedures"]

        for script_type in setup_order:
            print(f"setup: {script_type}")
            logger.info(f"setup: {script_type}")
            scripts_dir = os.path.join(setup_dir,setup_scripts[script_type])
            script_files = [x for x in os.scandir(scripts_dir) if x.is_file() and x.name.endswith(".sql")]
            
            if len(script_files) <= 0:
                print(f"    no {script_type} scripts to run")
                logger.info(f"    no {script_type} scripts to run")
            else:
                for script_file in script_files:
                    with open(script_file, 'r') as file:
                        script = file.read()
                    sc.run_script(script)
                    print(f"    {script_file} complete")
        
        print("setup complete, set setup to false and run the app again")
        logger.info("setup complete, set setup to false and run the app again")

        return

    # set up yt analytics client
    yc = ytanalytics_client(logger)
    yt_creds = yc.authenticate(yt_token, google_creds, yt_scope)

    # create services and set them for internal use in yta class
    yc.ytd_serv = yc.build_services(ytd_params["name"], ytd_params["version"], yt_creds)
    yc.yta_serv = yc.build_services(yta_params["name"], yta_params["version"], yt_creds)

    s_start_date = kwargs["start_date"]
    start_date = datetime.strptime(s_start_date,"%Y-%m-%d")
    s_end_date = kwargs["end_date"]
    if s_end_date == "NOW":
        s_end_date = datetime.strftime(curr_dttm, "%Y-%m-%d")
        end_date = curr_dttm
    else:
        end_date = datetime.strptime(s_end_date,"%Y-%m-%d")
    
    if update_videos:
        print("pulling video data from ytd api")
        logger.info("pulling video data from ytd api")
        
        # get dataframe containing videos within start and end dates
        upd_vid_df = yc.get_video_list(start_date, end_date)

        # load df to snowflake
        success, num_chunks, num_rows, _ = sc.load_data_snowflake(
            df = upd_vid_df,
            dest_table = upd_vid_params["stage_table"],
            overwrite = True
        )
        print("    pushed video data to snowflake")
        logger.info("    pushed video data to snowflake")

        # call proc to upsert to final table
        upd_vid_query = sc.read_query_from_file(upd_vid_params["upsert_query"])
        upd_vid_results = sc.run_query_get_results(f"CALL {upsert_proc}('{vid_final_table}','{upd_vid_query}')")
        print(f"    {upd_vid_results}")
        logger.info(f"    {upd_vid_results}")

    if update_metrics:

        if metrics_delta:
            print("pulling delta from yta api")
            logger.info("pulling delta from yta api")
            start_date = curr_dttm - timedelta(days=7)
            s_start_date = datetime.strftime(start_date, "%Y-%m-%d")
            end_date = curr_dttm
            s_end_date = datetime.strftime(end_date, "%Y-%m-%d")

        # check if any video level queries
        vid_level_queries = [x for x in api_queries.values() if x["level"] == "video"]
        # only pull video list from snowflake if there are
        if vid_level_queries:
            vid_query = f"SELECT * FROM {vid_final_table}"
            vid_final_df = sc.run_query_get_dataframe(vid_query)
            video_list = vid_final_df["VIDEO_ID"].tolist()
            print(f"pulled data from: {vid_final_table}")
            logger.info(f"pulled data from: {vid_final_table}")
            
        # only pull active queries
        api_queries_dict = {x:y for x,y in api_queries.items() if y["run"]}
        print(f"pulling yta api data")
        logger.info(f"pulling yta api data")
        for q_name, q_params in api_queries_dict.items():
            print(f"    pulling data for: {q_name}")
            logger.info(f"  pulling data for: {q_name}")
            
            level = q_params["level"]
            query_ids = q_params["ids"]
            query_metrics = q_params["metrics"]
            query_dims = q_params["dimensions"]
            query_stg_table = q_params["stg_table"]
            query_final_table = q_params["final_table"]
            query_path = q_params["query_path"]
            query_col_map = q_params["col_map"]

            if level == "account":
                query_df = yc.run_account_query(
                    ids = query_ids,
                    start_date = s_start_date,
                    end_date = s_end_date,
                    metrics = query_metrics,
                    dimensions = query_dims
                )
            elif level == "video":
                query_df = yc.run_video_query(
                    video_ids = video_list,
                    ids = query_ids,
                    start_date = s_start_date,
                    end_date = s_end_date,
                    metrics = query_metrics,
                    dimensions = query_dims
                )
            else:
                # raise error if unexpected level
                error_msg = f"unexpected query level: {level}"
                print(error_msg)
                raise ValueError(error_msg)
            
            # rename df fields to match snowflake stg_table
            query_df.rename(
                columns=query_col_map,
                inplace=True
            )

            # load df to snowflake
            print(f"    pushing data to snowflake: {query_stg_table}")
            logger.info(f"    pushing data to snowflake: {query_stg_table}")
            success, num_chunks, num_rows, _ = sc.load_data_snowflake(
                df = query_df,
                dest_table = query_stg_table,
                overwrite = True
            )
            
            # call proc to upsert to final table
            print(f"    pushing data to: {query_final_table}")
            logger.info(f"    pushing data to: {query_final_table}")
            query = sc.read_query_from_file(query_path)
            results = sc.run_query_get_results(
                f"CALL {upsert_proc}('{query_final_table}','{query}')"
            )
            print(f"    {results}")
            logger.info(f"    {results}")
        
    if update_gsheets:
        print(f"refreshing google sheets")
        logger.info(f"refreshing google sheets")
        gc = gsheets_client(gsheets_creds, gsheets_scope)
        
        gsheets_dict = {x:y for x,y in api_queries.items() if y["sheets_name"] and y["run"]}
        for s_name, s_params in gsheets_dict.items():

            s_query = sc.read_query_from_file(s_params["sheets_script"])
            s_sheet = s_params["sheets_name"]

            s_results = sc.run_query_get_dataframe(s_query)
            gc.refresh_data(s_results, s_sheet)

            print(f"    refreshed google sheet for: {s_name}")
            logger.info(f"    refreshed google sheet for: {s_name}")

    sc.close_conn()


def handle_errors(e_type, e_value, e_traceback):
    if issubclass(e_type, KeyboardInterrupt):
        sys.__excepthook__(e_type, e_value, e_traceback)
        logger.info("app manually killed")
        print("app manually killed")

    logging.info("ERROR: ",exc_info=(e_type, e_value, e_traceback))
    print(f"ERROR: {e_type}, {e_value}, {e_traceback}")


if __name__ == "__main__":
    # create logs dir if not exists
    log_dir = "logs/"
    if not os.path.exists(log_dir):
        os.mkdir(log_dir)
        print(f"folder created: {log_dir}")

    # create logger
    log_fn = os.path.join(log_dir,f"yt_analytics_app_{fn_run_datetime}")
    logging.basicConfig(
        filename = log_fn,
        level = logging.INFO,
        format = "%(asctime)s - %(message)s",
        datefmt = "%Y-%m-%d %H:%M:%S"
    )
    logger = logging.getLogger()

    # set up error handling
    sys.excepthook = handle_errors
    
    print("---- APP START ----")
    logger.info("---- APP START ----")

    # load config
    config_path = "config/config.json"
    with open(config_path) as x:
        config = json.load(x)
    print(f"loaded config file: {config_path}")
    logger.info(f"loaded config file: {config_path}")

    # load env variables
    load_dotenv()

    # configure snowflake connection
    conn_params = {
        "user":os.getenv("SNOWFLAKE_USER"),
        "account":os.getenv("SNOWFLAKE_ACCOUNT"),
        "private_key_file":os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH"),
        "private_key_file_pwd":os.getenv("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE"),
        "warehouse":os.getenv("SNOWFLAKE_WAREHOUSE"),
        "database":os.getenv("SNOWFLAKE_DATABASE"),
        "schema":os.getenv("SNOWFLAKE_SCHEMA"),
        "role":os.getenv("SNOWFLAKE_ROLE")
    }
    # add snowflake connection to config
    config["conn_params"] = conn_params

    main(config)
    
    print("---- APP END ----")
    logger.info("---- APP END ----")

