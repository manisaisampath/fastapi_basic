from fastapi import FastAPI,Path,HTTPException,Query
import json
from pydantic import BaseModel,Field,computed_field
from typing import Annotated
class Patient(BaseModel):
    id:Annotated[str,Field(description="enter id",examples=["P001"])]
    name:str
    city:str
    age: int
    gender:str 
    height:float
    weight:float
    @computed_field
    @property
    def bmi(self) ->float:
        bmi=self.weight/self.height**2
        return bmi
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18:
            return "underweight"
        elif self.bmi < 25:
            return "normal"
        else:
            return "obese"
    

app = FastAPI()
def load_data():
    with open("patients.json","r") as f:
        data=json.load(f)
    return data
def save_data(data):
    with open("patients.json","w")as b:
        json.dump(data,b,indent=4)
@app.get("/")
def hello():
    return {"message": "Hello World"}   
@app.get("/about")
def about():
    return {"message": "This is a simple FastAPI application."}
@app.get("/view")
def view():
    data=load_data()
    return data
@app.get("/view/{patient_id}")
def patientview(patient_id : str=Path(...,description=("enter the id which you want to  display"))):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=400,detail="id not found")
    else:
        return data[patient_id]
@app.get("/query")
def query(sort_by: str=Query(...,description="enter the columns with which u want to sort"),order:str=Query("asc",description="enter asc or desc")):
    data=load_data()
    valid=["height","weight","bmi"]
    if sort_by not in valid:
        raise  HTTPException(status_code=400,detail="{sort_by} is not present")
    if order not in ["asc","desc"]:
        raise  HTTPException(status_code=400,detail="{order} is not present")
    way=True if order=="desc" else False 
    sorted_data=sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=way)
    return sorted_data
@app.post("/create")
def create(patient:Patient):
    data=load_data()
    if  patient.id in data:
        raise HTTPException(status_code=400,detail="already existing")
    data[patient.id]=patient.model_dump(exclude=["id"])
    save_data(data)
    return {"message": "Patient created successfully"}
@app.delete("/del/{patient_id}")
def delete(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=400,detail="not found")
    del data[patient_id]
    save_data(data)
    return {"message":"succesfully deleted"}