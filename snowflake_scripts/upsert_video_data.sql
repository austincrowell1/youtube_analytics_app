MERGE INTO FINAL_VIDEO_DATA AS target
USING STG_VIDEO_DATA AS source
ON target.MET_DATE = source.MET_DATE
AND target.VIDEO_ID = source.VIDEO_ID
WHEN MATCHED THEN
    UPDATE SET
        target.modify_date = CURRENT_TIMESTAMP(),
        target.MET_VIEWS = source.MET_VIEWS,
        target.LIKES = source.LIKES,
        target.DISLIKES = source.DISLIKES,
        target.COMMENT_CNT = source.COMMENT_CNT,
        target.MINS_WATCHED = source.MINS_WATCHED,
        target.SUBS_GAINED = source.SUBS_GAINED,
        target.SUBS_LOST = source.SUBS_LOST,
        target.REVENUE = source.REVENUE,
        target.AD_REVENUE = source.AD_REVENUE,
        target.AVG_VIEW_PCT = source.AVG_VIEW_PCT
 WHEN NOT MATCHED THEN
    INSERT(
        MET_DATE,
        VIDEO_ID,
        MET_VIEWS,
        LIKES,
        DISLIKES,
        COMMENT_CNT,
        MINS_WATCHED,
        SUBS_GAINED,
        SUBS_LOST,
        REVENUE,
        AD_REVENUE,
        AVG_VIEW_PCT
    )
    VALUES(
        source.MET_DATE,
        source.VIDEO_ID,
        source.MET_VIEWS,
        source.LIKES,
        source.DISLIKES,
        source.COMMENT_CNT,
        source.MINS_WATCHED,
        source.SUBS_GAINED,
        source.SUBS_LOST,
        source.REVENUE,
        source.AD_REVENUE,
        source.AVG_VIEW_PCT
    )
;