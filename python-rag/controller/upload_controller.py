from fastapi import APIRouter, UploadFile, File

from services.pdf_service import PdfService
from services.chunk_services import ChunkService
from repository.vector_repository import VectorRepository

router = APIRouter(tags=["Document"])

pdf_service = PdfService()
chunk_service = ChunkService()
vector_repository = VectorRepository()


@router.post("/upload")
async def upload(file: UploadFile = File(...)):

    file_path = await pdf_service.save_file(file)

    text = pdf_service.extract_text(file_path)

    chunks = chunk_service.split(text)

    vector_repository.save_chunks(
        chunks,
        file.filename
    )

    return {
        "status": "SUCCESS",
        "fileName": file.filename,
        "chunksIndexed": len(chunks)
    }


@router.get("/count")
def count():

    return {
        "vectors": vector_repository.count()
    }