# backend/api/system.py
from fastapi import APIRouter, UploadFile, File, Response
from models.Query_Request import QueryRequest

from app.business.system_service import process_upload_file, process_query_file


system_router = APIRouter()





@system_router.get("/v1/api/healthcheck")
def healthcheck():
    return Response(content="OK", status_code=200)

@system_router.post("/v1/api/upload-file/")
async def upload_file(file: UploadFile = File(...)):
    return await process_upload_file(file)

@system_router.post("/v1/api/query/")
async def query_file(request: QueryRequest):
    return await process_query_file(request.prompt, request.data, request.history)

