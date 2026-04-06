MERGE INTO FINAL_VIDEOS AS target
USING STG_VIDEOS AS source
ON target.video_id = source.video_id
WHEN MATCHED THEN
    UPDATE SET
        target.modify_date = CURRENT_TIMESTAMP(),
        target.title = source.title,
        target.publish_date = source.publish_date
 WHEN NOT MATCHED THEN
    INSERT(
        video_id,
        title,
        publish_date
    )
    VALUES(
        source.video_id,
        source.title,
        source.publish_date
    )
;