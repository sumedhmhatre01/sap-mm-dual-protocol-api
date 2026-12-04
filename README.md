# SAP MM Dual Protocol API

A Python-based SAP Materials Management (MM) simulation API that exposes
business operations through **REST over HTTPS** and an **OData V2-style
service**. It is designed for learning, API testing with Postman, and
SAP Cloud Integration (SAP CPI) integration experiments.

> **Important protocol note:** The OData interface implements the
> project's agreed OData V2-style endpoints and `{ "d": ... }` response
> wrappers. It is not a complete implementation of every OData V2
> protocol feature. Standard query options such as `$filter`, `$select`,
> `$top`, and `$skip`, full `__metadata` support, and standard
> `/Date(milliseconds)/` serialization are not implemented.

## Features

-   Material and vendor master-data management
-   Purchase requisition creation and approval/rejection
-   Purchase order creation against approved purchase requisitions
-   Goods receipt processing, including partial receipts
-   Inventory visibility and updates
-   Goods issue processing
-   Stock transfers between plants/storage locations
-   REST API and OData V2-style access to shared business services and
    JSON-file data
-   API-key authentication using the `X-API-Key` header
-   Pydantic request validation
-   Application logging and centralized exception handling
-   Interactive Swagger documentation

## Technology stack

-   Python
-   FastAPI and Uvicorn
-   Pydantic
-   JSON files for data storage
-   Pytest
-   Postman
-   `python-dotenv`

**Storage design:** Business data is stored in JSON files under `data/`.
This project does not require PostgreSQL, MySQL, MongoDB, or another
database.

## Project structure

``` text
sap-mm-dual-protocol-api/
├── app/
│   ├── api/
│   │   ├── rest/
│   │   └── odata/
│   ├── middleware/
│   ├── repositories/
│   ├── schemas/
│   ├── security/
│   ├── services/
│   ├── storage/
│   ├── utils/
│   ├── config.py
│   └── main.py
├── data/
│   ├── materials.json
│   ├── vendors.json
│   ├── plants.json
│   ├── storage_locations.json
│   ├── purchase_requisitions.json
│   ├── purchase_orders.json
│   ├── goods_receipts.json
│   ├── inventory.json
│   ├── goods_movements.json
│   ├── stock_transfers.json
│   └── counters.json
├── logs/
├── tests/
├── postman/
├── .env.example
├── .gitignore
└── requirements.txt
```

The exact files present may evolve as the project develops.

## Prerequisites

-   Python 3.12 recommended (the project has been developed and tested
    with Python 3.12.1).
-   pip
-   Postman (optional, for manual API testing)

## Installation and setup

### 1. Clone the repository

``` bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd sap-mm-dual-protocol-api
```

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Windows Command Prompt:

``` bat
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

``` bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and set a private API key. Example:

``` env
APP_NAME=SAP MM Dual Protocol API
APP_VERSION=1.0.0
APP_ENV=development
DEBUG=False
API_KEY=replace_with_a_long_random_secret
LOG_LEVEL=INFO
```

Do not commit `.env` or publish your real API key. Keep `.env.example`
limited to placeholder values.

### 5. Start the API

``` bash
uvicorn app.main:app --reload
```

Default local base URL:

``` text
http://127.0.0.1:8000
```

## API documentation

Once the server is running:

-   Swagger UI: `http://127.0.0.1:8000/docs`
-   OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
-   Root health endpoint: `http://127.0.0.1:8000/`
-   Health endpoint: `http://127.0.0.1:8000/health`

Swagger UI is enabled. Use the **Authorize** control to provide the API
key when prompted.

## Authentication

All REST and OData API routes, including OData metadata/service routes,
are protected by API-key authentication.

For Postman, add this header to each protected request:

  Header        Value
  ------------- ------------------------
  `X-API-Key`   Your value from `.env`

Example cURL:

