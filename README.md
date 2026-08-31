# Amazon Sales ETL - Azure Serverless Function

## Project Overview
Deploy an ETL output as a serverless analytics API using Azure Functions.

## Architecture
Amazon Sales Dataset
        ↓
ETL Processing
        ↓
Aggregated CSV
        ↓
Azure Blob Storage
        ↓
Azure Function
        ↓
KPI JSON API

## Azure Services
- Azure Blob Storage
- Azure Functions
- Application Insights

## KPIs
- Total Revenue
- Total Units Sold
- Top Region
- Top Region Sales
- Number of Regions

## API
GET /api/saleskpi

## Scheduled Trigger
ScheduledSalesKPI runs daily at 00:00 UTC.

## Result
The API successfully returns sales KPI results in JSON format.
