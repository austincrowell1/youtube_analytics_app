CREATE OR REPLACE TABLE stg_videos(
    stg_videos_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    video_id VARCHAR(255) NOT NULL,
    title VARCHAR(255),
    publish_date DATETIME
);

CREATE OR REPLACE TABLE final_videos(
    final_videos_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    video_id VARCHAR(255) NOT NULL,
    title VARCHAR(255),
    publish_date DATETIME
);

CREATE OR REPLACE TABLE stg_acct_data(
    stg_acct_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    met_date DATETIME,
    met_views INT,
    likes INT,
    dislikes INT,
    comment_cnt INT,
    mins_watched INT,
    revenue DECIMAL(38,3),
    ad_revenue DECIMAL(38,3)
);

CREATE OR REPLACE TABLE final_acct_data(
    final_acct_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    met_date DATETIME,
    met_views INT,
    likes INT,
    dislikes INT,
    comment_cnt INT,
    mins_watched INT,
    revenue DECIMAL(38,3),
    ad_revenue DECIMAL(38,3)
);

CREATE OR REPLACE TABLE stg_device_data(
    stg_device_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    met_date DATETIME,
    device varchar(255),
    met_views INT,
    mins_watched INT
);

CREATE OR REPLACE TABLE final_device_data(
    final_device_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    met_date DATETIME,
    device varchar(255),
    met_views INT,
    mins_watched INT
);

CREATE OR REPLACE TABLE stg_ctry_data(
    stg_ctry_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    country VARCHAR(255),
    met_views INT,
    mins_watched INT,
    subs_gained INT,
    subs_lost INT,
    likes INT
);

CREATE OR REPLACE TABLE final_ctry_data(
    final_ctry_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    country VARCHAR(255),
    met_views INT,
    mins_watched INT,
    subs_gained INT,
    subs_lost INT,
    likes INT
);

CREATE OR REPLACE TABLE stg_video_data(
    stg_video_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    met_date DATETIME,
    video_id VARCHAR(255),
    met_views INT,
    likes INT,
    dislikes INT,
    comment_cnt INT,
    mins_watched INT,
    subs_gained INT,
    subs_lost INT,
    revenue DECIMAL(38,3),
    ad_revenue DECIMAL(38,3),
    avg_view_pct DECIMAL(38,2)
);

CREATE OR REPLACE TABLE final_video_data(
    final_video_id INT IDENTITY(1,1) PRIMARY KEY,
    insert_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    modify_date DATETIME DEFAULT CURRENT_TIMESTAMP(),
    met_date DATETIME,
    video_id VARCHAR(255),
    met_views INT,
    likes INT,
    dislikes INT,
    comment_cnt INT,
    mins_watched INT,
    subs_gained INT,
    subs_lost INT,
    revenue DECIMAL(38,3),
    ad_revenue DECIMAL(38,3),
    avg_view_pct DECIMAL(38,2)
);