``` bash
curl -H "X-API-Key: YOUR_API_KEY" \
  http://127.0.0.1:8000/api/v1/materials
```

Expected authentication behavior:

-   Missing or incorrect key: `401 Unauthorized`
-   API key not configured on the server: `500` configuration error

Never place a real API key in a README, source control, screenshots, or
shared Postman collection.

## REST API endpoints

REST base path:

``` text
/api/v1
```

All endpoints below require `X-API-Key`.

  ---------------------------------------------------------------------------------------------------
  Resource                Endpoint                                            Methods / operations
  ----------------------- --------------------------------------------------- -----------------------
  Materials               `/api/v1/materials`                                 `GET`, `POST`

  Material by ID          `/api/v1/materials/{material_id}`                   `GET`, `PUT`, `DELETE`

  Vendors                 `/api/v1/vendors`                                   `GET`, `POST`

  Vendor by ID            `/api/v1/vendors/{vendor_id}`                       `GET`, `PUT`, `DELETE`

  Purchase requisitions   `/api/v1/purchase-requisitions`                     `GET`, `POST`

  Purchase requisition by `/api/v1/purchase-requisitions/{pr_id}`             `GET`, `PUT`
  ID                                                                          

  Purchase orders         `/api/v1/purchase-orders`                           `GET`, `POST`

  Purchase order by ID    `/api/v1/purchase-orders/{po_id}`                   `GET`, `PUT`, `DELETE`

  Goods receipts          `/api/v1/goods-receipts`                            `GET`, `POST`

  Goods receipt by ID     `/api/v1/goods-receipts/{gr_id}`                    `GET`

  Inventory               `/api/v1/inventory`                                 `GET`

  Inventory by material   `/api/v1/inventory?material_code={material_code}`   `GET`

  Goods movements         `/api/v1/goods-movements`                           `GET`, `POST`

  Goods movement by ID    `/api/v1/goods-movements/{movement_id}`             `GET`

  Stock transfers         `/api/v1/stock-transfers`                           `GET`, `POST`

  Stock transfer by ID    `/api/v1/stock-transfers/{transfer_id}`             `GET`
  ---------------------------------------------------------------------------------------------------

The purchase-requisition service also supports approval and rejection
transitions. Check the live Swagger documentation for the exact action
route and request shape exposed by the current code.

Inventory is read-only through the API; inventory quantities are changed
by goods receipts, goods issues, and stock transfers.

## OData V2-style endpoints

OData base path:

``` text
/odata/v2
```

Metadata:

``` http
GET /odata/v2/$metadata
```

Service root:

``` http
GET /odata/v2/
```

Entity sets:

  ----------------------------------------------------------------------------------
  Entity set              Endpoint                           Supported operations
  ----------------------- ---------------------------------- -----------------------
  Materials               `/odata/v2/Materials`              `GET`, `POST`, `PUT`,
                                                             `DELETE`

  Vendors                 `/odata/v2/Vendors`                `GET`, `POST`, `PUT`,
                                                             `DELETE`

  Purchase requisitions   `/odata/v2/PurchaseRequisitions`   `GET`, `POST`, `PUT`,
                                                             `DELETE`

  Purchase orders         `/odata/v2/PurchaseOrders`         `GET`, `POST`, `PUT`,
                                                             `DELETE`

  Goods receipts          `/odata/v2/GoodsReceipts`          `GET`, `POST`

  Inventory               `/odata/v2/Inventory`              `GET`

  Goods movements         `/odata/v2/GoodsMovements`         `GET`, `POST`

  Stock transfers         `/odata/v2/StockTransfers`         `GET`, `POST`
  ----------------------------------------------------------------------------------

The entity routes support individual-record access using the key syntax
implemented by the service. Consult Swagger/OpenAPI and the route
implementation for the exact key syntax and query parameters. Inventory
also supports lookup using `material_code`.

The OData responses use the project's OData-style `d` wrapper. The
service supports the operations listed above, not the entire OData V2
specification.

