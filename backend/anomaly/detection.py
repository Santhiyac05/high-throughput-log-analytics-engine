# Here we detect anomalies from log data by comparing current errors and normal behavior using statistics

import dask.dataframe as dd

def detect_anomaly(log_df, z_threshold=3):

    # Convert timestamp column to datetime
    log_df["timestamp"] = dd.to_datetime(log_df["timestamp"])

    # Filter only ERROR logs
    error_logs = log_df[log_df["level"] == "ERROR"].copy()

    # Create time window (per minute)
    error_logs["minute"] = error_logs["timestamp"].dt.floor("min")

    # Count errors per minute
    error_counts = (
        error_logs.groupby("minute")
        .size()
        .to_frame("error_count")
    )

    # Calculate mean and standard deviation
    mean = error_counts["error_count"].mean().compute()
    std = error_counts["error_count"].std().compute()

    # Handle edge case (no variation)
    if std == 0:
        result = error_counts.compute()
        result["is_anomaly"] = True
        result["z_score"] = 0

        # Convert index → column
        result = result.reset_index()
        result = result.rename(columns={"minute": "timestamp"})

        return result

    # Calculate Z-score
    error_counts["z_score"] = (error_counts["error_count"] - mean) / std

    # Detect anomalies
    error_counts["is_anomaly"] = error_counts["z_score"].abs() > z_threshold

    # Filter only anomalies
    result = error_counts[error_counts["is_anomaly"]].compute()

    # Convert index → column (VERY IMPORTANT 🔥)
    result = result.reset_index()

    # Rename minute to timestamp
    result = result.rename(columns={"minute": "timestamp"})

    return result
#threshold value, error count based on minute and time stamp and absolute value
#in log level we have info,debug,errors and warning from log data in the part of levels
#level :
# 1. auth
# 2. errors
# 3. debug
# 4. warnings
#before filtering:
#10:01 ERROR
#10:01 INFO
#10:01 ERROR
#10:02 ERROR
#10:02 ERROR
#10:02 DEBUG
#After filtering:
#10:01 ERROR
#10:01 ERROR
#10:02 ERROR
#10:02 ERROR