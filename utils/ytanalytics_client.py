from datetime import datetime, timedelta
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import json
import os.path
import pandas as pd
import sys



class ytanalytics_client:
    def __init__(self, logger):
        self.logger = logger
        self.yta_serv = None
        self.ytd_serv = None

    def authenticate(self, token, creds, scopes):
        auth = None
    
        # create token using creds if it doesn't exist (first run) or is invalid b/c expired
        # otherwise just authenticate with token
        if os.path.exists(token):
            auth = Credentials.from_authorized_user_file(token, scopes)

        if not auth or not auth.valid:
            if auth and auth.expired and auth.refresh_token:
                auth.refresh(Request())
                print("refreshed yt api auth token")
                self.logger.info("refreshed yt api auth token")
            else:
                flow = InstalledAppFlow.from_client_secrets_file(creds, scopes)
                auth = flow.run_local_server(port=0)
                print("created new yt api auth token")
                self.logger.info("created new yt api auth token")

            # Save the credentials for the next run so you don't have to log in manually again
            with open(token, "w") as token_file:
                token_file.write(auth.to_json())

        print("yt api authentication complete")
        self.logger.info("yt api authentication complete")

        return auth

    def build_services(self, service_name, version, creds):
        # Build a specific service object
        service = build(service_name, version, credentials=creds)

        print(f"built yt api service: {service_name}, {version}")
        self.logger.info(f"built yt api service: {service_name}, {version}")

        return service
    
    def get_video_list(self, start_date, end_date):
        # get the playlist id for all uploads
        ch_response = self.ytd_serv.channels().list(mine=True, part='contentDetails').execute()
        uploads_playlist_id = ch_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']

        video_list = []
        next_page_token = None

        while True:
            response = self.ytd_serv.playlistItems().list(
                playlistId=uploads_playlist_id,
                part='snippet',
                maxResults=50,
                pageToken=next_page_token
            ).execute()

            for item in response["items"]:
                snip = item["snippet"]
                publish_string = snip["publishedAt"]
                publish_date = datetime.fromisoformat(publish_string).replace(tzinfo=None)
                
                # breakpoint()
                if start_date <= publish_date <= end_date:
                    video_info = {
                        "video_id":snip["resourceId"]["videoId"],
                        "title":snip["title"],
                        # cast publish_date as string so pandas and snowflake datatypes play nice
                        "publish_date":datetime.strftime(publish_date,"%Y-%m-%d  %H:%M:%S")
                    }
                    video_list.append(video_info)
            
            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break

        video_df = pd.DataFrame(video_list)
        # youtube data api can return duplicates that need to be removed
        video_df = video_df.drop_duplicates(subset=["video_id"], keep="first")

        return video_df
    
    def run_account_query(self, ids, start_date, end_date, metrics, dimensions):
        final_data = []
        cols = []
        start_index = 1
        while True:
            # pull account level data
            # 10000 per call b/c api limits
            response = self.yta_serv.reports().query(
                ids = ids,
                startDate = start_date,
                endDate = end_date,
                metrics = metrics,
                dimensions = dimensions,
                maxResults = 10000,
                startIndex = start_index
            ).execute()

            if not cols:
                cols = [x["name"] for x in response.get("columnHeaders",[])]
            
            rows = response.get("rows",[])
            if not rows:
                break

            final_data.extend(rows)

            if len(rows) < 10000:
                break

            start_index += 10000
        
        final_df = pd.DataFrame(final_data, columns=cols)
        return final_df

    def chunk_ids(self, id_list, n = 30):
        for x in range(0, len(id_list), n):
            print(f"current id chunk: {x} to {x+n}")
            yield id_list[x:x+n]

    def run_video_query(self, video_ids, ids, start_date, end_date, metrics, dimensions):
        final_data = []
        cols = []

        # batching by 150 videos b/c api limits
        for batch in self.chunk_ids(video_ids):
            batch_ids = f"video=={",".join(batch)}"
            start_index = 1
            
            while True:
                # pull account level data
                response = self.yta_serv.reports().query(
                    ids = ids,
                    startDate = start_date,
                    endDate = end_date,
                    metrics = metrics,
                    dimensions = dimensions,
                    filters=batch_ids,
                    maxResults = 10000,
                    startIndex = start_index
                ).execute()

                if not cols:
                    cols = [x["name"] for x in response.get("columnHeaders",[])]

                rows = response.get("rows",[])
                if not rows:
                    break

                final_data.extend(rows)

                if len(rows) < 10000:
                    break

                start_index += 10000

        final_df = pd.DataFrame(final_data, columns=cols)
        return final_df