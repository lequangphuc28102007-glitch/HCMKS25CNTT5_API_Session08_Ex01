from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Literal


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


class CarrierCreate(BaseModel):
    code: str
    name: str = Field(min_length=3)
    max_weight_capacity: int = Field(gt=0)
    status: Literal["ACTIVE", "INACTIVE", "SUSPENDED"]

class ShipmentCreate(BaseModel):
    carrier_id: str
    order_reference: str 
    total_weight: int = Field(gt=0)
    dispatch_date: str
    shift: Literal["MORNING", "AFTERNOON", "NIGHT"]


def find_carrier(carrier_id):
    for carrier in carriers:
        if carrier["id"].lower() == carrier_id.lower():
            return carrier
        
    return None


@app.post("/carriers", status_code= status.HTTP_201_CREATED)
def create_carrier(carrier: CarrierCreate):
    for item in carriers:
        if item["id"] == carrier.code:
            raise HTTPException(
                status_code=400,
                detail="id duplicated"
            )
    new_carrier = carrier.model_dump()
    new_carrier["id"] = len(carriers) + 1

    carriers.append(new_carrier)    

    return{
        "message": "carrier created sucessfully",
        "data": new_carrier
    }


@app.get("/carriers")
def get_carrier(
    keyword: Optional[str] = None,   
    status_filter: Optional[str] = None,
    min_weight: Optional[int] = None
        ):
    result = carriers

    if keyword:
        keyword = keyword.lower()
        result = [
                carrier for carrier in result 
                if keyword in carrier["code"].lower() 
                or keyword in carrier["name"].lower()
                ]
        
    if status_filter:
        result = [
                carrier for carrier in result
                if carrier["status"] == status_filter
        ]

    if min_weight:
        result = [
            carrier for carrier in result
            if carrier["max_weight_capacity"] >= min_weight
        ]
    
    return result

@app.get("/carriers/{carrier_id}")
def update_carrier(carrier_id):
    carrier = find_carrier(carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code=404,
            detail="carrier cannot found"
        )
    
    return carrier

@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id, carrier: CarrierCreate):
    current = find_carrier(carrier_id)

    if current is None:
        raise HTTPException(
            status_code=404,
            detail="carrier cannot founf"
        )
    
    for item in carriers:
        if item["id"] != carrier_id and item["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code= 400,
                detail="carrier is already exists"
            )
    
    current.update(carrier.model_dump())

    return{
        "message": "carrier update successfully",
        "data": current
    }

@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id):
    carrier = find_carrier(carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code= 404,
            detail="carrier cannot found"
        )
    
    carriers.remove(carrier)

    return{
        "message": "delete carrier successfully"
    }


@app.post("/shipments", status_code= status.HTTP_201_CREATED)
def create_shipment(shipment: ShipmentCreate):
    carrier = find_carrier(shipment.carrier_id)

    if carrier is None:
        raise HTTPException(
            status_code= 404,
            detail= "carrier not found"
        )
    
    if carrier["status"]  != "ACTIVE":
        raise HTTPException(
            status_code= 400,
            detail= "carrier not active"
        )
    
    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code= 400,
            detail= "shipment exceeds carrier capacity"
        )
    
    for item in shipments:
        if (item["carrier_id"] == shipment.carrier_id
        and item["dispatch_date"] == shipment.dispatch_date
        and item["shift"] == shipment.shift):
            raise HTTPException(
                status_code= 400,
                detail= "carrier already has shipment in this shift"
            )
        
    new_shipment = shipment.model_dump()
    new_shipment["id"] == len(shipments) + 1

    shipments.append(new_shipment)

    return{
        "message": "shipment created sucessfully",
        "data": new_shipment
    }


@app.get("/shipments")
def get_shipment():
    return shipments