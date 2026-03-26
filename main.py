from backend.config.dask_config import create_dask_client
from backend.pipeline.processing import process_pipeline
from backend.anomaly.detection import detect_anomaly
from backend.config.email_config import send_anomaly_email
import time

ADMIN_EMAIL = "sandhiyac35@gmail.com"


def main():
    client = create_dask_client()
    print(client)
    print(f"Dashboard link: {client.dashboard_link}")
    print("\n" + "=" * 50)

    start = time.time()
    log_df = process_pipeline(
        r"C:\Users\acer\Downloads\log Analytics Monitoring Engine\high-throughput-log-analytics-engine\backend\sample_data\log_data.log"
    )
    print("Columns in log_df:", log_df.columns)
    total_logs = log_df.count().compute()
    end = time.time()

    print("Total logs parsed:", total_logs)
    print("Time taken:", round(end - start, 2), "seconds")

    print("\n Running anomaly detection...")

    
    anomalies_df = detect_anomaly(log_df)
    try:
        anomalies = anomalies_df.compute()
    except:
        anomalies = anomalies_df
    print("Anomaly columns:", anomalies.columns)   

    # Check anomalies
    if anomalies.empty:
        print("No anomalies detected")
    else:
        print(f"🚨 {len(anomalies)} anomalies detected!")

        for _, row in anomalies.iterrows():
            anomaly_data = {
                "timestamp": row["timestamp"],
                "error_count": row["error_count"],   # ✅ fixed name
                "z_score": row["z_score"]
            }

            # Send email alert
            send_anomaly_email(
                to_email=ADMIN_EMAIL,
                anomaly=anomaly_data
            )

            print(
                f"📧 Alert sent | Time: {row['timestamp']} | "
                f"Errors: {row['error_count']}"
            )

   
    input("\nPress Enter to exit...")



if __name__ == "__main__":
    main()