## Postman setup

1.  Create a request and select the HTTP method.
2.  Enter the local URL, for example
    `http://127.0.0.1:8000/api/v1/materials`.
3.  Add `X-API-Key` under **Headers**.
4.  For requests with a body, select **Body → raw → JSON**.
5.  Set `Content-Type: application/json`.
6.  Send the request and inspect the status code and response body.

The examples below are representative request bodies for the
corresponding create operations. Use the live Swagger schemas if your
current code has additional required fields or field constraints.

## Sample Postman requests

The following examples use a simple purchasing scenario. Create master
data first, then create and approve a requisition, create a purchase
order, receive the goods, and finally perform inventory movements.

### 1. Create a material

``` http
POST http://127.0.0.1:8000/api/v1/materials
```

``` json
{
  "material_code": "MAT-STEEL-001",
  "material_name": "Industrial Steel",
  "material_type": "RAW",
  "base_unit": "KG",
  "description": "Steel material for production"
}
```

### 2. Create a vendor

``` http
POST http://127.0.0.1:8000/api/v1/vendors
```

``` json
{
  "vendor_code": "VEN-IND-001",
  "vendor_name": "Global Industrial Suppliers",
  "email": "sales@example.com",
  "phone": "9876543210",
  "address": "Pune, Maharashtra",
  "country": "India"
}
```

Use an email address that is appropriate for your test data; the example
domain is reserved for documentation.

### 3. Create a purchase requisition

``` http
POST http://127.0.0.1:8000/api/v1/purchase-requisitions
```

``` json
{
  "plant_code": "PLANT-1000",
  "requested_by": "API Test User",
  "requisition_date": "2026-12-04",
  "description": "Requirement for production material",
  "items": [
    {
      "material_code": "MAT-STEEL-001",
      "quantity": 100,
      "unit": "KG",
      "description": "Industrial steel requirement"
    }
  ]
}
```

The plant and material must already exist and be active. The item field
names should be checked against the current Swagger schema if your local
schema differs.

### 4. Approve the purchase requisition

The requisition must be approved before it can be used to create a
purchase order. The service supports approval and rejection, but use the
exact action URL and payload shown in your running Swagger
documentation.

### 5. Create a purchase order

``` http
POST http://127.0.0.1:8000/api/v1/purchase-orders
```

``` json
{
  "purchase_requisition_id": "PR-000001",
  "vendor_id": "VEN-000001",
  "order_date": "2026-12-04",
  "delivery_date": "2027-01-20",
  "currency": "INR",
  "items": [
    {
      "material_code": "MAT-STEEL-001",
      "quantity": 100,
      "unit": "KG",
      "unit_price": 250
    }
  ]
}
```

Use the actual IDs returned by your own create requests. The example IDs
are illustrative; generated IDs depend on the current JSON counters. The
PR must be approved, the vendor and material must be active, and the PO
quantity must not exceed the remaining requisition quantity.

### 6. Create a goods receipt

``` http
POST http://127.0.0.1:8000/api/v1/goods-receipts
```

``` json
{
  "purchase_order_id": "PO-000001",
  "received_by": "Warehouse User",
  "posting_date": "2026-12-04",
  "delivery_note": "DN-10001",
  "description": "First partial goods receipt",
  "items": [
    {
      "material_code": "MAT-STEEL-001",
      "quantity": 40,
      "storage_location_code": "RM01",
      "item_text": "First receipt of steel"
    }
  ]
}
```

A partial receipt updates the received and remaining quantities on the
purchase order and increases inventory. A later receipt can be posted
for the remaining quantity, subject to the PO's remaining open quantity.

### 7. Read inventory

``` http
GET http://127.0.0.1:8000/api/v1/inventory
```

Filter by material:

``` http
GET http://127.0.0.1:8000/api/v1/inventory?material_code=MAT-STEEL-001
```

### 8. Post a goods issue

