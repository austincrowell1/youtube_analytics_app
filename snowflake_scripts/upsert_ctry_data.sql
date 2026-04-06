MERGE INTO FINAL_CTRY_DATA AS target
USING STG_CTRY_DATA AS source
ON target.COUNTRY = source.COUNTRY
WHEN MATCHED THEN
    UPDATE SET
        target.MODIFY_DATE = CURRENT_TIMESTAMP(),
        target.MET_VIEWS = source.MET_VIEWS,
        target.MINS_WATCHED = source.MINS_WATCHED,
        target.SUBS_GAINED = source.SUBS_GAINED,
        target.SUBS_LOST = source.SUBS_LOST,
        target.LIKES = source.LIKES
 WHEN NOT MATCHED THEN
    INSERT(
        COUNTRY,
        MET_VIEWS,
        MINS_WATCHED,
        SUBS_GAINED,
        SUBS_LOST,
        LIKES
    )
    VALUES(
        source.COUNTRY,
        source.MET_VIEWS,
        source.MINS_WATCHED,
        source.SUBS_GAINED,
        source.SUBS_LOST,
        source.LIKES
    )
;