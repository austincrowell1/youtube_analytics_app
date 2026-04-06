MERGE INTO FINAL_META_VIDEO_DATA AS target
USING STG_META_VIDEO_DATA AS source
ON target.MET_DATE = source.MET_DATE
AND target.VIDEO_ID = source.VIDEO_ID
WHEN MATCHED THEN
    UPDATE SET
        target.modify_date = CURRENT_TIMESTAMP(),
        target.CTR = source.CTR,
        target.AVG_VIEW_PCT = source.AVG_VIEW_PCT
 WHEN NOT MATCHED THEN
    INSERT(
        MET_DATE,
        VIDEO_ID,
        CTR,
        AVG_VIEW_PCT
    )
    VALUES(
        source.MET_DATE,
        source.VIDEO_ID,
        source.CTR,
        source.AVG_VIEW_PCT
    )
;