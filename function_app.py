import azure.functions as func
import logging
import os
import io
import json
import pandas as pd
from azure.storage.blob import BlobServiceClient

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="SalesKPI", methods=["GET"])
def SalesKPI(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Sales KPI function started.")

    try:
        # Get Azure Storage connection string
        connection_string = os.environ["AZURE_STORAGE_CONNECTION_STRING"]

        # Connect to Blob Storage
        blob_service_client = BlobServiceClient.from_connection_string(
            connection_string
        )

        # Blob details
        container_name = "sales-data"
        blob_name = "sales_aggregated.csv"

        # Download aggregated sales CSV
        blob_client = blob_service_client.get_blob_client(
            container=container_name,
            blob=blob_name
        )

        data = blob_client.download_blob().readall()

        # Read CSV
        df = pd.read_csv(io.BytesIO(data))

        # Calculate KPIs
        total_revenue = float(df["TotalSales"].sum())
        total_units = int(df["UnitsSold"].sum())

        region_sales = df.groupby("Region")["TotalSales"].sum()
        top_region = region_sales.idxmax()
        top_region_sales = float(region_sales.max())

        number_of_regions = int(df["Region"].nunique())

        result = {
            "status": "success",
            "total_revenue": round(total_revenue, 2),
            "total_units_sold": total_units,
            "top_region": top_region,
            "top_region_sales": round(top_region_sales, 2),
            "number_of_regions": number_of_regions
        }

        logging.info("Sales KPI calculation completed successfully.")

        return func.HttpResponse(
            json.dumps(result),
            mimetype="application/json",
            status_code=200
        )

    except Exception as e:
        logging.error("Error calculating sales KPIs: %s", str(e))

        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "message": str(e)
            }),
            mimetype="application/json",
            status_code=500
        )


@app.timer_trigger(
    schedule="0 0 0 * * *",
    arg_name="myTimer",
    run_on_startup=False,
    use_monitor=False
)
def ScheduledSalesKPI(myTimer: func.TimerRequest) -> None:

    logging.info("Scheduled Sales KPI function started.")

    try:
        connection_string = os.environ["AZURE_STORAGE_CONNECTION_STRING"]

        blob_service_client = BlobServiceClient.from_connection_string(
            connection_string
        )

        blob_client = blob_service_client.get_blob_client(
            container="sales-data",
            blob="sales_aggregated.csv"
        )

        data = blob_client.download_blob().readall()

        df = pd.read_csv(io.BytesIO(data))

        total_revenue = float(df["TotalSales"].sum())
        total_units = int(df["UnitsSold"].sum())

        region_sales = df.groupby("Region")["TotalSales"].sum()
        top_region = region_sales.idxmax()
        top_region_sales = float(region_sales.max())

        number_of_regions = int(df["Region"].nunique())

        logging.info("Scheduled KPI Results")
        logging.info("Total Revenue: %.2f", total_revenue)
        logging.info("Total Units Sold: %d", total_units)
        logging.info("Top Region: %s", top_region)
        logging.info("Top Region Sales: %.2f", top_region_sales)
        logging.info("Number of Regions: %d", number_of_regions)

        logging.info("Scheduled Sales KPI completed successfully.")

    except Exception as e:
        logging.error("Scheduled KPI error: %s", str(e))
