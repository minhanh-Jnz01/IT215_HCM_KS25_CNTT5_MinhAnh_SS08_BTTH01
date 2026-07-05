from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


class Carrier(BaseModel):
    code: str
    name: str
    max_weight_capacity: int
    status: str


class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: str
    shift: str


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail
        }
    )


def find_carrier(carrier_id):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier
    return None


def validate_carrier(data, carrier_id=None):
    if len(data.name.strip()) < 3:
        raise HTTPException(status_code=400, detail="Name must be at least 3 characters")

    if data.max_weight_capacity <= 0:
        raise HTTPException(status_code=400, detail="Max weight capacity must be greater than 0")

    if data.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    for carrier in carriers:
        if carrier["code"].lower() == data.code.lower():
            if carrier_id is None or carrier["id"] != carrier_id:
                raise HTTPException(status_code=400, detail="Code already exists")


@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(data: Carrier):
    validate_carrier(data)

    new_carrier = {
        "id": carriers[-1]["id"] + 1 if carriers else 1,
        "code": data.code,
        "name": data.name,
        "max_weight_capacity": data.max_weight_capacity,
        "status": data.status
    }

    carriers.append(new_carrier)

    return {
        "success": True,
        "data": new_carrier
    }


@app.get("/carriers")
def get_carriers(keyword: str = None, status_filter: str = None, min_weight: int = None):
    result = carriers

    if keyword:
        keyword = keyword.lower()
        result = [
            c for c in result
            if keyword in c["code"].lower() or keyword in c["name"].lower()
        ]

    if status_filter:
        result = [
            c for c in result
            if c["status"] == status_filter
        ]

    if min_weight is not None:
        result = [
            c for c in result
            if c["max_weight_capacity"] >= min_weight
        ]

    return {
        "success": True,
        "data": result
    }


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    carrier = find_carrier(carrier_id)

    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    return {
        "success": True,
        "data": carrier
    }


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, data: Carrier):
    carrier = find_carrier(carrier_id)

    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    validate_carrier(data, carrier_id)

    carrier["code"] = data.code
    carrier["name"] = data.name
    carrier["max_weight_capacity"] = data.max_weight_capacity
    carrier["status"] = data.status

    return {
        "success": True,
        "data": carrier
    }


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for i in range(len(carriers)):
        if carriers[i]["id"] == carrier_id:
            deleted = carriers.pop(i)
            return {
                "success": True,
                "data": deleted
            }

    raise HTTPException(status_code=404, detail="Carrier not found")


@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(data: Shipment):
    carrier = find_carrier(data.carrier_id)

    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    if carrier["status"] != "ACTIVE":
        raise HTTPException(status_code=400, detail="Carrier is not active")

    if data.total_weight <= 0:
        raise HTTPException(status_code=400, detail="Total weight must be greater than 0")

    if data.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(status_code=400, detail="Total weight exceeds carrier capacity")

    if data.shift not in ["MORNING", "AFTERNOON", "NIGHT"]:
        raise HTTPException(status_code=400, detail="Invalid shift")

    try:
        datetime.strptime(data.dispatch_date, "%Y-%m-%d")
    except:
        raise HTTPException(status_code=400, detail="Invalid dispatch date")

    for shipment in shipments:
        if (
            shipment["carrier_id"] == data.carrier_id
            and shipment["dispatch_date"] == data.dispatch_date
            and shipment["shift"] == data.shift
        ):
            raise HTTPException(
                status_code=400,
                detail="Carrier already has a shipment in this shift"
            )

    new_shipment = {
        "id": shipments[-1]["id"] + 1 if shipments else 1,
        "carrier_id": data.carrier_id,
        "order_reference": data.order_reference,
        "total_weight": data.total_weight,
        "dispatch_date": data.dispatch_date,
        "shift": data.shift
    }

    shipments.append(new_shipment)

    return {
        "success": True,
        "data": new_shipment
    }


@app.get("/shipments")
def get_shipments():
    return {
        "success": True,
        "data": shipments
    }


#code tham khảo
# from fastapi import FastAPI, HTTPException, status, Request
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# from typing import Union, Any
# from datetime import datetime

# carriers = [
#     {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
#     {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
#     {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
# ]
# shipments = [
#     {
#         "id": 1,
#         "carrier_id": 1,
#         "order_reference": "ORD-2026-001",
#         "total_weight": 4200,
#         "dispatch_date": "2026-07-01",
#         "shift": "MORNING"
#     }
# ]

# class APIResponse(BaseModel):
#     status: str
#     message:str
#     data: Any | None
#     error: str | None
#     timestamp: str
#     path: str


# app = FastAPI()

# def create_response(status, message, data = None, error = None, path=""):
#     return {
#         "status": status,
#         "message": message,
#         "data": data,
#         "error": error,
#         "timestamp": datetime.now().isoformat(),
#         "path": path
#     } #CÓ THỂ THÊM TYPE HINT

# #=============Exception Handler===================
# @app.exception_handler(HTTPException)
# async def http_exception_handler(request: Request, exc: HTTPException):
#     return JSONResponse(
#         status_code= exc.status_code,
#         content= create_response(
#             status= "error",
#             message= exc.detail,
#             data= None,
#             error= exc.detail,
#             path= request.url.path            
#         )
#     )


# #=============Carriers===================
# @app.get("/carriers", tags=["Carriers"], status_code=status.HTTP_200_OK, response_model=APIResponse)
# def get_carriers(request: Request):
#     return create_response(
#         status="success",
#         message="Laay ds don vi van chuyen thanh cong",
#         data=carriers,
#         path=request.url.path
#     )

# @app.get("/carriers/{carrier_id}", tags=["Carriers"], status_code=status.HTTP_200_OK, response_model=APIResponse)
# def get_carrier_id(carrier_id: int, request: Request):
#     for carrier in carriers:
#         if carrier["id"] == carrier_id:
#             return create_response(
#                 status="success",
#                 message="Laay don vi van chuyen thanh cong",
#                 data=carrier,
#                 path=request.url.path
#             )
#     raise HTTPException(
#         status_code=status.HTTP_404_NOT_FOUND,
#         detail="Khong tim thay doi tac van chuyen!"
#     )


# @app.get("/shipments", tags=["Shipments"], status_code=status.HTTP_200_OK, response_model=APIResponse)
# def get_shipments(request: Request):
#     return create_response(
#         status="success",
#         message="Laay ds tuyen van chuyen thanh cong",
#         data=shipments,
#         path=request.url.path
#     )

# # nghien cuu lại: @field_validator, @classmethod,  
