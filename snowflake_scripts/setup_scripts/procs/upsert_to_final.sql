CREATE OR REPLACE PROCEDURE UPSERT_TO_FINAL(final_table VARCHAR(255), merge_query VARCHAR)
RETURNS STRING
LANGUAGE SQL
AS
$$
DECLARE 
    results RESULTSET;
    ins_count INT DEFAULT 0;
    upd_count INT DEFAULT 0;

BEGIN
    results := (EXECUTE IMMEDIATE :merge_query);
    
    LET c1 CURSOR FOR results;
    OPEN c1;
    FETCH c1 into ins_count, upd_count;
    CLOSE c1;
    
    RETURN final_table || ' upserted - results: ' || 
        ins_count || ' rows inserted, ' || upd_count || ' rows updated';
END;
$$;