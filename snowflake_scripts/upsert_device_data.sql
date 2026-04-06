MERGE INTO FINAL_DEVICE_DATA AS target
USING STG_DEVICE_DATA AS source
ON target.MET_DATE = source.MET_DATE
and target.DEVICE = source.DEVICE
WHEN MATCHED THEN
    UPDATE SET
        target.MODIFY_DATE = CURRENT_TIMESTAMP(),
        target.MET_VIEWS = source.MET_VIEWS,
        target.MINS_WATCHED = source.MINS_WATCHED
 WHEN NOT MATCHED THEN
    INSERT(
        MET_DATE,
        DEVICE,
        MET_VIEWS,
        MINS_WATCHED
    )
    VALUES(
        source.MET_DATE,
        source.DEVICE,
        source.MET_VIEWS,
        source.MINS_WATCHED
    )
;