import boto3
import requests
import json
from datetime import datetime
import sys

# Configuration
APP_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
REGION = "ap-south-1"
NAMESPACE = "Project2/AppHealth"


def check_health(url):
    """Check if the application is healthy"""
    try:
        response = requests.get(f"{url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(
                f"[{datetime.now()}] HEALTHY - Status: {data.get('status')} Version: {data.get('version')}"
            )
            return 1  # 1 = healthy
        else:
            print(f"[{datetime.now()}] UNHEALTHY - Status code: {response.status_code}")
            return 0  # 0 = unhealthy
    except requests.exceptions.ConnectionError:
        print(f"[{datetime.now()}] UNHEALTHY - Cannot connect to {url}")
        return 0
    except requests.exceptions.Timeout:
        print(f"[{datetime.now()}] UNHEALTHY - Request timed out")
        return 0


def send_metric_to_cloudwatch(value, instance_id="local"):
    """Send health check result to CloudWatch as a custom metric"""
    cloudwatch = boto3.client("cloudwatch", region_name=REGION)

    cloudwatch.put_metric_data(
        Namespace=NAMESPACE,
        MetricData=[
            {
                "MetricName": "AppHealthStatus",
                "Dimensions": [{"Name": "Environment", "Value": "dev"}],
                "Value": value,
                "Unit": "Count",
            }
        ],
    )
    status = "HEALTHY" if value == 1 else "UNHEALTHY"
    print(f"[{datetime.now()}] Metric sent to CloudWatch: {status}")


def main():
    print(f"[{datetime.now()}] Starting health check for {APP_URL}")
    print("-" * 50)

    # Run health check
    health_value = check_health(APP_URL)

    # Send result to CloudWatch
    send_metric_to_cloudwatch(health_value)

    print("-" * 50)
    print(f"[{datetime.now()}] Health check complete")

    # Exit with error code if unhealthy
    if health_value == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
