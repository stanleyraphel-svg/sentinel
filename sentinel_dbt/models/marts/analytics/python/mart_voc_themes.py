# Day 11: mart_voc_themes.py, complaint components split by flagged vs other counsellors
def model(dbt, session):
    import pandas as pd

    from sentinel import m5_voc

    enr = dbt.ref("fct_enrolment").df()
    flagged = dbt.ref("mart_counsellor_risk").df().query("is_flagged")["counsellor_id"]
    n = dbt.ref("fct_nps").df().merge(enr[["enrolment_id", "counsellor_id"]], on="enrolment_id")
    det = n[(n["nps_score"] <= 6) & (n["verbatim"].str.len() > 0)].reset_index(drop=True)
    assign, top = m5_voc.topics(det["verbatim"])
    themes = pd.DataFrame({"component": assign,
                           "top_words": [", ".join(top[i]) for i in assign],
                           "is_flagged_counsellor": det["counsellor_id"].isin(flagged).to_numpy()})
    return (themes.groupby(["component", "top_words", "is_flagged_counsellor"]).size()
            .rename("comments").reset_index())
