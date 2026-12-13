# mart_recon_exceptions.py: one row per exception, ready for an owner and a drill-through
def model(dbt, session):
    import pandas as pd

    from sentinel import m1_leakage

    ex = m1_leakage.exceptions(dbt.ref("fct_enrolment").df(), dbt.ref("fct_payment").df(),
                               dbt.ref("fct_refund").df())
    parts = [
        ex["unapproved_discount"].assign(exception_type="unapproved_discount", record_id=lambda d: d["enrolment_id"],
                                          amount_inr=lambda d: d["unapproved_discount_inr"],
                                          event_ts=lambda d: d["enrol_ts"]),
        ex["duplicate_capture"].assign(exception_type="duplicate_capture", record_id=lambda d: d["payment_id"],
                                        event_ts=lambda d: d["paid_ts"]),
        ex["orphan_payment"].assign(exception_type="orphan_payment", record_id=lambda d: d["payment_id"],
                                     event_ts=lambda d: d["paid_ts"]),
        ex["duplicate_refund"].assign(exception_type="duplicate_refund", record_id=lambda d: d["refund_id"],
                                       event_ts=lambda d: pd.to_datetime(d["refund_date"])),
        ex["late_disbursement"].assign(exception_type="late_disbursement", record_id=lambda d: d["payment_id"],
                                        event_ts=lambda d: d["paid_ts"]),
    ]
    cols = ["exception_type", "record_id", "enrolment_id", "amount_inr", "event_ts"]
    return pd.concat([p[cols] for p in parts], ignore_index=True)