The implemented goods-movement service supports `GOODS_ISSUE`.

``` http
POST http://127.0.0.1:8000/api/v1/goods-movements
```

``` json
{
  "movement_type": "GOODS_ISSUE",
  "movement_date": "2026-12-04",
  "reference_document": "PROD-ISSUE-001",
  "performed_by": "Production User",
  "description": "Steel issued to production",
  "material_code": "MAT-STEEL-001",
  "plant_code": "PLANT-1000",
  "storage_location_code": "RM01",
  "quantity": 10,
  "unit": "KG"
}
```

The material, plant, storage location, and unit must be valid, and
sufficient stock must be available.

### 9. Transfer stock

``` http
POST http://127.0.0.1:8000/api/v1/stock-transfers
```

``` json
{
  "transfer_date": "2026-12-04",
  "material_code": "MAT-STEEL-001",
  "source_plant_code": "PLANT-1000",
  "source_storage_location_code": "RM01",
  "destination_plant_code": "PLANT-1000",
  "destination_storage_location_code": "FG01",
  "quantity": 20,
  "unit": "KG",
  "transferred_by": "Warehouse User",
  "reference_document": "ST-REF-001",
  "description": "Transfer steel between storage locations"
}
```

Both storage locations must exist and belong to their specified plants.
The source inventory must contain enough stock.

## Business workflow

``` text
Create Material and Vendor
          |
          v
Create Purchase Requisition
          |
          v
Approve Purchase Requisition
          |
          v
Create Purchase Order
          |
          v
Post Goods Receipt (one or more partial receipts)
          |
          v
Inventory is increased
          |
          +--------------------+
          |                    |
          v                    v
     Goods Issue          Stock Transfer
          |                    |
          v                    v
  Source stock reduced   Source reduced and
                         destination increased
```

## Response and error handling

The application uses HTTP status codes and consistent error responses.

  Status                        Meaning
  ----------------------------- -----------------------------------
  `200 OK`                      Request completed successfully
  `201 Created`                 Resource created successfully
  `401 Unauthorized`            API key missing or invalid
  `404 Not Found`               Requested resource does not exist
  `422 Unprocessable Entity`    Request validation failed
  `500 Internal Server Error`   Unexpected server-side error

Validation error responses include a general detail message and an
`errors` array. Unexpected server errors return a generic message to the
client; detailed exception information is written to the application
log.

## Logging

The logger creates the `logs/` directory automatically when the logger
module is imported.

``` text
logs/
└── app.log
```

-   Logs are written to the console and to `logs/app.log`.
-   Log level is controlled by `LOG_LEVEL`.
-   Log rotation is configured at 5 MB, with up to three backup files.
-   Do not log or share API keys or other secrets.

## Running tests

Activate the virtual environment and run:

``` bash
python -m pytest tests -v
```

The project test suite was reported as **184 passing tests** at the time
this README was prepared. Run the command against your current checkout
to verify its present state.

## Important implementation notes

-   JSON files are the persistence layer; there is no database
    dependency.
-   REST and OData routes share the same business services and
    JSON-backed data.
-   The goods-movement service currently supports goods issue
    (`GOODS_ISSUE`).
-   Inventory is changed through goods receipts, goods issues, and stock
    transfers rather than direct inventory write endpoints.
-   The OData interface is an intentionally limited OData V2-style
    implementation, not full OData V2 protocol compliance.
-   For exact route parameters, request schemas, and response models,
    use the running Swagger UI and inspect the current route
    definitions.

## Security and repository hygiene

-   Keep `.env` out of Git.
-   Use a strong, private API key outside local development.
-   Do not commit real credentials, access tokens, or sensitive business
    data.
-   Use synthetic sample data for demonstrations and testing.
-   For production deployment, review file persistence, concurrency,
    secrets management, HTTPS termination, and backup requirements.
    Local JSON-file storage may not be suitable for multi-instance
    deployment without additional coordination and persistent storage.
