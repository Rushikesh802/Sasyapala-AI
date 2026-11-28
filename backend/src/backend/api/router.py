from fastapi import APIRouter

router = APIRouter()


@router.post("/chat")
def chat(query: str) -> dict[str, str]:
    return {"message": f"Hello, {query}"}
