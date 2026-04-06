SELECT DISTINCT
    a.title,
    a.publish_date,
    b.*
FROM final_videos a
JOIN final_video_data b
    ON a.video_id = b.video_id
;