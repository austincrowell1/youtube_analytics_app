MERGE INTO FINAL_ACCT_DATA AS target
USING STG_ACCT_DATA AS source
ON target.MET_DATE = source.MET_DATE
WHEN MATCHED THEN
    UPDATE SET
        target.modify_date = CURRENT_TIMESTAMP(),
        target.MET_VIEWS = source.MET_VIEWS,
        target.LIKES = source.LIKES,
        target.DISLIKES = source.DISLIKES,
        target.COMMENT_CNT = source.COMMENT_CNT,
        target.MINS_WATCHED = source.MINS_WATCHED,
        target.REVENUE = source.REVENUE,
        target.AD_REVENUE = source.AD_REVENUE
 WHEN NOT MATCHED THEN
    INSERT(
        MET_DATE,
        MET_VIEWS,
        LIKES,
        DISLIKES,
        COMMENT_CNT,
        MINS_WATCHED,
        REVENUE,
        AD_REVENUE
    )
    VALUES(
        source.MET_DATE,
        source.MET_VIEWS,
        source.LIKES,
        source.DISLIKES,
        source.COMMENT_CNT,
        source.MINS_WATCHED,
        source.REVENUE,
        source.AD_REVENUE
    )
;